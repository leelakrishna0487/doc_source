#!/usr/bin/env python3
"""
FilterChain Configuration Examples

This script demonstrates various FilterChain configurations for different use cases.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models.pydantic.crawl_models import (
    FilterChainConfig, URLPatternFilter, DomainFilter, ContentTypeFilter,
    ContentRelevanceFilter, SEOFilter, ExclusionConfig, FilterType, PatternType,
    CrawlConfig, CrawlStrategy
)
from app.config.validation import validate_config

def create_financial_filter_chain():
    """Create a FilterChain optimized for financial document crawling"""
    
    return FilterChainConfig(
        enabled=True,
        
        # URL Pattern Filter - Focus on financial content
        url_pattern_filter=URLPatternFilter(
            enabled=True,
            include_patterns=[
                "*financial*", "*annual*", "*quarterly*", "*investor*",
                "*earnings*", "*report*", "*.pdf", "*10-k*", "*10-q*",
                "*proxy*", "*sec*", "*filing*"
            ],
            exclude_patterns=[
                "*.css", "*.js", "*.png", "*.jpg", "*.gif", "*.svg",
                "*admin*", "*login*", "*search*", "*page=*", "*comment*",
                "*social*", "*advertisement*"
            ],
            pattern_type=PatternType.WILDCARD,
            case_sensitive=False
        ),
        
        # Domain Filter - Block irrelevant domains
        domain_filter=DomainFilter(
            enabled=True,
            include_domains=[],  # Allow all domains
            exclude_domains=["spam.com", "ads.com"],
            block_social_media=True,
            block_advertising=True
        ),
        
        # Content Type Filter - Focus on documents and web pages
        content_type_filter=ContentTypeFilter(
            enabled=True,
            allowed_types=[
                "text/html", "text/plain", "application/pdf",
                "application/msword", 
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                "application/json", "application/xml"
            ],
            blocked_types=[
                "image/*", "video/*", "audio/*", "application/zip",
                "application/x-executable"
            ],
            max_size_mb=100.0  # Large PDFs are common for financial documents
        ),
        
        # Content Relevance Filter - Financial keywords
        content_relevance_filter=ContentRelevanceFilter(
            enabled=True,
            query_text="financial annual quarterly earnings revenue profit balance sheet cash flow",
            keywords=[
                "financial", "annual", "quarterly", "earnings", "revenue",
                "profit", "loss", "balance", "sheet", "cash", "flow",
                "assets", "liabilities", "equity", "income", "expenses"
            ],
            priority_keywords=[
                "annual report", "quarterly report", "10-K", "10-Q",
                "earnings report", "financial statement", "balance sheet",
                "cash flow statement", "income statement"
            ],
            min_similarity_score=0.3,
            keyword_weight=0.7,
            use_semantic_search=True
        ),
        
        # SEO Filter - Ensure quality content
        seo_filter=SEOFilter(
            enabled=True,
            require_title=True,
            require_meta_description=False,
            min_word_count=200,  # Financial documents should have substantial content
            max_word_count=None,
            require_headings=False,
            penalize_duplicate_content=True,
            boost_structured_data=True,
            language_filter="en"
        ),
        
        # Exclusion Config - Remove noise
        exclusion_config=ExclusionConfig(
            enabled=True,
            min_word_count=100,
            excluded_tags=["form", "header", "footer", "nav", "aside", "script", "style"],
            excluded_classes=[
                "advertisement", "ads", "sidebar", "popup", "modal",
                "social-share", "comments", "related-articles"
            ],
            excluded_ids=["header", "footer", "nav", "sidebar", "ads", "comments"],
            exclude_external_links=False,
            exclude_social_links=True,
            exclude_external_images=True,
            max_image_size_mb=10.0
        ),
        
        # Optimal filter order for financial content
        filter_order=[
            FilterType.DOMAIN,
            FilterType.URL_PATTERN,
            FilterType.CONTENT_TYPE,
            FilterType.SEO,
            FilterType.CONTENT_RELEVANCE
        ],
        
        parallel_processing=True,
        cache_results=True,
        cache_ttl_seconds=3600
    )

def create_news_filter_chain():
    """Create a FilterChain optimized for news article crawling"""
    
    return FilterChainConfig(
        enabled=True,
        
        url_pattern_filter=URLPatternFilter(
            enabled=True,
            include_patterns=[
                "*news*", "*article*", "*story*", "*press*", "*blog*",
                "*post*", "*/20[0-9][0-9]/*", "*/article/*", "*/news/*"
            ],
            exclude_patterns=[
                "*.css", "*.js", "*.png", "*.jpg", "*comment*",
                "*advertisement*", "*ads*", "*social*", "*share*"
            ],
            pattern_type=PatternType.WILDCARD
        ),
        
        domain_filter=DomainFilter(
            enabled=True,
            block_social_media=True,
            block_advertising=True
        ),
        
        content_type_filter=ContentTypeFilter(
            enabled=True,
            allowed_types=["text/html", "text/plain"],
            max_size_mb=5.0  # News articles are typically smaller
        ),
        
        seo_filter=SEOFilter(
            enabled=True,
            require_title=True,
            min_word_count=300,  # News articles should have substantial content
            require_headings=True,
            language_filter="en"
        ),
        
        exclusion_config=ExclusionConfig(
            enabled=True,
            min_word_count=200,
            excluded_classes=[
                "advertisement", "sidebar", "comments", "social-share",
                "related-articles", "newsletter-signup"
            ],
            exclude_social_links=True
        )
    )

def create_academic_filter_chain():
    """Create a FilterChain optimized for academic paper crawling"""
    
    return FilterChainConfig(
        enabled=True,
        
        url_pattern_filter=URLPatternFilter(
            enabled=True,
            include_patterns=[
                "*.pdf", "*paper*", "*research*", "*journal*", "*academic*",
                "*publication*", "*arxiv*", "*doi*", "*abstract*"
            ],
            exclude_patterns=[
                "*advertisement*", "*social*", "*comment*", "*.css", "*.js"
            ]
        ),
        
        content_type_filter=ContentTypeFilter(
            enabled=True,
            allowed_types=["application/pdf", "text/html", "text/plain"],
            max_size_mb=50.0  # Academic papers can be large
        ),
        
        content_relevance_filter=ContentRelevanceFilter(
            enabled=True,
            keywords=[
                "research", "study", "analysis", "methodology", "results",
                "conclusion", "abstract", "introduction", "literature"
            ],
            min_similarity_score=0.4,
            use_semantic_search=True
        ),
        
        seo_filter=SEOFilter(
            enabled=True,
            min_word_count=1000,  # Academic papers are typically long
            boost_structured_data=True
        ),
        
        exclusion_config=ExclusionConfig(
            enabled=True,
            min_word_count=500,
            exclude_external_images=True
        )
    )

def create_ecommerce_filter_chain():
    """Create a FilterChain optimized for e-commerce product crawling"""
    
    return FilterChainConfig(
        enabled=True,
        
        url_pattern_filter=URLPatternFilter(
            enabled=True,
            include_patterns=[
                "*product*", "*item*", "*/p/*", "*/products/*",
                "*catalog*", "*shop*", "*buy*"
            ],
            exclude_patterns=[
                "*cart*", "*checkout*", "*account*", "*login*",
                "*review*", "*comment*", "*.css", "*.js"
            ]
        ),
        
        content_relevance_filter=ContentRelevanceFilter(
            enabled=True,
            keywords=[
                "price", "product", "description", "specifications",
                "features", "reviews", "rating", "availability"
            ],
            min_similarity_score=0.3
        ),
        
        seo_filter=SEOFilter(
            enabled=True,
            require_title=True,
            min_word_count=100,
            boost_structured_data=True  # Product schema is important
        ),
        
        exclusion_config=ExclusionConfig(
            enabled=True,
            excluded_classes=[
                "advertisement", "recommended", "related-products",
                "social-share", "reviews", "comments"
            ],
            exclude_social_links=True
        )
    )

def demonstrate_filter_chain_usage():
    """Demonstrate how to use FilterChain configurations"""
    
    print("🔧 FilterChain Configuration Examples\n")
    
    # Example 1: Financial Document Crawling
    print("1. Financial Document Crawling Configuration:")
    financial_chain = create_financial_filter_chain()
    
    financial_crawl_config = CrawlConfig(
        max_depth=3,
        max_urls=500,
        strategy=CrawlStrategy.BEST_FIRST,
        filter_chain=financial_chain
    )
    
    # Validate the configuration
    result = validate_config('crawl', financial_crawl_config.dict())
    print(f"   ✓ Configuration valid: {result.is_valid}")
    if result.warnings:
        print(f"   ⚠ Warnings: {len(result.warnings)}")
    
    print(f"   • URL patterns: {len(financial_chain.url_pattern_filter.include_patterns)} include, {len(financial_chain.url_pattern_filter.exclude_patterns)} exclude")
    print(f"   • Content types: {len(financial_chain.content_type_filter.allowed_types)} allowed")
    print(f"   • Keywords: {len(financial_chain.content_relevance_filter.keywords)} total")
    
    # Example 2: News Article Crawling
    print("\n2. News Article Crawling Configuration:")
    news_chain = create_news_filter_chain()
    
    news_crawl_config = CrawlConfig(
        max_depth=2,
        max_urls=200,
        strategy=CrawlStrategy.BREADTH_FIRST,
        filter_chain=news_chain
    )
    
    result = validate_config('crawl', news_crawl_config.dict())
    print(f"   ✓ Configuration valid: {result.is_valid}")
    print(f"   • Min word count: {news_chain.seo_filter.min_word_count}")
    print(f"   • Requires title: {news_chain.seo_filter.require_title}")
    print(f"   • Requires headings: {news_chain.seo_filter.require_headings}")
    
    # Example 3: Academic Paper Crawling
    print("\n3. Academic Paper Crawling Configuration:")
    academic_chain = create_academic_filter_chain()
    
    academic_crawl_config = CrawlConfig(
        max_depth=2,
        max_urls=100,
        strategy=CrawlStrategy.DEPTH_FIRST,
        filter_chain=academic_chain
    )
    
    result = validate_config('crawl', academic_crawl_config.dict())
    print(f"   ✓ Configuration valid: {result.is_valid}")
    print(f"   • Max file size: {academic_chain.content_type_filter.max_size_mb}MB")
    print(f"   • Min word count: {academic_chain.seo_filter.min_word_count}")
    print(f"   • Semantic search: {academic_chain.content_relevance_filter.use_semantic_search}")
    
    # Example 4: E-commerce Product Crawling
    print("\n4. E-commerce Product Crawling Configuration:")
    ecommerce_chain = create_ecommerce_filter_chain()
    
    ecommerce_crawl_config = CrawlConfig(
        max_depth=2,
        max_urls=1000,
        strategy=CrawlStrategy.ADAPTIVE,
        filter_chain=ecommerce_chain
    )
    
    result = validate_config('crawl', ecommerce_crawl_config.dict())
    print(f"   ✓ Configuration valid: {result.is_valid}")
    print(f"   • Structured data boost: {ecommerce_chain.seo_filter.boost_structured_data}")
    print(f"   • Excluded classes: {len(ecommerce_chain.exclusion_config.excluded_classes)}")
    
    print("\n✅ All FilterChain configurations created and validated successfully!")
    
    # Show configuration export example
    print("\n📄 Configuration Export Example:")
    config_dict = financial_crawl_config.dict()
    print("   Configuration can be exported to JSON/YAML for storage and reuse")
    print(f"   • Total configuration keys: {len(config_dict)}")
    print(f"   • FilterChain keys: {len(config_dict['filter_chain'])}")

def show_validation_examples():
    """Show examples of configuration validation"""
    
    print("\n🔍 Configuration Validation Examples:")
    
    # Example of invalid configuration
    invalid_config = {
        'enabled': True,
        'url_pattern_filter': {
            'enabled': True,
            'include_patterns': ['*financial*'],
            'exclude_patterns': ['*financial*'],  # Conflict!
        },
        'content_relevance_filter': {
            'enabled': True,
            # Missing keywords or query_text
        }
    }
    
    result = validate_config('filter_chain', invalid_config)
    print(f"\n   Invalid Configuration Result:")
    print(f"   • Valid: {result.is_valid}")
    print(f"   • Errors: {len(result.errors)}")
    for error in result.errors[:3]:  # Show first 3 errors
        print(f"     - {error}")
    
    # Example of configuration with warnings
    warning_config = {
        'enabled': True,
        'url_pattern_filter': {
            'enabled': True,
            'include_patterns': ['*'] * 60,  # Too many patterns
        },
        'content_type_filter': {
            'enabled': True,
            'max_size_mb': 200.0  # Very large
        }
    }
    
    result = validate_config('filter_chain', warning_config)
    print(f"\n   Configuration with Warnings:")
    print(f"   • Valid: {result.is_valid}")
    print(f"   • Warnings: {len(result.warnings)}")
    for warning in result.warnings:
        print(f"     - {warning}")

if __name__ == "__main__":
    demonstrate_filter_chain_usage()
    show_validation_examples()
    
    print("\n🎯 Key Benefits of FilterChain Configuration:")
    print("   • Precise control over crawled content")
    print("   • Improved crawling efficiency and performance")
    print("   • Reduced noise and irrelevant content")
    print("   • Customizable for different use cases")
    print("   • Comprehensive validation and error reporting")
    print("   • Seamless integration with existing CrawlConfig")