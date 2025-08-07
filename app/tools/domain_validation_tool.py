"""
Domain Validation Tool

Tool for validating domain names and URLs for crawling operations.
"""

import re
import socket
from typing import List, Optional, Dict, Any
from urllib.parse import urlparse
from pydantic import BaseModel, Field
from enum import Enum


class ValidationStatus(str, Enum):
    """Domain validation status"""
    VALID = "valid"
    INVALID = "invalid"
    WARNING = "warning"
    UNKNOWN = "unknown"


class DomainValidationResult(BaseModel):
    """Result of domain validation"""
    domain: str = Field(..., description="Domain name that was validated")
    status: ValidationStatus = Field(..., description="Validation status")
    is_valid: bool = Field(..., description="Whether domain is valid")
    errors: List[str] = Field(default_factory=list, description="Validation errors")
    warnings: List[str] = Field(default_factory=list, description="Validation warnings")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class DomainValidationTool:
    """Tool for validating domains and URLs"""
    
    def __init__(self):
        """Initialize the domain validation tool"""
        self.blocked_domains = {
            'localhost', '127.0.0.1', '0.0.0.0',
            'example.com', 'example.org', 'example.net',
            'test.com', 'test.org', 'test.net'
        }
        
        self.suspicious_tlds = {
            '.tk', '.ml', '.ga', '.cf', '.gq'  # Free TLDs often used for spam
        }
    
    def validate_domain(self, domain: str) -> DomainValidationResult:
        """
        Validate a domain name
        
        Args:
            domain: Domain name to validate
            
        Returns:
            DomainValidationResult with validation status
        """
        errors = []
        warnings = []
        metadata = {}
        
        # Basic format validation
        if not domain:
            errors.append("Domain cannot be empty")
            return DomainValidationResult(
                domain=domain,
                status=ValidationStatus.INVALID,
                is_valid=False,
                errors=errors
            )
        
        # Remove protocol if present
        if '://' in domain:
            parsed = urlparse(domain if domain.startswith(('http://', 'https://')) else f'http://{domain}')
            domain = parsed.netloc
        
        # Check for blocked domains
        if domain.lower() in self.blocked_domains:
            errors.append(f"Domain '{domain}' is blocked")
        
        # Check for suspicious TLDs
        for tld in self.suspicious_tlds:
            if domain.lower().endswith(tld):
                warnings.append(f"Domain uses suspicious TLD: {tld}")
        
        # Basic domain format validation
        domain_pattern = re.compile(
            r'^(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)*[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?$'
        )
        
        if not domain_pattern.match(domain):
            errors.append(f"Invalid domain format: {domain}")
        
        # Check domain length
        if len(domain) > 253:
            errors.append("Domain name too long (max 253 characters)")
        
        # Try DNS resolution (optional check)
        try:
            socket.gethostbyname(domain)
            metadata['dns_resolvable'] = True
        except socket.gaierror:
            warnings.append(f"Domain '{domain}' does not resolve to an IP address")
            metadata['dns_resolvable'] = False
        
        # Determine overall status
        if errors:
            status = ValidationStatus.INVALID
            is_valid = False
        elif warnings:
            status = ValidationStatus.WARNING
            is_valid = True
        else:
            status = ValidationStatus.VALID
            is_valid = True
        
        return DomainValidationResult(
            domain=domain,
            status=status,
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
            metadata=metadata
        )
    
    def validate_url(self, url: str) -> DomainValidationResult:
        """
        Validate a URL
        
        Args:
            url: URL to validate
            
        Returns:
            DomainValidationResult with validation status
        """
        errors = []
        warnings = []
        metadata = {}
        
        if not url:
            errors.append("URL cannot be empty")
            return DomainValidationResult(
                domain="",
                status=ValidationStatus.INVALID,
                is_valid=False,
                errors=errors
            )
        
        try:
            parsed = urlparse(url)
            
            # Check scheme
            if not parsed.scheme:
                errors.append("URL must include a scheme (http:// or https://)")
            elif parsed.scheme not in ['http', 'https']:
                warnings.append(f"Unusual URL scheme: {parsed.scheme}")
            
            # Check netloc (domain)
            if not parsed.netloc:
                errors.append("URL must include a domain")
                return DomainValidationResult(
                    domain="",
                    status=ValidationStatus.INVALID,
                    is_valid=False,
                    errors=errors
                )
            
            # Validate the domain part
            domain_result = self.validate_domain(parsed.netloc)
            
            # Add URL-specific metadata
            metadata.update(domain_result.metadata)
            metadata.update({
                'scheme': parsed.scheme,
                'path': parsed.path,
                'has_query': bool(parsed.query),
                'has_fragment': bool(parsed.fragment)
            })
            
            # Combine errors and warnings
            errors.extend(domain_result.errors)
            warnings.extend(domain_result.warnings)
            
            # Check for potentially problematic URLs
            if parsed.path and len(parsed.path) > 1000:
                warnings.append("URL path is very long")
            
            if parsed.query and len(parsed.query) > 1000:
                warnings.append("URL query string is very long")
            
            # Determine overall status
            if errors:
                status = ValidationStatus.INVALID
                is_valid = False
            elif warnings:
                status = ValidationStatus.WARNING
                is_valid = True
            else:
                status = ValidationStatus.VALID
                is_valid = True
            
            return DomainValidationResult(
                domain=parsed.netloc,
                status=status,
                is_valid=is_valid,
                errors=errors,
                warnings=warnings,
                metadata=metadata
            )
            
        except Exception as e:
            errors.append(f"Failed to parse URL: {str(e)}")
            return DomainValidationResult(
                domain="",
                status=ValidationStatus.INVALID,
                is_valid=False,
                errors=errors,
                metadata=metadata
            )
    
    def validate_urls(self, urls: List[str]) -> List[DomainValidationResult]:
        """
        Validate multiple URLs
        
        Args:
            urls: List of URLs to validate
            
        Returns:
            List of DomainValidationResult objects
        """
        return [self.validate_url(url) for url in urls]
    
    def get_valid_urls(self, urls: List[str]) -> List[str]:
        """
        Filter list of URLs to only include valid ones
        
        Args:
            urls: List of URLs to filter
            
        Returns:
            List of valid URLs
        """
        results = self.validate_urls(urls)
        return [result.domain for result in results if result.is_valid]