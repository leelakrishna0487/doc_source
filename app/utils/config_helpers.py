"""
Configuration helper utilities for crawling and extraction operations.
"""
import os
import json
from typing import List, Dict, Any, Optional
from urllib.parse import urlparse


def get_allowed_domains(urls: List[str]) -> List[str]:
    """
    Extract allowed domains from URLs.
    
    Args:
        urls: List of URLs to extract domains from
        
    Returns:
        List of unique domains (without www prefix)
    """
    domains = set()
    for url in urls:
        parsed = urlparse(url)
        if parsed.hostname:
            domains.add(parsed.hostname.replace('www.', ''))
    return list(domains)


def get_allowed_content_types() -> List[str]:
    """
    Get default allowed content types for crawling.
    
    Returns:
        List of MIME types that should be processed
    """
    return ["text/html", "application/pdf", "application/javascript"]


def get_url_patterns() -> List[str]:
    """
    Get default URL patterns for filtering relevant content.
    
    Returns:
        List of URL patterns to match against
    """
    return [
        "*download*", 
        "*downloads*",
        "*annual*",
        "*quarterly*",
        "*filing*",
        "*report*"
    ]


def get_keywords() -> List[str]:
    """
    Get default keywords for relevance scoring.
    
    Returns:
        List of keywords that indicate relevant content
    """
    return [
        "annual filing",
        "quarterly report", 
        "download",
        "downloads",
        "financial statement",
        "earnings"
    ]


def get_max_depth() -> int:
    """
    Get default maximum crawling depth.
    
    Returns:
        Default depth limit for crawling operations
    """
    return 2


def get_max_pages() -> int:
    """
    Get default maximum pages to crawl.
    
    Returns:
        Default page limit for crawling operations
    """
    return 100


def validate_url(url: Optional[str]) -> bool:
    """
    Validate if a URL is properly formatted and uses allowed schemes.
    
    Args:
        url: URL string to validate
        
    Returns:
        True if URL is valid, False otherwise
    """
    if not url:
        return False
    
    try:
        parsed = urlparse(url)
        return parsed.scheme in ['http', 'https'] and bool(parsed.netloc)
    except Exception:
        return False


def load_config(config_path: str) -> Dict[str, Any]:
    """
    Load configuration from a JSON file.
    
    Args:
        config_path: Path to the configuration file
        
    Returns:
        Dictionary containing configuration data, empty dict if file not found or invalid
    """
    if not os.path.exists(config_path):
        return {}
    
    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}


def merge_configs(base_config: Dict[str, Any], override_config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge two configuration dictionaries, with override_config taking precedence.
    Supports nested dictionary merging.
    
    Args:
        base_config: Base configuration dictionary
        override_config: Override configuration dictionary
        
    Returns:
        Merged configuration dictionary
    """
    result = base_config.copy()
    
    for key, value in override_config.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_configs(result[key], value)
        else:
            result[key] = value
    
    return result