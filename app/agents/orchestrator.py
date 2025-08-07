from typing import Dict, Any, List, Optional
import asyncio
import uuid
from datetime import datetime

from app.agents.base import BaseAgent, AgentStatus
from app.agents.crawling_agent import CrawlingAgent
from app.agents.download_files import DownloadFileAgent
from app.agents.crawling_agent_pdf import CrawlingAgentPDF
from app.agents.pdf_extraction_agent import FinancialExtractionAgent, FinancialExtractionAgentConfig


class CrawlingOrchestrator(BaseAgent):
    """
    Orchestrator agent that coordinates workflows between multiple agents.
    Manages the complete crawling and extraction pipeline.
    """
    
    def __init__(self):
        super().__init__("CrawlingOrchestrator")
        self.active_jobs: Dict[str, Dict[str, Any]] = {}
    
    async def execute(self, job_config: Dict[str, Any], *args, **kwargs) -> Dict[str, Any]:
        """
        Execute a complete crawling job with orchestration.
        """
        job_id = str(uuid.uuid4())
        self.set_job_id(job_id)
        
        await self.start()
        try:
            self.set_status(AgentStatus.RUNNING)
            self.log_info(f"Starting orchestrated job: {job_id}")
            
            # Initialize job tracking
            self.active_jobs[job_id] = {
                "status": "running",
                "start_time": datetime.now(),
                "config": job_config,
                "results": {}
            }
            
            result = await self.execute_crawl_job(job_config)
            
            self.active_jobs[job_id]["status"] = "completed"
            self.active_jobs[job_id]["end_time"] = datetime.now()
            self.active_jobs[job_id]["results"] = result
            
            self.set_status(AgentStatus.COMPLETED)
            self._emit_event("job_completed", {
                "job_id": job_id,
                "result": result
            })
            
            return {
                "status": "success",
                "job_id": job_id,
                "result": result
            }
        except Exception as e:
            self.log_error("Orchestration failed", e)
            self.set_status(AgentStatus.FAILED)
            if job_id in self.active_jobs:
                self.active_jobs[job_id]["status"] = "failed"
                self.active_jobs[job_id]["error"] = str(e)
            return {
                "status": "error",
                "job_id": job_id,
                "error": str(e)
            }
        finally:
            await self.stop()
    
    async def execute_crawl_job(self, job_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a complete crawling job with multiple agents.
        """
        urls = job_config.get("urls", [])
        deep_crawl = job_config.get("deep_crawl", False)
        extract_financial = job_config.get("extract_financial", False)
        
        # Initialize crawling agent
        crawling_agent = CrawlingAgent(
            base_urls=urls,
            deep_crawl=deep_crawl,
            allowed_domains=job_config.get("allowed_domains"),
            allowed_content_types=job_config.get("allowed_content_types"),
            url_patterns=job_config.get("url_patterns"),
            keywords=job_config.get("keywords"),
            max_depth=job_config.get("max_depth"),
            max_pages=job_config.get("max_pages")
        )
        
        # Execute crawling
        self.log_info("Starting crawling phase")
        crawl_result = await crawling_agent.execute()
        
        if crawl_result["status"] != "success":
            raise Exception(f"Crawling failed: {crawl_result.get('error', 'Unknown error')}")
        
        results = {
            "crawl_results": crawl_result["results"],
            "urls_processed": crawl_result["urls_processed"],
            "documents_found": crawl_result["documents_found"]
        }
        
        # If financial extraction is requested, process PDFs
        if extract_financial:
            self.log_info("Starting financial extraction phase")
            financial_results = await self._extract_financial_data(crawl_result["results"])
            results["financial_extractions"] = financial_results
        
        return results
    
    async def _extract_financial_data(self, crawl_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract financial data from PDF files found during crawling.
        """
        financial_results = []
        
        # Find PDFs in crawl results
        pdf_files = []
        for result in crawl_results:
            downloaded_files = result.get("downloaded_files", [])
            for file_path in downloaded_files:
                if file_path.lower().endswith('.pdf'):
                    pdf_files.append(file_path)
        
        if not pdf_files:
            self.log_info("No PDF files found for financial extraction")
            return financial_results
        
        # Configure financial extraction agent
        config = FinancialExtractionAgentConfig(
            model="gpt-4",
            provider="openai",
            schema=type("FinancialData", (), {}),  # Placeholder schema
            max_tokens=8000
        )
        
        extraction_agent = FinancialExtractionAgent(config)
        
        # Process each PDF
        for pdf_path in pdf_files:
            try:
                self.log_info(f"Extracting financial data from: {pdf_path}")
                result = await extraction_agent.execute(pdf_path)
                financial_results.append({
                    "pdf_path": pdf_path,
                    "extraction_result": result
                })
            except Exception as e:
                self.log_error(f"Failed to extract from {pdf_path}", e)
                financial_results.append({
                    "pdf_path": pdf_path,
                    "extraction_result": {"status": "error", "error": str(e)}
                })
        
        return financial_results
    
    async def cancel_job(self, job_id: str) -> bool:
        """
        Cancel a running job.
        """
        if job_id not in self.active_jobs:
            return False
        
        self.active_jobs[job_id]["status"] = "cancelled"
        self.log_info(f"Job {job_id} cancelled")
        return True
    
    def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """
        Get current job status.
        """
        return self.active_jobs.get(job_id)
    
    def list_active_jobs(self) -> List[str]:
        """
        List all active job IDs.
        """
        return [job_id for job_id, job in self.active_jobs.items() 
                if job["status"] in ["running", "starting"]]