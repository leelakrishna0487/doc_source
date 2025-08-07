from typing import Optional, Dict, Any
import os
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
from crawl4ai.processors.pdf import PDFCrawlerStrategy, PDFContentScrapingStrategy
from app.agents.base import BaseAgent, AgentStatus

class CrawlingAgentPDF(BaseAgent):
    """
    Agent for crawling and extracting content from PDF URLs using crawl4ai's PDFCrawlerStrategy and PDFContentScrapingStrategy.
    This agent is designed for cases where the input is a PDF URL (not a local file), and extraction should leverage crawl4ai's native PDF parsing (not LLM-based extraction).
    """
    def __init__(self, image_output_dir: Optional[str] = None):
        super().__init__("CrawlingAgentPDF")
        self.image_output_dir = image_output_dir or "./pdf_images"
        os.makedirs(self.image_output_dir, exist_ok=True)

    async def execute(self, pdf_url: str, *args, **kwargs) -> Dict[str, Any]:
        """
        Execute the PDF crawling agent with BaseAgent interface.
        """
        await self.start()
        try:
            self.set_status(AgentStatus.RUNNING)
            self.log_info(f"Extracting PDF content from: {pdf_url}")
            result = await self.extract(pdf_url)
            self.set_status(AgentStatus.COMPLETED)
            self._emit_event("pdf_extraction_completed", {
                "url": pdf_url,
                "success": result.get("success", False)
            })
            return {
                "status": "success",
                "result": result
            }
        except Exception as e:
            self.log_error("PDF extraction failed", e)
            self.set_status(AgentStatus.FAILED)
            return {
                "status": "error",
                "error": str(e),
                "result": None
            }
        finally:
            await self.stop()

    async def extract(self, pdf_url: str) -> Dict[str, Any]:
        """
        Extract content from a PDF URL using crawl4ai's PDFContentScrapingStrategy and PDFCrawlerStrategy.
        Returns a dictionary with markdown, images, and metadata.
        """
        pdf_scraping_cfg = PDFContentScrapingStrategy(
            extract_images=True,
            save_images_locally=True,
            image_save_dir=self.image_output_dir,
            batch_size=2
        )
        pdf_crawler_cfg = PDFCrawlerStrategy()
        run_cfg = CrawlerRunConfig(scraping_strategy=pdf_scraping_cfg)
        async with AsyncWebCrawler(crawler_strategy=pdf_crawler_cfg) as crawler:
            result = await crawler.arun(url=pdf_url, config=run_cfg)
        metadata = getattr(result, "metadata", {}) or {}
        return {
            "source_url": pdf_url,
            "markdown": getattr(getattr(result, "markdown", None), "raw_markdown", None),
            "images": result.media.get("images") if hasattr(result, "media") else None,
            "metadata": metadata,
            "depth": metadata.get("depth"),
            "score": metadata.get("score"),
            "success": result.success,
            "error_message": getattr(result, "error_message", None)
        }
