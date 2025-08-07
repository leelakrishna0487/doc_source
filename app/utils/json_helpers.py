"""
JSON utility functions for processing LLM responses and data manipulation.
"""
import re
import json
from typing import Any, Dict, Optional


def extract_json_from_llm_response(result_text: str) -> Dict[str, Any]:
    """
    Utility function for robust JSON extraction from LLM output.
    
    Args:
        result_text: Raw text response from LLM
        
    Returns:
        Parsed JSON dictionary or empty dict if extraction fails
    """
    cleaned = result_text.strip()
    cleaned = re.sub(r'^```json\s*', '', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'^```\s*', '', cleaned)
    cleaned = re.sub(r'```$', '', cleaned)
    
    # Find the first complete JSON object (supports nested braces)
    brace_count = 0
    start = None
    for i, c in enumerate(cleaned):
        if c == '{':
            if brace_count == 0:
                start = i
            brace_count += 1
        elif c == '}':
            brace_count -= 1
            if brace_count == 0 and start is not None:
                candidate = cleaned[start:i+1]
                try:
                    return json.loads(candidate)
                except Exception:
                    continue
    
    print(f"[WARNING] Could not extract valid JSON from response: {result_text}")
    return {}


def remove_additional_properties(obj: Any) -> Any:
    """
    Recursively remove 'additionalProperties' keys from nested dictionaries.
    Used for cleaning JSON schemas for certain LLM providers.
    
    Args:
        obj: Object to clean (dict, list, or primitive)
        
    Returns:
        Cleaned object with additionalProperties removed
    """
    if isinstance(obj, dict):
        return {k: remove_additional_properties(v) for k, v in obj.items() if k != "additionalProperties"}
    elif isinstance(obj, list):
        return [remove_additional_properties(i) for i in obj]
    else:
        return obj