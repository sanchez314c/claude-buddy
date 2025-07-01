---
description: "Web Reconnaissance & Asset Extraction -- Point at a URL, strip it bare, download everything worth taking."
hint: "<url> [--download /path] [--assets images|files|media|all] [--depth N]"
allowed_tools:
  - Glob
  - Grep
  - Read
  - Write
  - Edit
  - Bash
  - Agent
  - WebSearch
  - WebFetch
model_invocable: false
---

# WEB RECONNAISSANCE & ASSET EXTRACTION

**MASTER CONTROL -- RECON DIVISION ACTIVATED.**

Full-spectrum website reconnaissance and asset extraction. You get pointed at a URL, you tear it apart, find every downloadable thing, map the structure, and pull it all down. No half measures.

**Target**: $ARGUMENTS (if empty, ask the user for the target URL)

---

## ARGUMENT PARSING

Parse arguments:
- First arg = target URL (e.g., `https://example.com/resources`)
- `--download /path` = where to save downloaded files (default: `~/Downloads/recon/`)
- `--assets images|files|media|all` = what to extract (default: `all`)
- `--depth N` = how many pages deep to crawl (default: 5)
- No args = ask user for target URL

---

## PHASE 1: RECONNAISSANCE (always runs first)

Deploy a subagent to fetch the target URL and analyze it. Gather ALL of the following:

### 1.1 Infrastructure Fingerprinting
- Tech stack (framework, server, CDN, hosting)
- robots.txt and sitemap.xml
- Response headers (server, x-powered-by, etc.)
- Cookie names and patterns (auth system detection)

### 1.2 Page Structure Analysis
- How content is listed (HTML cards, tables, lists, grids)
- CSS class patterns for content items
- Pagination mechanism (query params, AJAX, infinite scroll, cursor-based)
- Total page/item count if discoverable

### 1.3 Asset Discovery
- Direct download links (href patterns for files)
- CDN/S3/storage bucket URLs in page source or asset URLs
- API endpoints called by JavaScript (XHR, fetch, GraphQL)
- Hidden endpoints in JS bundles or inline scripts
- File hosting patterns (S3, CloudFront, Azure Blob, GCS, etc.)

### 1.4 Authentication Check
- Is auth required for downloads? Check if download links redirect to login
- Is the storage backend publicly accessible without auth?
- Can API endpoints be hit directly without session cookies?

### 1.5 Storage Bucket Recon (if cloud storage detected)
- Try listing the bucket directly (S3 list-type=2, GCS, Azure)
- Check for directory listing enabled
- Map the file structure and naming conventions
- Count total available files

**OUTPUT**: Full recon report with all findings. Include raw HTML snippets of key elements. This report drives all subsequent phases.

---

## PHASE 2: EXTRACTION STRATEGY

Based on Phase 1 findings, determine the best extraction approach. Ranked by preference:

### Strategy A: Direct Storage Access (best)
If a public S3/GCS/Azure bucket was found:
- Enumerate all files via bucket listing API
- Download directly from storage (bypass the website entirely)
- Fastest, most reliable, no rate limiting concerns

### Strategy B: API Exploitation
If an API endpoint was discovered:
- Map the API parameters (pagination, filters, sorting)
- Extract download URLs from API responses
- Paginate through all results programmatically

### Strategy C: Page Scraping
If no direct access exists:
- Parse each listing page for download links
- Follow pagination (next button, page params)
- Handle JavaScript-rendered content if needed (check if content loads without JS first)
- Respect rate limits, add delays between requests

### Strategy D: Authenticated Access
If auth is required:
- Report to User that login is needed
- If User provides credentials, create a session and proceed
- Use cookie-based auth, maintain session across requests

**Always report the chosen strategy to the User before proceeding.**

---

## PHASE 3: BUILD THE DOWNLOADER

Create a bash script (or Python if complexity demands it) that:

1. **Enumerates** all target files using the chosen strategy
2. **Downloads** with parallel workers (default 8)
3. **Handles duplicates** (skip existing, rename collisions)
4. **Shows progress** (count, current file, errors)
5. **Resumes** if interrupted (skip already-downloaded files)
6. **Organizes** output (by type, by category, or flat, depending on what makes sense)

Script requirements:
- Self-contained, no exotic dependencies
- Executable, with usage header
- Error handling (retry on failure, log errors)
- Final summary (total downloaded, total size, errors)

Save the script in the project directory or the User's specified location.

---

## PHASE 4: EXECUTE

Run the downloader. Report results:
- Total files downloaded
- Total size
- Any errors or skipped files
- Where the files are

---

## PHASE 5: INTEGRATION (if applicable)

If the downloaded assets connect to a known project (like LUTs for float, fonts for a web project, etc.):
- Wire them into the relevant config
- Update any settings files
- Tell the User how to use them

---

## EXECUTION RULES

1. **Always recon first.** Never start downloading without understanding the target.
2. **Find the laziest path.** Direct bucket access > API > scraping. Less code, fewer failure modes.
3. **Parallel subagents** for recon. Hit the main page, robots.txt, common API endpoints, and storage bucket probes simultaneously.
4. **Report findings before downloading.** Tell the User what you found, how many files, estimated size if possible, and your extraction strategy.
5. **CC0/public domain preferred.** If licensing info is visible, note it. Flag anything that looks restricted.
6. **No destructive actions.** Read-only recon. Downloads go to User-specified paths only.
7. **Rate limit awareness.** If hitting a website directly (not a bucket), add 0.5-1s delays between requests.

---

## EXAMPLE RUN

```
User: /recon-www https://freshluts.com/luts --download /home/user/RAID/Media/LUTs

Master Control:
RECON DIVISION ACTIVATED.

Target: https://freshluts.com/luts

[Phase 1] Infrastructure: Ruby on Rails, AWS S3 bucket (freshluts), CloudFront CDN
[Phase 1] Pagination: ?page=N, 9 items per page, ~60 pages
[Phase 1] Storage: S3 bucket is PUBLICLY LISTABLE -- no auth needed
[Phase 1] Files: 737 .cube LUT files found in bucket
[Phase 1] License: CC0, free for commercial use

[Phase 2] Strategy A selected -- direct S3 bucket enumeration
           Bypassing website entirely, pulling from s3.us-east-2.amazonaws.com/freshluts/

[Phase 3] Built downloader: fetch-freshluts.sh (8 parallel workers, skip existing, resume-safe)

[Phase 4] Downloading 737 files to /home/user/RAID/Media/LUTs/freshluts/...
          COMPLETE: 737 files, 142MB total

[Phase 5] Wired into float settings: lut_dir=/home/user/RAID/Media/LUTs/freshluts

END OF LINE.
```

---

PROTOCOL COMPLETE. Awaiting target coordinates.
