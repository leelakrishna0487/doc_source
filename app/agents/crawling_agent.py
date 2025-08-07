from typing import List, Optional, Dict, Any
import logging
import asyncio
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import re
from datetime import datetime, timezone

class CrawlingAgent:
    """
    Enhanced crawling agent with financial document detection capabilities.
    
    This agent provides improved crawling functionality with specific
    support for identifying and prioritizing financial documents.
    """
    def __init__(self, base_urls: List[str], deep_crawl: bool = False, user_agent: Optional[str] = None, max_depth: Optional[int] = None, max_pages: Optional[int] = None):
        self.base_urls = base_urls
        self.deep_crawl = deep_crawl
        import os
        env_user_agent = os.getenv("CRAWL4AI_USER_AGENT")
        self.user_agent = user_agent or env_user_agent or "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/116.0.0.0 Safari/537.36"
        self.max_depth = max_depth or 3
        self.max_pages = max_pages or 100
        self.logger = logging.getLogger(__name__)
        
        # Financial document indicators
        self.financial_url_patterns = [
            r'investor.*relations?',
            r'annual.*report',
            r'quarterly.*report',
            r'financial.*statement',
            r'sec.*filing',
            r'10-[kq]',
            r'earnings',
            r'financial.*results'
        ]
        
        # File extensions that often contain financial documents
        self.financial_file_extensions = ['.pdf', '.doc', '.docx', '.xls', '.xlsx']

    def crawl(self) -> List[Dict[str, Any]]:
        """
        Enhanced crawl method with financial document detection.
        
        Returns:
            List[Dict[str, Any]]: List of discovered documents with enhanced metadata
        """
        try:
            self.logger.info(f"Starting enhanced crawl of {len(self.base_urls)} URLs")
            results = []
            visited_urls = set()
            
            for base_url in self.base_urls:
                # Crawl the base URL and potentially follow links
                crawl_results = self._crawl_url_recursive(
                    base_url, 
                    visited_urls, 
                    depth=0
                )
                results.extend(crawl_results)
            
            self.logger.info(f"Enhanced crawl completed. Processed {len(results)} documents")
            return results
            
        except Exception as e:
            self.logger.error(f"Enhanced crawling failed: {e}")
            return []
    
    def _crawl_url_recursive(
        self, 
        url: str, 
        visited_urls: set, 
        depth: int = 0
    ) -> List[Dict[str, Any]]:
        """
        Recursively crawl URLs with depth control.
        
        Args:
            url: URL to crawl
            visited_urls: Set of already visited URLs
            depth: Current crawl depth
            
        Returns:
            List[Dict[str, Any]]: List of discovered documents
        """
        results = []
        
        # Check depth limit
        if depth >= self.max_depth:
            return results
        
        # Check if URL already visited
        if url in visited_urls:
            return results
        
        # Check page limit
        if len(visited_urls) >= self.max_pages:
            return results
        
        visited_urls.add(url)
        
        try:
            # Crawl the current URL
            doc = self._crawl_single_url(url, depth)
            if doc:
                results.append(doc)
                
                # If deep crawl is enabled and we haven't reached max depth
                if self.deep_crawl and depth < self.max_depth - 1:
                    # Extract and follow financial-related links
                    financial_links = self._extract_financial_links(doc)
                    
                    for link_url in financial_links[:10]:  # Limit to 10 links per page
                        if link_url not in visited_urls:
                            child_results = self._crawl_url_recursive(
                                link_url, 
                                visited_urls, 
                                depth + 1
                            )
                            results.extend(child_results)
            
        except Exception as e:
            self.logger.error(f"Failed to crawl {url}: {e}")
            # Add failed result
            results.append({
                "source_url": url,
                "error": str(e),
                "status": "failed",
                "depth": depth,
                "crawled_at": datetime.now(timezone.utc).isoformat()
            })
        
        return results
    
    def _crawl_single_url(self, url: str, depth: int = 0) -> Optional[Dict[str, Any]]:
        """
        Crawl a single URL and extract document information.
        
        Args:
            url: URL to crawl
            depth: Crawl depth
            
        Returns:
            Optional[Dict[str, Any]]: Document information or None if failed
        """
        try:
            # Make HTTP request
            headers = {
                'User-Agent': self.user_agent,
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
            }
            
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            # Parse HTML content
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract document metadata
            title = soup.find('title')
            title_text = title.get_text().strip() if title else ""
            
            # Extract meta description
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            description = meta_desc.get('content', '') if meta_desc else ''
            
            # Extract all links
            links = self._extract_all_links(soup, url)
            
            # Calculate financial relevance score
            financial_score = self._calculate_financial_relevance_score(
                url, title_text, description, response.text
            )
            
            # Extract company information if available
            company_info = self._extract_company_info(soup)
            
            # Create enhanced document result
            doc = {
                "source_url": url,
                "title": title_text,
                "description": description,
                "html_content": response.text,
                "links": links,
                "status_code": response.status_code,
                "content_type": response.headers.get('content-type', ''),
                "content_length": len(response.text),
                "depth": depth,
                "financial_score": financial_score,
                "is_likely_financial": financial_score > 0.5,
                "company_info": company_info,
                "crawled_at": datetime.now(timezone.utc).isoformat(),
                "response_headers": dict(response.headers)
            }
            
            self.logger.info(
                f"Successfully crawled: {url} "
                f"(financial_score: {financial_score:.2f}, depth: {depth})"
            )
            
            return doc
            
        except Exception as e:
            self.logger.error(f"Failed to crawl single URL {url}: {e}")
            return None
    
    def _extract_all_links(self, soup: BeautifulSoup, base_url: str) -> List[Dict[str, Any]]:
        """
        Extract all links from the page with enhanced metadata.
        
        Args:
            soup: BeautifulSoup object
            base_url: Base URL for resolving relative links
            
        Returns:
            List[Dict[str, Any]]: List of link information
        """
        links = []
        
        for link in soup.find_all('a', href=True):
            href = link['href']
            absolute_url = urljoin(base_url, href)
            link_text = link.get_text().strip()
            
            # Determine link type
            link_type = self._classify_link_type(absolute_url, link_text)
            
            # Calculate financial relevance of the link
            financial_relevance = self._calculate_link_financial_relevance(
                absolute_url, link_text
            )
            
            link_info = {
                "doc_url": absolute_url,
                "text": link_text,
                "link_type": link_type,
                "financial_relevance": financial_relevance,
                "is_financial": financial_relevance > 0.3
            }
            
            links.append(link_info)
        
        # Sort links by financial relevance (highest first)
        links.sort(key=lambda x: x['financial_relevance'], reverse=True)
        
        return links[:100]  # Limit to top 100 links
    
    def _extract_financial_links(self, doc: Dict[str, Any]) -> List[str]:
        """
        Extract URLs that are likely to contain financial documents.
        
        Args:
            doc: Document information
            
        Returns:
            List[str]: List of financial-related URLs
        """
        financial_links = []
        
        for link in doc.get('links', []):
            if link.get('is_financial', False):
                financial_links.append(link['doc_url'])
        
        return financial_links
    
    def _classify_link_type(self, url: str, link_text: str) -> str:
        """
        Classify the type of link based on URL and text.
        
        Args:
            url: Link URL
            link_text: Link text
            
        Returns:
            str: Link type classification
        """
        url_lower = url.lower()
        text_lower = link_text.lower()
        
        # Check for file downloads
        for ext in self.financial_file_extensions:
            if url_lower.endswith(ext):
                return "file_download"
        
        # Check for financial document patterns
        financial_patterns = [
            'annual report', 'quarterly report', '10-k', '10-q', '8-k',
            'financial statement', 'earnings', 'investor relations',
            'sec filing', 'proxy statement'
        ]
        
        for pattern in financial_patterns:
            if pattern in text_lower or pattern.replace(' ', '-') in url_lower:
                return "financial_document"
        
        # Check for investor relations
        if 'investor' in url_lower or 'investor' in text_lower:
            return "investor_relations"
        
        # Default classification
        if url_lower.startswith('http'):
            return "external_page"
        else:
            return "internal_page"
    
    def _calculate_financial_relevance_score(
        self, 
        url: str, 
        title: str, 
        description: str, 
        content: str
    ) -> float:
        """
        Calculate how likely a document is to contain financial information.
        
        Args:
            url: Document URL
            title: Document title
            description: Meta description
            content: Full content
            
        Returns:
            float: Financial relevance score (0.0 to 1.0)
        """
        score = 0.0
        
        # Combine all text for analysis
        all_text = f"{url} {title} {description} {content}".lower()
        
        # Check URL patterns (high weight)
        for pattern in self.financial_url_patterns:
            if re.search(pattern, url.lower()):
                score += 0.3
        
        # Check for financial keywords
        financial_keywords = [
            'financial', 'annual report', 'quarterly report', 'earnings',
            'balance sheet', 'income statement', 'cash flow', 'sec filing',
            '10-k', '10-q', '8-k', 'investor relations', 'financial results',
            'revenue', 'profit', 'assets', 'liabilities', 'equity'
        ]
        
        keyword_matches = sum(1 for keyword in financial_keywords if keyword in all_text)
        keyword_score = min(keyword_matches / len(financial_keywords), 1.0)
        score += keyword_score * 0.4
        
        # Check for financial file types
        if any(ext in url.lower() for ext in self.financial_file_extensions):
            score += 0.2
        
        # Check for numerical data (financial documents often have lots of numbers)
        number_pattern = r'\$[\d,]+|\d+\.\d+%|\d{4}-\d{2}-\d{2}'
        number_matches = len(re.findall(number_pattern, content))
        if number_matches > 10:
            score += 0.1
        
        return min(score, 1.0)
    
    def _calculate_link_financial_relevance(self, url: str, link_text: str) -> float:
        """
        Calculate financial relevance of a specific link.
        
        Args:
            url: Link URL
            link_text: Link text
            
        Returns:
            float: Financial relevance score (0.0 to 1.0)
        """
        score = 0.0
        
        # Combine URL and text for analysis
        combined_text = f"{url} {link_text}".lower()
        
        # High-value financial indicators
        high_value_patterns = [
            'annual report', '10-k', '10-q', 'financial statement',
            'earnings report', 'sec filing'
        ]
        
        for pattern in high_value_patterns:
            if pattern in combined_text:
                score += 0.4
        
        # Medium-value financial indicators
        medium_value_patterns = [
            'investor', 'financial', 'earnings', 'quarterly',
            'results', 'filing'
        ]
        
        for pattern in medium_value_patterns:
            if pattern in combined_text:
                score += 0.2
        
        # File type bonus
        if any(ext in url.lower() for ext in self.financial_file_extensions):
            score += 0.3
        
        return min(score, 1.0)
    
    def _extract_company_info(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """
        Extract company information from the page.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Dict[str, Any]: Company information
        """
        company_info = {}
        
        # Try to extract company name from various sources
        # Check meta tags
        company_meta = soup.find('meta', attrs={'name': 'company'})
        if company_meta:
            company_info['name'] = company_meta.get('content', '')
        
        # Check for common company name patterns in title
        title = soup.find('title')
        if title:
            title_text = title.get_text()
            # Look for patterns like "Company Name - Investor Relations"
            if ' - ' in title_text:
                potential_company = title_text.split(' - ')[0].strip()
                if len(potential_company) < 100:  # Reasonable company name length
                    company_info['name'] = potential_company
        
        # Try to extract ticker symbol
        ticker_patterns = [
            r'\b[A-Z]{1,5}\b',  # 1-5 uppercase letters
            r'NYSE:\s*([A-Z]+)',
            r'NASDAQ:\s*([A-Z]+)'
        ]
        
        page_text = soup.get_text()
        for pattern in ticker_patterns:
            matches = re.findall(pattern, page_text)
            if matches:
                # Take the first reasonable match
                for match in matches:
                    if isinstance(match, tuple):
                        match = match[0] if match else ''
                    if 2 <= len(match) <= 5:
                        company_info['ticker'] = match
                        break
                if 'ticker' in company_info:
                    break
        
        return company_info


