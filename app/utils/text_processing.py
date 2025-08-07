"""
Text processing utilities for content manipulation and analysis.
"""
from typing import List, Dict, Any
from collections import Counter


def chunk_text_with_overlap(text: str, max_tokens: int, overlap_ratio: float) -> List[str]:
    """
    Split text into overlapping chunks based on token count.
    
    Args:
        text: Text to chunk
        max_tokens: Maximum tokens per chunk
        overlap_ratio: Ratio of overlap between chunks (0.0 to 1.0)
        
    Returns:
        List of text chunks with specified overlap
    """
    words = text.split()
    chunk_size = max_tokens
    overlap = int(chunk_size * overlap_ratio)
    chunks = []
    i = 0
    
    while i < len(words):
        chunk = words[i:i+chunk_size]
        chunks.append(" ".join(chunk))
        if i + chunk_size >= len(words):
            break
        i += chunk_size - overlap
    
    return chunks


def aggregate_results(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Aggregate multiple extraction results into a single result.
    Prefers fully populated results and uses intelligent field merging.
    
    Args:
        results: List of extraction result dictionaries
        
    Returns:
        Aggregated result dictionary
    """
    if not results:
        return {}
    
    # If any result is fully populated, prefer it
    for result in results:
        if all(v not in (None, "", [], {}) for v in result.values()):
            print("[DEBUG] Using fully populated chunk result.")
            return result
    
    # Otherwise, aggregate field by field
    agg = {}
    keys = set().union(*(r.keys() for r in results))
    
    for k in keys:
        values = [r[k] for r in results if k in r and r[k] not in (None, "", [], {})]
        if not values:
            continue
        
        if isinstance(values[0], list):
            # Flatten and deduplicate
            agg[k] = list({item for sublist in values for item in sublist})
        elif isinstance(values[0], dict):
            # Recursively aggregate dicts
            agg[k] = aggregate_results(values)
        else:
            # For scalars, pick the most common value
            agg[k] = Counter(values).most_common(1)[0][0]
    
    print("[DEBUG] Aggregated result:", agg)
    return agg