# 🕸️ Document Sourcing: Crawling Feature Demo

---

## 1. Overview

- **Goal:** Automatically discover, download, and extract content from web pages and documents (including PDFs) across target domains.
- **Key Advantages:**
    - Deep and non-deep crawl modes
    - Robust PDF detection and extraction
    - Configurable crawling, filtering, and extraction pipeline
    - Seamless integration with UI and downstream analytics

---

## 2. Architecture

```
[User Input / UI]
     |
     v
[Crawling Agent]
     |--(uses)--> [crawl4ai]
     |--(uses)--> [Download Agent]
     |--(uses)--> [PDF Extraction Agent]
     v
[Discovered Documents]
     v
[Streamlit UI / API]
```

- **Crawling Agent:** Orchestrates crawling, downloading, and extraction for every discovered URL.
- **crawl4ai:** Handles deep crawling, queue management, and metadata.
- **Download Agent:** Ensures all URLs (including direct PDFs) are downloaded and content-type detected.
- **PDF Extraction Agent:** Extracts structured content from PDFs (via crawl4ai or fallback download).

---

## 3. Features

### 🔍 Deep & Non-Deep Crawl
- Deep crawl: Recursively discovers and processes all links within allowed domains.
- Non-deep crawl: Processes only the provided URLs.

### 📄 PDF Detection & Extraction
- Detects PDFs by content-type, extension, and optionally file signature.
- Extracts text, metadata, and images from PDFs using crawl4ai’s native strategies.
- Fallback: Downloads and extracts from local file if direct crawl fails.

### ⚙️ Configurability
- Allowed domains, content types, URL patterns, keywords
- Max depth, max pages
- All configurable via UI/API

### 🧩 Output Structure
- Each discovered document includes:
    - `source_url`, `html_content`, `markdown`, `links`, `downloaded_files`, `pdf_*` fields
    - Consistent schema for both HTML and PDF sources

---

## 4. Demo Flow

1. **User submits crawl request** (via UI/API)
2. **Crawling Agent** starts crawl (deep or non-deep)
3. For each discovered URL:
    - Download Agent downloads file
    - If PDF detected, PDF Extraction Agent processes it
    - All results are appended to `discovered_docs`
4. **Results streamed to UI** (Streamlit)
    - HTML and PDF content, metadata, and links are displayed

---

## 5. Debugging & Logging
- Extensive debug logs for crawling, downloading, and extraction steps
- Easy to trace processing of each URL and file
- Error handling for failed downloads or extraction

---

## 6. Roadmap / Next Steps
- Context-aware crawling (keyword scoring, filtering)
- Enhanced analytics on extracted content
- Improved UI for document preview and search

---

## 7. Q&A / Discussion
- Open floor for client feedback and feature requests

---

*Prepared by: Document Sourcing Engineering Team*
*Date: 2025-07-15*
