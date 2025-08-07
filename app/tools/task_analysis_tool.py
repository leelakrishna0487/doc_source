# Task Analysis Tools
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
import re


class SimilarTaskSuggestion(BaseModel):
    """Suggestion for similar task patterns"""
    pattern_name: str
    similarity_score: float = Field(ge=0.0, le=1.0)
    description: str
    suggested_modifications: List[str] = Field(default_factory=list)


class TaskComplexityAnalysis(BaseModel):
    """Analysis of task complexity"""
    complexity_score: int = Field(ge=0, le=5)
    complexity_factors: List[str]
    recommended_depth: int = Field(ge=1, le=5)
    estimated_time_minutes: int


class TaskAnalysisTool:
    """Tool for analyzing tasks and providing suggestions"""
    
    def __init__(self, task_patterns: Dict[str, Dict[str, Any]]):
        self.task_patterns = task_patterns
        
        # Sample keywords for pattern matching
        self.sample_keywords = {
            "executive_contacts": ["executive", "contact", "ceo", "cfo", "management", "leadership"],
            "financial_reports": ["financial", "report", "earnings", "revenue", "quarterly", "annual"],
            "product_information": ["product", "price", "specification", "catalog", "shop"],
            "news_articles": ["news", "article", "press", "announcement", "media"],
            "job_postings": ["job", "career", "position", "hiring", "employment"],
            "real_estate": ["property", "real estate", "house", "apartment", "rent", "sale"]
        }
    
    def suggest_similar_patterns(self, task_description: str) -> List[SimilarTaskSuggestion]:
        """Suggest similar task patterns based on description."""
        task_lower = task_description.lower()
        suggestions = []
        
        for pattern_name, pattern_info in self.task_patterns.items():
            # Calculate similarity based on keyword overlap
            pattern_keywords = [kw.lower() for kw in pattern_info.get('keywords', [])]
            matches = sum(1 for keyword in pattern_keywords if keyword in task_lower)
            similarity = matches / max(len(pattern_keywords), 1)
            
            if similarity > 0.2:  # Threshold for relevance
                modifications = []
                if similarity < 0.8:
                    modifications.append(f"Adjust keywords for '{task_description}' context")
                    modifications.append("Review domain suggestions for relevance")
                
                suggestions.append(SimilarTaskSuggestion(
                    pattern_name=pattern_name,
                    similarity_score=similarity,
                    description=pattern_info.get('description', f"Pattern for {pattern_name}"),
                    suggested_modifications=modifications
                ))
        
        # Sort by similarity score
        suggestions.sort(key=lambda x: x.similarity_score, reverse=True)
        return suggestions[:3]  # Return top 3 suggestions
    
    def analyze_task_complexity(self, task_description: str) -> TaskComplexityAnalysis:
        """Analyze the complexity and requirements of the task."""
        task_lower = task_description.lower()
        
        # Complexity indicators
        complexity_score = 0
        complexity_factors = []
        
        # Check for specific company/entity mentions
        if any(company in task_lower for company in ['ibm', 'apple', 'microsoft', 'google']):
            complexity_score += 1
            complexity_factors.append("Specific company mentioned")
        
        # Check for data type complexity
        if any(term in task_lower for term in ['financial', 'quarterly', 'annual']):
            complexity_score += 2
            complexity_factors.append("Financial data requires structured extraction")
        
        # Check for time sensitivity
        if any(term in task_lower for term in ['latest', 'recent', 'current', 'new']):
            complexity_score += 1
            complexity_factors.append("Time-sensitive data requires recent content focus")
        
        # Check for multi-source requirements
        if any(term in task_lower for term in ['compare', 'multiple', 'various', 'different']):
            complexity_score += 2
            complexity_factors.append("Multi-source comparison increases complexity")
        
        return TaskComplexityAnalysis(
            complexity_score=min(complexity_score, 5),  # Cap at 5
            complexity_factors=complexity_factors,
            recommended_depth=min(2 + complexity_score // 2, 4),
            estimated_time_minutes=max(5, complexity_score * 10)
        )
    
    def extract_keywords_from_text(self, text: str) -> List[str]:
        """Extract potential keywords from text using simple heuristics"""
        # Remove common stop words and extract meaningful terms
        stop_words = {
            "the", "a", "an", "and", "or", "but", "in", "on", "at",
            "to", "for", "of", "with", "by", "from", "up", "about",
            "into", "through", "during", "before", "after", "above",
            "below", "between", "among", "is", "are", "was", "were",
            "be", "been", "being", "have", "has", "had", "do", "does",
            "did", "will", "would", "could", "should", "may", "might",
            "must", "can", "this", "that", "these", "those", "i", "you",
            "he", "she", "it", "we", "they", "me", "him", "her", "us",
            "them", "my", "your", "his", "her", "its", "our", "their"
        }
        
        # Extract words (alphanumeric sequences)
        words = re.findall(r'\b[a-zA-Z][a-zA-Z0-9]*\b', text.lower())
        
        # Filter out stop words and short words
        keywords = [word for word in words if word not in stop_words and len(word) > 2]
        
        # Return unique keywords, preserving order
        seen = set()
        unique_keywords = []
        for keyword in keywords:
            if keyword not in seen:
                seen.add(keyword)
                unique_keywords.append(keyword)
        
        return unique_keywords[:20]  # Limit to top 20 keywords