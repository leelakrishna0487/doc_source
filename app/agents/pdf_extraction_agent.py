from typing import Optional, Dict, Any
import pdfplumber
import os
from dotenv import load_dotenv
import json
import litellm
from litellm import LiteLLM
import pydantic_ai
from pydantic import BaseModel

load_dotenv()

from app.models.pydantic.financial_models import PDFExtractionResult
from app.agents.base import BaseAgent, AgentStatus
from app.tools.financial_extraction_tool import FinancialExtractionTool
from app.utils.text_processing import chunk_text_with_overlap, aggregate_results

# --- Full pydantic-ai agentic workflow for financial PDF extraction ---
from pydantic_ai.agent import Agent, Tool
from dataclasses import dataclass


@dataclass
class FinancialExtractionAgentConfig:
    model: str
    provider: str
    schema: type
    max_tokens: int = 8000
    chunk_overlap: float = 0.15  # 15% overlap



class FinancialExtractionAgent(BaseAgent):
    """
    Agentic workflow for extracting structured financial data from PDFs using chunking, overlap, aggregation, and LiteLLM backend.
    """
    def __init__(self, config: FinancialExtractionAgentConfig):
        super().__init__("FinancialExtractionAgent")
        self.config = config
    
    async def execute(self, pdf_path: str, *args, **kwargs) -> Dict[str, Any]:
        """
        Execute the financial extraction agent with BaseAgent interface.
        """
        await self.start()
        try:
            self.set_status(AgentStatus.RUNNING)
            self.log_info(f"Extracting financial data from: {pdf_path}")
            result = self.extract(pdf_path)
            self.set_status(AgentStatus.COMPLETED)
            self._emit_event("financial_extraction_completed", {
                "pdf_path": pdf_path,
                "success": result is not None
            })
            return {
                "status": "success",
                "result": result.dict() if result else None
            }
        except Exception as e:
            self.log_error("Financial extraction failed", e)
            self.set_status(AgentStatus.FAILED)
            return {
                "status": "error",
                "error": str(e),
                "result": None
            }
        finally:
            await self.stop()



    def extract(self, pdf_path: str) -> Optional[PDFExtractionResult]:
        """
        Enhanced extraction:
        - Extracts both tables (as markdown) and plain text from each PDF page.
        - Chunks by table and text section, not just by tokens.
        - Sends each chunk to the LLM with a prompt that covers both tabular and paragraph/inline data, and supports all period types.
        - Aggregates results into a single PDFExtractionResult.
        """
        import copy
        with pdfplumber.open(pdf_path) as pdf:
            text_chunks = []
            for page in pdf.pages:
                # Extract tables as markdown
                tables = page.extract_tables()
                for table in tables:
                    if table and len(table) > 1:
                        headers = table[0]
                        rows = table[1:]
                        # Convert None values in headers to empty strings
                        headers = [str(h) if h is not None else "" for h in headers]
                        md_table = "| " + " | ".join(headers) + " |\n"
                        md_table += "| " + " | ".join(["---"] * len(headers)) + " |\n"
                        for row in rows:
                            md_table += "| " + " | ".join(str(cell) if cell is not None else "" for cell in row) + " |\n"
                        text_chunks.append(md_table)
                # Extract plain text (excluding tables)
                text = page.extract_text() or ''
                if text.strip():
                    text_chunks.append(text)

        schema_json = self.config.schema.schema_json()
        tool = FinancialExtractionTool(
            model=self.config.model,
            provider=self.config.provider,
            schema=self.config.schema
        )
        results = []
        for chunk in text_chunks:
            # Enhanced prompt for both tables and text, supporting multi-period extraction
            prompt = (
                "You are a financial analyst. Your task is to extract structured financial information from a financial filing document. "
                "The data may appear in tables (markdown) or in paragraphs/inline text. "
                "Extract all available periods (years, quarters, or custom periods such as 'Q1 2024', 'FY 2023', etc.) for each metric. "
                "Return ONLY valid JSON matching the following schema (no extra text, no commentary):\n"
                f"{schema_json}\n"
                "If you cannot extract any data, return an empty JSON object: {}\n"
                "Text or table to extract from:\n"
                f"{chunk}"
            )
            result = tool.run(chunk, schema_json=prompt)  # Pass prompt as chunk for tool.run
            if result:
                results.append(result)
        agg = aggregate_results(results)
        try:
            return PDFExtractionResult(**agg)
        except Exception as e:
            print(f"[FinancialExtractionAgent] Aggregation failed: {e}")
            return None

# --- Legacy extraction agent (migrate to above agent for future extensibility) ---

