# Architecture Overview

## Agentic Architecture: Recommended Agents

The platform is built using an agent-based approach, where each agent is responsible for a focused part of the document sourcing and comparison workflow. This modularity enables scalability, resilience, and extensibility.

### Agents and Their Roles

1. **Crawling Agent**
   - Monitors and crawls configured source websites for new or updated documents.
   - Handles scheduling, deduplication, and relevance filtering (using rules or LLM).

2. **Download Agent**
   - Downloads relevant documents and stores them in the repository.
   - Attaches metadata (source, timestamp, type, etc.).

3. **Extraction Agent**
   - Uses OCR (Tesseract) and LLMs to extract structured/unstructured data from documents.
   - Converts raw files to text and then to structured financial datapoints (using Pydantic models).

4. **Embedding Agent**
   - Generates vector embeddings for extracted content (e.g., document sections, datapoints).
   - Stores embeddings in ChromaDB for semantic search and comparison.

5. **Comparison Agent**
   - Retrieves previous versions/related documents via ChromaDB.
   - Performs context-aware comparison using LLMs, heuristics, and embeddings.
   - Summarizes and highlights changes.

6. **Alerting Agent**
   - Evaluates the significance of detected changes.
   - Triggers notifications (dashboard, email, etc.) based on user-configured rules.

7. **Orchestration Agent**
   - Manages the workflow and communication between all other agents.
   - Handles retries, error handling, and maintains audit logs.
   - Exposed via FastAPI endpoints for integration with the Streamlit frontend.

8. **User Interaction Agent (optional, for advanced UX)**
   - Handles user queries, feedback, and dashboard interactions.
   - Can leverage LLMs for natural language queries over the document/data repository.

### Agent Pipeline Example

```mermaid
graph LR
    A[Crawling Agent] --> B[Download Agent]
    B --> C[Extraction Agent]
    C --> D[Embedding Agent]
    D --> E[Comparison Agent]
    E --> F[Alerting Agent]
    F --> G[Orchestration Agent]
    G --> H[Streamlit Frontend]
    D -->|Embeddings| X[ChromaDB]
    E -->|Semantic Search| X
    H -->|User Queries| G
```

This pipeline ensures a robust, modular, and scalable approach to document sourcing, extraction, semantic comparison, and alerting.


## High-Level Diagram

```mermaid
graph TD
    A[Source Websites] -->|Crawl| B[Agent: Web Crawler (crawl4ai/Scrapy)]
    B -->|Relevant Docs| C[Agent: Document Filter]
    C -->|Download| D[Document Repository]
    D -->|Extract| E[Agent: Data Extractor (Tesseract + LLM)]
    E -->|Datapoints| F[Agent: Comparator]
    F -->|Context-Aware Diff| G[Vector Database]
    G -->|Semantic Search & Compare| H[Change Alert System]
    G -->|Notify| H[Streamlit Dashboard]
    H -->|Manage| I[FastAPI Backend]
    I -->|Orchestrate| J[LangChain/LangGraph Agents]
```

## Component Descriptions

- **Web Crawler Agent:** Uses crawl4ai (preferred) or Scrapy to monitor and crawl target websites for new/updated documents. Configurable for scheduling and incremental crawling.
- **Document Filter Agent:** Applies rules/LLM to identify relevant filings (e.g., financial statements, regulatory filings).
- **Document Repository:** Stores all downloaded documents and metadata. Supports versioning.
- **Data Extractor Agent:** Uses Tesseract for OCR and LLMs (via LangChain) to extract structured/unstructured financial datapoints. Pydantic models validate extracted data.
- **Comparator Agent:** Contextually compares new data with repository using LLMs, heuristics, and vector embeddings. Detects and summarizes changes.
- **Vector Database:** Stores document and data embeddings for semantic/context-aware search and comparison (e.g., Pinecone, Weaviate, ChromaDB, FAISS).
- **Change Alert System:** Notifies users via dashboard, email, or other channels when significant changes are detected.
- **FastAPI Backend:** Exposes APIs for agent orchestration, user management, and integration.
- **LangChain/LangGraph:** Manages agent workflows, chaining, and context sharing.
- **User Dashboard (POC):** Streamlit app for configuring sources, reviewing alerts, and managing settings.
- **User Dashboard (Advanced):** Optional React/Vue dashboard for future extensibility.

## Agent-Based Workflow
1. **Crawling:** Web Crawler Agent monitors sources, finds new/updated docs.
2. **Filtering:** Document Filter Agent selects relevant documents.
3. **Extraction:** Data Extractor Agent processes documents, extracts datapoints.
4. **Comparison:** Comparator Agent performs context-aware diff with repository.
5. **Alerting:** Change Alert System triggers notifications for meaningful changes.
6. **Orchestration:** All agents coordinated via LangChain/LangGraph, exposed via FastAPI.

## Technology Stack
- **Crawling:** crawl4ai (or Scrapy)
- **OCR:** Tesseract
- **LLM/Extraction:** LangChain, OpenAI/HuggingFace
- **Backend/API:** FastAPI
- **Agent Workflow:** LangChain, LangGraph
- **Vector Database:** Pinecone, Weaviate, ChromaDB, or FAISS (for embeddings and semantic search)
- **Data Modeling:** Pydantic
- **Storage:** Local/Cloud
- **Frontend:** Streamlit (POC); React/Vue (optional for advanced dashboard)

## Security & Scalability
- Role-based access, secure storage, and audit logs
- Modular, agent-based design for scalability and extensibility

---

# Next Steps
- Implement and test each agent module
- Integrate with LangChain/LangGraph
- Build API endpoints and dashboard
