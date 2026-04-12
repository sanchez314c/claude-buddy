#!/usr/bin/env python3
"""Tests for memory_keeper module."""

import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

sys.path.insert(0, str(Path(__file__).parent))
import memory_keeper


def _fake_urlopen_response(content: str):
    """Build a MagicMock that mimics urllib.request.urlopen context manager."""
    resp = MagicMock()
    resp.read.return_value = json.dumps({
        "choices": [{"message": {"content": content}}]
    }).encode()
    resp.__enter__ = lambda s: s
    resp.__exit__ = lambda s, *a: None
    return resp


class TestScoreEvents(unittest.TestCase):
    def setUp(self):
        self.tmp_cache = Path(f"/tmp/keeper-cache-test-{os.getpid()}")
        memory_keeper.CACHE_DIR = self.tmp_cache

    def tearDown(self):
        if self.tmp_cache.exists():
            for f in self.tmp_cache.glob("*.json"):
                f.unlink()
            self.tmp_cache.rmdir()

    def test_empty_candidates_returns_empty_list(self):
        result = memory_keeper.score_events([], "task", "prompt")
        self.assertEqual(result, [])

    def test_missing_api_key_returns_none(self):
        with patch.dict(os.environ, {}, clear=True):
            result = memory_keeper.score_events(
                [{"id": "e1", "summary": "x"}], "task", "prompt"
            )
        self.assertIsNone(result)

    def test_successful_call_returns_ranked_list(self):
        candidates = [
            {"id": "e1", "summary": "fix auth bug", "timestamp": "2026-04-10T14:00:00"},
            {"id": "e2", "summary": "update readme", "timestamp": "2026-04-10T14:05:00"},
        ]
        response = _fake_urlopen_response('[{"id":0,"score":90},{"id":1,"score":20}]')
        with patch.dict(os.environ, {"ZAI_API_KEY": "fake"}):
            with patch("urllib.request.urlopen", return_value=response):
                result = memory_keeper.score_events(
                    candidates, "working on auth", "fix the login bug"
                )

        self.assertIsNotNone(result)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["summary"], "fix auth bug")
        self.assertEqual(result[0]["_score"], 90.0)
        self.assertEqual(result[1]["_score"], 20.0)

    def test_top_n_cap_applied(self):
        candidates = [
            {"id": f"e{i}", "summary": f"event {i}", "timestamp": "2026-04-10T14:00:00"}
            for i in range(15)
        ]
        scores_json = json.dumps([
            {"id": i, "score": 100 - i * 5} for i in range(15)
        ])
        response = _fake_urlopen_response(scores_json)
        with patch.dict(os.environ, {"ZAI_API_KEY": "fake"}):
            with patch("urllib.request.urlopen", return_value=response):
                result = memory_keeper.score_events(candidates, "task", "prompt")

        self.assertEqual(len(result), memory_keeper.MAX_INJECTED)
        self.assertEqual(result[0]["_score"], 100.0)

    def test_http_error_returns_none(self):
        with patch.dict(os.environ, {"ZAI_API_KEY": "fake"}):
            with patch("urllib.request.urlopen", side_effect=OSError("network")):
                result = memory_keeper.score_events(
                    [{"id": "e1", "summary": "x"}], "task", "prompt"
                )
        self.assertIsNone(result)

    def test_timeout_error_returns_none(self):
        import socket
        with patch.dict(os.environ, {"ZAI_API_KEY": "fake"}):
            with patch("urllib.request.urlopen", side_effect=socket.timeout("slow")):
                result = memory_keeper.score_events(
                    [{"id": "e1", "summary": "x"}], "task", "prompt"
                )
        self.assertIsNone(result)

    def test_malformed_response_returns_none(self):
        response = _fake_urlopen_response("not json at all")
        with patch.dict(os.environ, {"ZAI_API_KEY": "fake"}):
            with patch("urllib.request.urlopen", return_value=response):
                result = memory_keeper.score_events(
                    [{"id": "e1", "summary": "x"}], "task", "prompt"
                )
        self.assertIsNone(result)

    def test_cache_hit_skips_api_call(self):
        candidates = [{"id": "e1", "summary": "x", "timestamp": "2026-04-10T14:00:00"}]
        with patch.dict(os.environ, {"ZAI_API_KEY": "fake"}):
            response = _fake_urlopen_response('[{"id":0,"score":50}]')
            with patch("urllib.request.urlopen", return_value=response):
                first = memory_keeper.score_events(candidates, "task", "prompt")

            with patch(
                "urllib.request.urlopen",
                side_effect=AssertionError("cache miss, should not call"),
            ):
                second = memory_keeper.score_events(candidates, "task", "prompt")

        self.assertIsNotNone(first)
        self.assertEqual(first, second)


