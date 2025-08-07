"""
Shared test fixtures and configuration for the AI Crawling System tests.
"""
import os
import sys
import pytest
from unittest.mock import Mock, AsyncMock
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.config.settings import IntegratedSystemSettings
from app.config.crawling_config import CrawlingConfig
from app.agents.base import BaseAgent


@pytest.fixture
def mock_settings():
    """Mock settings for testing."""
    return IntegratedSystemSettings(
        environment="testing",
        log_level="DEBUG",
        mongodb_url="mongodb://localhost:27017/test",
        mongodb_database="test_db",
        chromadb_host="localhost",
        chromadb_port=8000,
        chromadb_persist_directory="./test_chromadb",
        llm_provider="openai",
        llm_model="gpt-4",
        llm_api_key="test-key",
        embedding_provider="openai",
        embedding_model="text-embedding-ada-002",
        embedding_api_key="test-key",
        upload_path="./test_uploads",
        raw_files_path="./test_raw",
        processed_files_path="./test_processed",
        secret_key="test-secret-key"
    )


@pytest.fixture
def sample_crawl_config():
    """Sample crawl configuration for testing."""
    return CrawlingConfig(
        max_depth=2,
        max_urls=10
    )


@pytest.fixture
def mock_base_agent():
    """Mock base agent for testing."""
    agent = Mock(spec=BaseAgent)
    agent.execute = AsyncMock()
    agent.validate_config = Mock(return_value=True)
    return agent


@pytest.fixture
def sample_html_content():
    """Sample HTML content for testing."""
    return """
    <html>
        <head><title>Test Page</title></head>
        <body>
            <h1>Test Content</h1>
            <p>This is a test paragraph.</p>
            <a href="https://example.com/page2">Link to page 2</a>
        </body>
    </html>
    """


@pytest.fixture
def sample_pdf_content():
    """Sample PDF content for testing."""
    return b"%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n/Pages 2 0 R\n>>\nendobj\n"


@pytest.fixture
def temp_downloads_dir(tmp_path):
    """Temporary downloads directory for testing."""
    downloads_dir = tmp_path / "downloads"
    downloads_dir.mkdir()
    (downloads_dir / "raw").mkdir()
    (downloads_dir / "processed").mkdir()
    (downloads_dir / "failed").mkdir()
    (downloads_dir / "metadata").mkdir()
    return downloads_dir


@pytest.fixture(autouse=True)
def setup_test_environment(monkeypatch, temp_downloads_dir):
    """Set up test environment variables."""
    monkeypatch.setenv("ENVIRONMENT", "testing")
    monkeypatch.setenv("DOWNLOADS_DIR", str(temp_downloads_dir))
    monkeypatch.setenv("MONGODB_URL", "mongodb://localhost:27017/test")
    monkeypatch.setenv("MONGODB_DATABASE", "test_db")
    monkeypatch.setenv("CHROMADB_HOST", "localhost")
    monkeypatch.setenv("CHROMADB_PORT", "8000")
    monkeypatch.setenv("CHROMADB_PERSIST_DIRECTORY", str(temp_downloads_dir / "chromadb"))
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("LLM_MODEL", "gpt-4")
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    monkeypatch.setenv("EMBEDDING_PROVIDER", "openai")
    monkeypatch.setenv("EMBEDDING_MODEL", "text-embedding-ada-002")
    monkeypatch.setenv("EMBEDDING_API_KEY", "test-key")
    monkeypatch.setenv("UPLOAD_PATH", str(temp_downloads_dir / "uploads"))
    monkeypatch.setenv("RAW_FILES_PATH", str(temp_downloads_dir / "raw"))
    monkeypatch.setenv("PROCESSED_FILES_PATH", str(temp_downloads_dir / "processed"))
    monkeypatch.setenv("SECRET_KEY", "test-secret-key")