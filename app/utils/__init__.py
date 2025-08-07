"""Generic helper functions module."""

from .config_helpers import (
    get_allowed_domains,
    get_allowed_content_types,
    get_url_patterns,
    get_keywords,
    get_max_depth,
    get_max_pages
)

from .json_helpers import (
    extract_json_from_llm_response,
    remove_additional_properties
)

from .text_processing import (
    chunk_text_with_overlap,
    aggregate_results
)