class TestCacheKey(unittest.TestCase):
    def test_cache_key_order_independent(self):
        k1 = memory_keeper._cache_key(
            [{"id": "a"}, {"id": "b"}], "task", "prompt"
        )
        k2 = memory_keeper._cache_key(
            [{"id": "b"}, {"id": "a"}], "task", "prompt"
        )
        self.assertEqual(k1, k2)

    def test_cache_key_prompt_affects_hash(self):
        k1 = memory_keeper._cache_key([{"id": "a"}], "task", "prompt1")
        k2 = memory_keeper._cache_key([{"id": "a"}], "task", "prompt2")
        self.assertNotEqual(k1, k2)

    def test_cache_key_task_affects_hash(self):
        k1 = memory_keeper._cache_key([{"id": "a"}], "task1", "prompt")
        k2 = memory_keeper._cache_key([{"id": "a"}], "task2", "prompt")
        self.assertNotEqual(k1, k2)


class TestParseScores(unittest.TestCase):
    def test_plain_json_array(self):
        result = memory_keeper._parse_scores('[{"id":0,"score":85}]')
        self.assertEqual(result, [{"id": 0, "score": 85.0}])

    def test_fenced_json_markdown(self):
        result = memory_keeper._parse_scores(
            '```json\n[{"id":1,"score":50}]\n```'
        )
        self.assertEqual(result, [{"id": 1, "score": 50.0}])

    def test_fenced_no_lang(self):
        result = memory_keeper._parse_scores(
            '```\n[{"id":2,"score":30}]\n```'
        )
        self.assertEqual(result, [{"id": 2, "score": 30.0}])

    def test_invalid_json_returns_empty(self):
        result = memory_keeper._parse_scores("not json")
        self.assertEqual(result, [])

    def test_non_array_returns_empty(self):
        result = memory_keeper._parse_scores('{"id":0,"score":85}')
        self.assertEqual(result, [])

    def test_skips_malformed_items(self):
        result = memory_keeper._parse_scores(
            '[{"id":0,"score":90},{"bad":"item"},{"id":1,"score":50}]'
        )
        self.assertEqual(
            result,
            [{"id": 0, "score": 90.0}, {"id": 1, "score": 50.0}],
        )


class TestApplyScores(unittest.TestCase):
    def test_sorts_descending(self):
        candidates = [
            {"summary": "a"},
            {"summary": "b"},
            {"summary": "c"},
        ]
        scores = [
            {"id": 0, "score": 30},
            {"id": 1, "score": 90},
            {"id": 2, "score": 60},
        ]
        result = memory_keeper._apply_scores(candidates, scores)
        self.assertEqual([r["summary"] for r in result], ["b", "c", "a"])

    def test_missing_score_defaults_to_zero(self):
        candidates = [{"summary": "a"}, {"summary": "b"}]
        scores = [{"id": 0, "score": 50}]
        result = memory_keeper._apply_scores(candidates, scores)
        self.assertEqual(result[0]["summary"], "a")
        self.assertEqual(result[1]["_score"], 0.0)


if __name__ == "__main__":
    unittest.main()
