"""
Financial extraction tool for processing PDF content using LLM backends.
"""
import os
import json
import re
import litellm
from typing import Dict, Any
from pydantic_ai.agent import Tool

from app.utils.json_helpers import extract_json_from_llm_response


class FinancialExtractionTool(Tool):
    """
    Tool for extracting structured financial data from a PDF chunk using litellm as backend.
    """
    def __init__(self, model: str, provider: str, schema: type):
        self.model = model
        self.provider = provider
        self.schema = schema

    def run(self, chunk: str, schema_json: str) -> dict:
        prompt = (
            "You are a financial analyst. Your task is to extract structured financial information from a financial filing document. "
            "Return ONLY valid JSON matching the following schema (no extra text, no commentary):\n"
            f"{schema_json}\n"
            "If you cannot extract any data, return an empty JSON object: {}\n"
            "Text to extract from:\n"
            f"{chunk}"
        )
        
        # Map provider to API key
        if self.provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
        elif self.provider == "openrouter":
            api_key = os.getenv("OPENROUTER_API_KEY")
        elif self.provider == "anthropic":
            api_key = os.getenv("ANTHROPIC_API_KEY")
        elif self.provider == "gemini":
            api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        else:
            raise ValueError(f"Unknown provider: {self.provider}")
        
        # Use structured output if supported by LiteLLM
        supports_structured = self.provider in ["openai", "gemini", "anthropic", "openrouter"]
        
        def remove_additional_properties(obj):
            if isinstance(obj, dict):
                return {k: remove_additional_properties(v) for k, v in obj.items() if k != "additionalProperties"}
            elif isinstance(obj, list):
                return [remove_additional_properties(i) for i in obj]
            else:
                return obj
        
        if supports_structured:
            if self.provider in ["gemini", "vertexai"]:
                # Clean schema for Gemini/VertexAI
                schema_dict = self.schema.model_json_schema() if hasattr(self.schema, 'model_json_schema') else self.schema.schema()
                cleaned_schema = remove_additional_properties(schema_dict)
                response_format = {
                    "type": "json_schema",
                    "json_schema": cleaned_schema,
                    "strict": True
                }
            else:
                response_format = self.schema
            
            completion_args = dict(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                api_key=api_key,
                temperature=0,
                response_format=response_format
            )
            
            if self.provider == "gemini":
                completion_args["provider"] = "gemini"
            
            response = litellm.completion(**completion_args)
            
            # If structured output, LiteLLM returns parsed object in .parsed
            parsed = response["choices"][0]["message"].get("parsed")
            if parsed:
                print(f"[DEBUG] LLM structured output parsed: {parsed}")
                return parsed
            else:
                # Fallback to manual extraction if for some reason .parsed missing
                result_text = response["choices"][0]["message"]["content"]
                print(f"[DEBUG] LLM raw response (no parsed): {result_text}")
                from app.utils.json_helpers import extract_json_from_llm_response
                parsed = extract_json_from_llm_response(result_text)
                if not parsed:
                    print(f"[WARNING] No valid JSON extracted from LLM output.")
                return parsed
        else:
            # Fallback for providers not supporting structured output
            completion_args = dict(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                api_key=api_key,
                temperature=0,
            )
            response = litellm.completion(**completion_args)
            result_text = response["choices"][0]["message"]["content"]
            print(f"[DEBUG] LLM raw response: {result_text}")
            from app.utils.json_helpers import extract_json_from_llm_response
            parsed = extract_json_from_llm_response(result_text)
            if not parsed:
                print(f"[WARNING] No valid JSON extracted from LLM output.")
            return parsed