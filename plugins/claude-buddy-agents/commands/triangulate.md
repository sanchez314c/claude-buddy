---
description: Bias triangulation — query 3 AI providers and synthesize a grounded answer
argument-hint: <question to triangulate>
---

# Bias Triangulation

Run the **triangulator** agent on the provided question.

Query 3 different AI models (Gemini, Grok, Claude) with the same question, then synthesize a grounded answer identifying consensus, divergence, and web-verified facts.

## Question

$ARGUMENTS

## Instructions

Use the triangulator agent to execute the 3-stage pipeline (fan-out, synthesis, delivery).
