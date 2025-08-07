# Crawl4AI Deep Crawler Agent: Debugging & Refactoring Plan

## Objective
Fix and finalize the Crawl4AI-based deep crawling agent to ensure it correctly processes the crawl queue by normalizing URLs, implementing case-insensitive pattern matching, preventing duplicate URL crawls, centralizing URL pattern configurations, and removing redundant debug code for robust, maintainable crawling.

---

## Key Features & Fixes Implemented

1. **Queue & Deduplication Logic**
   - URLs are only added to the `seen` set after they are actually crawled (not when queued).
   - Deduplication occurs by checking both the `seen` set (already crawled) and the queue (already scheduled) before adding a new URL.
   - The crawled URL is added to `seen` immediately after a successful crawl and before any link extraction or deduplication for that page. This prevents self-linking or repeated links from causing duplicate crawls.
   - Bulletproof normalization: URLs are normalized (lowercased, no query/fragment, trailing slashes handled) before any deduplication check.

2. **Pattern Matching & Centralization**
   - URL pattern configuration is centralized via a `get_url_patterns()` method.
   - All pattern matching is case-insensitive (`re.IGNORECASE`).
   - All filtering and extraction logic references the central pattern source.

3. **Hybrid Link Extraction**
   - Uses both Crawl4AI's internal link extraction and BeautifulSoup for comprehensive href discovery.
   - All links are collected per page, then deduped in a single pass before queueing.

4. **Logging & Debugging**
   - Logging is added at every step: queue state, seen set, candidate links, deduplication, and crawl actions.
   - This allows full traceability and debugging of the crawl process.

5. **Known Issues Fixed**
   - URLs like `/about` or `/investor` are now crawled exactly once per session, regardless of how many times they appear in the HTML or are linked from multiple places.
   - No base URLs are preemptively added to `seen`, so initial traversal always works.

---

## Task List (History)

- [x] Draft PRD file outlining requirements and features
- [x] Implement base crawling agent
- [x] Integrate Crawl4AI deep crawling API
- [x] Add hybrid link extraction (Crawl4AI + BeautifulSoup)
- [x] Implement robust normalization and deduplication
- [x] Centralize pattern configuration and make matching case-insensitive
- [x] Remove debug print statements, add structured logging
- [x] Fix bug: URLs only added to `seen` after crawling
- [x] Fix bug: Deduplication now checks both `seen` and queue before adding
- [x] Fix bug: Add crawled URL to `seen` before extracting links from the page
- [ ] Implement Streamlit frontend for crawling agent
- [ ] Integrate document downloader, extraction, and alerting agents
- [ ] Test thoroughly and optimize for performance

---

## Current Goal
Implement Streamlit frontend for the crawling agent and continue integration/testing.

---

## Notes
- All deduplication and filtering is done using normalized, lowercased URLs.
- Pattern matching is always case-insensitive.
- The plan is up-to-date as of 2025-06-18.

---

For further debugging, refer to the detailed logging in the crawl session logs.
