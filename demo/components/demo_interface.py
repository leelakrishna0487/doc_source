"""
Demo Interface Component

Main Streamlit interface for the CrawlMaster demo showcase.
Handles user interaction, progress visualization, and results display.

This component implements:
- render_input_form(): Context and URL input with company presets
- show_progress(): Realistic progress bars and stage indicators with animation
- display_results(): Tabs for Crawling, Documents, Financial Data
- render_financial_data(): Comprehensive financial data presentation
- Caching system for quick re-runs of same scenarios

Requirements satisfied: 1.3, 7.1, 7.4, 7.5
Task 12 enhancements: Realistic timing, animated progress, caching
"""

import streamlit as st
import time
import hashlib
import json
from typing import Tuple, Optional, Dict, Any
from dataclasses import dataclass, asdict
from datetime import datetime

# Import demo components
from .context_processor import ContextProcessor, ContextAnalysis, Intent
from .crawling_simulator import CrawlingSimulator, CrawlResults, DocumentInfo
from .financial_extractor import FinancialExtractor, FinancialExtractionResult
from .results_presenter import ResultsPresenter

# Import for charts (with fallback)
try:
    import plotly.graph_objects as go
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False

@dataclass
class DemoResults:
    """Container for demo execution results"""
    context_analysis: Optional[ContextAnalysis] = None
    crawl_results: Optional[CrawlResults] = None
    financial_data: Optional[FinancialExtractionResult] = None
    processing_time: float = 0.0
    summary: str = ""
    stage_timings: Optional[Dict[str, float]] = None
    cached: bool = False

@dataclass
class ProgressStage:
    """Progress stage information with timing"""
    name: str
    description: str
    icon: str
    min_duration: float  # Minimum duration in seconds
    max_duration: float  # Maximum duration in seconds
    progress_start: int  # Starting progress percentage
    progress_end: int    # Ending progress percentage

class DemoInterface:
    """Main Streamlit interface for the CrawlMaster demo"""
    
    def __init__(self):
        """Initialize the demo interface"""
        self.results = DemoResults()
        self.context_processor = ContextProcessor()
        self.crawling_simulator = CrawlingSimulator()
        self.financial_extractor = FinancialExtractor()
        self.results_presenter = ResultsPresenter()
        
        # Initialize caching system
        self._init_cache()
        
        # Define realistic progress stages with enhanced timing
        self.progress_stages = [
            ProgressStage("context_analysis", "Analyzing context and intent", "🧠", 2.0, 4.0, 0, 15),
            ProgressStage("strategy_planning", "Planning crawling strategy", "🗺️", 1.5, 3.0, 15, 25),
            ProgressStage("crawling_simulation", "Intelligent crawling", "🕷️", 25.0, 35.0, 25, 60),
            ProgressStage("document_discovery", "Discovering financial documents", "📄", 3.0, 6.0, 60, 70),
            ProgressStage("pdf_processing", "Processing PDF documents", "📋", 8.0, 15.0, 70, 85),
            ProgressStage("financial_extraction", "Extracting financial data", "💰", 4.0, 8.0, 85, 95),
            ProgressStage("results_generation", "Generating final results", "📊", 1.0, 2.0, 95, 100)
        ]
        
    def render(self):
        """Render the complete demo interface"""
        # Header
        st.title("🕷️ CrawlMaster Showcase")
        st.markdown("**Intelligent Contextual Crawling & Financial Data Extraction**")
        st.divider()
        
        # Sidebar for navigation
        with st.sidebar:
            st.header("Navigation")
            demo_mode = st.selectbox(
                "Select Mode",
                ["Interactive", "Preset Scenarios", "Context Comparison"],
                help="Choose between custom input, predefined scenarios, or context strategy comparison"
            )
            
            # Cache statistics
            st.divider()
            st.subheader("⚡ Performance Stats")
            
            cache_stats = st.session_state.cache_stats
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Cache Hits", cache_stats['hits'])
                st.metric("Cache Misses", cache_stats['misses'])
            
            with col2:
                total_requests = cache_stats['hits'] + cache_stats['misses']
                hit_rate = (cache_stats['hits'] / total_requests * 100) if total_requests > 0 else 0
                st.metric("Hit Rate", f"{hit_rate:.1f}%")
                st.metric("Time Saved", f"{cache_stats['total_time_saved']:.1f}s")
            
            # Cache management
            if st.button("🗑️ Clear Cache", help="Clear all cached demo results"):
                st.session_state.demo_cache = {}
                st.session_state.cache_stats = {'hits': 0, 'misses': 0, 'total_time_saved': 0.0}
                st.success("Cache cleared!")
                st.rerun()
        
        if demo_mode == "Interactive":
            self._render_interactive_demo()
        elif demo_mode == "Preset Scenarios":
            self._render_preset_scenarios()
        else:
            self._render_context_comparison()
    
    def _render_interactive_demo(self):
        """Render the interactive demo interface"""
        # Input form
        context, base_url = self.render_input_form()
        
        if context and base_url:
            # Demo execution button
            if st.button("🚀 Start Demo", type="primary", use_container_width=True):
                self._execute_demo(context, base_url)
    
    def _render_preset_scenarios(self):
        """Render preset scenario selection with context comparison"""
        st.subheader("📋 Preset Demo Scenarios")
        
        # Enhanced scenarios with more detail
        scenarios = {
            "IBM Financial Data": {
                "key": "ibm_financial_data",
                "context": "Get me the latest financial data for IBM",
                "base_url": "ibm.com",
                "description": "Demonstrates contextual crawling of IBM's investor relations and extraction of 2024 financial data",
                "focus": "Comprehensive financial statements",
                "expected_docs": ["IBM 2024 Annual Report", "IBM Form 10-K", "Financial Statements"],
                "strategy": "Deep crawl of investor relations with focus on annual filings"
            },
            "Apple Quarterly Earnings": {
                "key": "apple_quarterly_earnings", 
                "context": "Get me Apple's quarterly earnings",
                "base_url": "apple.com",
                "description": "Shows context-aware discovery of Apple's quarterly reports and earnings data",
                "focus": "Quarterly earnings and performance metrics",
                "expected_docs": ["Apple 10-Q Filing", "Quarterly Earnings Release", "Investor Presentation"],
                "strategy": "Targeted crawl focusing on recent quarterly filings"
            },
            "IBM Annual Report Deep Dive": {
                "key": "ibm_annual_comprehensive",
                "context": "Extract comprehensive financial data from IBM's 2024 annual report",
                "base_url": "ibm.com",
                "description": "Comprehensive extraction from IBM's annual report with detailed analysis",
                "focus": "Complete annual financial analysis",
                "expected_docs": ["IBM 2024 Annual Report", "Management Discussion", "Financial Notes"],
                "strategy": "Comprehensive crawl with deep document analysis"
            },
            "Apple 10-K Filing Analysis": {
                "key": "apple_10k_filing",
                "context": "Get Apple's latest 10-K filing financial statements",
                "base_url": "apple.com", 
                "description": "Focused extraction from Apple's SEC 10-K filing",
                "focus": "SEC regulatory filing data",
                "expected_docs": ["Apple Form 10-K", "SEC Filing Documents", "Financial Statements"],
                "strategy": "Regulatory-focused crawl targeting SEC filings"
            }
        }
        
        # Scenario selection with enhanced display
        selected_scenario = st.selectbox(
            "Choose a scenario",
            list(scenarios.keys()),
            help="Select a predefined scenario to see context-specific crawling strategies"
        )
        
        if selected_scenario:
            scenario = scenarios[selected_scenario]
            
            # Display scenario details
            st.info(f"**Scenario**: {scenario['description']}")
            
            # Scenario details in expandable section
            with st.expander("📊 Scenario Details", expanded=True):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**Context & Strategy:**")
                    st.text_area("Context", value=scenario['context'], disabled=True, height=68)
                    st.text_input("Base URL", value=scenario['base_url'], disabled=True)
                    st.markdown(f"**Focus**: {scenario['focus']}")
                
                with col2:
                    st.markdown("**Expected Documents:**")
                    for doc in scenario['expected_docs']:
                        st.markdown(f"• {doc}")
                    
                    st.markdown("**Crawling Strategy:**")
                    st.caption(scenario['strategy'])
            
            # Context comparison feature
            st.subheader("🔍 Context Strategy Comparison")
            
            comparison_scenarios = [key for key in scenarios.keys() if key != selected_scenario]
            compare_with = st.selectbox(
                "Compare strategy with:",
                ["None"] + comparison_scenarios,
                help="Compare crawling strategies between different contexts"
            )
            
            if compare_with != "None":
                self._display_strategy_comparison(scenarios[selected_scenario], scenarios[compare_with])
            
            # Run scenario button
            col1, col2 = st.columns([3, 1])
            with col1:
                if st.button("🚀 Run Scenario", type="primary", use_container_width=True):
                    self._execute_demo(scenario['context'], scenario['base_url'])
            
            with col2:
                if st.button("📊 Show Strategy", use_container_width=True):
                    self._show_scenario_strategy(scenario)
    
    def render_input_form(self) -> Tuple[str, str]:
        """
        Render the context and URL input form with company presets.
        
        Returns:
            Tuple of (context, base_url) strings
        """
        st.subheader("🎯 Configuration")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Initialize session state for form values
            if 'form_context' not in st.session_state:
                st.session_state.form_context = ""
            if 'form_url' not in st.session_state:
                st.session_state.form_url = ""
                
            context = st.text_area(
                "Context (What do you want to extract?)",
                value=st.session_state.form_context,
                placeholder="e.g., Get me the latest financial data for IBM",
                help="Describe what financial information you want to extract",
                height=100,
                key="context_input"
            )
        
        with col2:
            base_url = st.text_input(
                "Base URL",
                value=st.session_state.form_url,
                placeholder="e.g., ibm.com",
                help="Starting URL for crawling",
                key="url_input"
            )
            
            # Company presets
            st.markdown("**Quick Presets:**")
            
            col_ibm, col_apple = st.columns(2)
            with col_ibm:
                if st.button("🏢 IBM", use_container_width=True):
                    st.session_state.form_context = "Get me the latest financial data for IBM"
                    st.session_state.form_url = "ibm.com"
                    st.rerun()
            
            with col_apple:
                if st.button("🍎 Apple", use_container_width=True):
                    st.session_state.form_context = "Get me Apple's quarterly earnings"
                    st.session_state.form_url = "apple.com"
                    st.rerun()
            
            # Additional preset options
            st.markdown("**More Options:**")
            if st.button("📊 IBM Annual Report", use_container_width=True):
                st.session_state.form_context = "Extract comprehensive financial data from IBM's 2024 annual report"
                st.session_state.form_url = "ibm.com"
                st.rerun()
                
            if st.button("📈 Apple 10-K Filing", use_container_width=True):
                st.session_state.form_context = "Get Apple's latest 10-K filing financial statements"
                st.session_state.form_url = "apple.com"
                st.rerun()
        
        # Update session state with current values
        st.session_state.form_context = context
        st.session_state.form_url = base_url
        
        return context, base_url
    
    def _get_intent_display(self, intent) -> str:
        """Helper method to get display string from intent (handles both enum and string)"""
        if hasattr(intent, 'value'):
            return intent.value.replace('_', ' ').title()
        else:
            return str(intent).replace('_', ' ').title()
    
    def _init_cache(self):
        """Initialize the caching system for demo results"""
        if 'demo_cache' not in st.session_state:
            st.session_state.demo_cache = {}
        if 'cache_stats' not in st.session_state:
            st.session_state.cache_stats = {
                'hits': 0,
                'misses': 0,
                'total_time_saved': 0.0
            }
    
    def _get_cache_key(self, context: str, base_url: str) -> str:
        """Generate a cache key for the given context and URL"""
        cache_data = {
            'context': context.strip().lower(),
            'base_url': base_url.strip().lower()
        }
        cache_string = json.dumps(cache_data, sort_keys=True)
        return hashlib.md5(cache_string.encode()).hexdigest()
    
    def _get_cached_results(self, context: str, base_url: str) -> Optional[DemoResults]:
        """Retrieve cached results if available"""
        cache_key = self._get_cache_key(context, base_url)
        cached_data = st.session_state.demo_cache.get(cache_key)
        
        if cached_data:
            st.session_state.cache_stats['hits'] += 1
            # Convert cached data back to DemoResults
            results = DemoResults(**cached_data)
            results.cached = True
            return results
        
        st.session_state.cache_stats['misses'] += 1
        return None
    
    def _cache_results(self, context: str, base_url: str, results: DemoResults):
        """Cache the demo results for future use"""
        cache_key = self._get_cache_key(context, base_url)
        # Convert results to dict for caching (excluding non-serializable objects)
        cache_data = {
            'processing_time': results.processing_time,
            'summary': results.summary,
            'stage_timings': results.stage_timings,
            'cached': False
        }
        st.session_state.demo_cache[cache_key] = cache_data
    
    def show_progress(self, stage_name: str, progress: int, details: Optional[Dict] = None):
        """
        Show enhanced progress with realistic timing, animation, and detailed stage information.
        
        Args:
            stage_name: Current processing stage name
            progress: Progress percentage (0-100)
            details: Optional details about current processing
        """
        # Find the current stage configuration
        current_stage = None
        for stage in self.progress_stages:
            if stage.name in stage_name.lower().replace(" ", "_"):
                current_stage = stage
                break
        
        if not current_stage:
            # Fallback for unknown stages
            current_stage = ProgressStage(stage_name, stage_name, "⚙️", 1.0, 2.0, progress, progress)
        
        # Create progress container with enhanced styling
        progress_container = st.container()
        
        with progress_container:
            # Enhanced stage header with timing info
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"### {current_stage.icon} {current_stage.description}")
            
            with col2:
                if details and 'elapsed_time' in details:
                    st.markdown(f"**Time:** {details['elapsed_time']:.1f}s")
            
            # Animated progress bar with color coding
            progress_color = self._get_progress_color(progress)
            
            # Create progress bar with custom styling
            progress_bar = st.progress(progress / 100)
            
            # Enhanced progress display
            col1, col2, col3 = st.columns([1, 2, 1])
            
            with col1:
                st.markdown(f"**{progress}%**")
            
            with col2:
                # Stage-specific progress messages
                progress_message = self._get_stage_progress_message(current_stage.name, progress, details)
                st.markdown(f"<div style='text-align: center; font-style: italic;'>{progress_message}</div>", 
                           unsafe_allow_html=True)
            
            with col3:
                if progress < 100:
                    st.markdown("🔄 Processing...")
                else:
                    st.markdown("✅ Complete")
            
            # Detailed stage information
            self._show_stage_details(current_stage.name, details)
            
            # Performance metrics if available
            if details and 'performance_metrics' in details:
                self._show_performance_metrics(details['performance_metrics'])
            
            return progress_bar
    
    def _get_progress_color(self, progress: int) -> str:
        """Get color coding for progress bar based on completion percentage"""
        if progress < 25:
            return "#ff6b6b"  # Red for starting
        elif progress < 50:
            return "#ffa726"  # Orange for early progress
        elif progress < 75:
            return "#42a5f5"  # Blue for mid progress
        elif progress < 95:
            return "#66bb6a"  # Green for near completion
        else:
            return "#4caf50"  # Dark green for completion
    
    def _get_stage_progress_message(self, stage_name: str, progress: int, details: Optional[Dict] = None) -> str:
        """Get contextual progress message based on stage and progress"""
        messages = {
            "context_analysis": [
                "Parsing user intent...",
                "Identifying target company...",
                "Determining data requirements...",
                "Finalizing analysis strategy..."
            ],
            "strategy_planning": [
                "Mapping investor relations structure...",
                "Prioritizing document types...",
                "Planning crawl depth and scope..."
            ],
            "crawling_simulation": [
                "Initializing intelligent crawler...",
                "Scanning investor relations pages...",
                "Discovering financial document links...",
                "Processing SEC filing references...",
                "Analyzing document relevance...",
                "Completing crawl coverage..."
            ],
            "document_discovery": [
                "Filtering relevant documents...",
                "Ranking by contextual relevance...",
                "Identifying duplicate sources..."
            ],
            "pdf_processing": [
                "Downloading PDF documents...",
                "Extracting text and tables...",
                "Processing financial statements...",
                "Validating data integrity..."
            ],
            "financial_extraction": [
                "Mapping to financial schemas...",
                "Extracting balance sheet data...",
                "Processing income statements...",
                "Analyzing cash flow data...",
                "Calculating confidence scores..."
            ],
            "results_generation": [
                "Compiling extraction results...",
                "Generating visualizations...",
                "Finalizing report..."
            ]
        }
        
        stage_messages = messages.get(stage_name, ["Processing..."])
        
        # Select message based on progress
        message_index = min(int(progress / (100 / len(stage_messages))), len(stage_messages) - 1)
        base_message = stage_messages[message_index]
        
        # Add specific details if available
        if details:
            if details.get('phase') == 'download' and 'document' in details:
                return f"Downloading {details['document']}..."
            elif details.get('phase') == 'processing' and 'document' in details:
                return f"Processing {details['document']}..."
            elif details.get('phase') == 'completed' and 'pages' in details:
                return f"Processed {details['pages']} pages, found {details.get('tables', 0)} tables"
        
        return base_message
    
    def _show_stage_details(self, stage_name: str, details: Optional[Dict] = None):
        """Show detailed information for the current stage"""
        if not details:
            return
        
        # Create expandable details section
        with st.expander("📊 Stage Details", expanded=False):
            if stage_name == "crawling_simulation":
                if 'pages_crawled' in details:
                    st.metric("Pages Crawled", details['pages_crawled'])
                if 'urls_processed' in details:
                    st.metric("URLs Processed", len(details['urls_processed']))
                if 'documents_found' in details:
                    st.metric("Documents Found", details['documents_found'])
            
            elif stage_name == "pdf_processing":
                if 'document' in details:
                    st.markdown(f"**Current Document:** {details['document']}")
                if 'pages' in details:
                    st.metric("Pages Processed", details['pages'])
                if 'tables' in details:
                    st.metric("Tables Extracted", details['tables'])
                if 'extraction_time' in details:
                    st.metric("Processing Time", f"{details['extraction_time']:.1f}s")
            
            elif stage_name == "financial_extraction":
                if 'confidence_scores' in details:
                    st.markdown("**Confidence Scores:**")
                    for component, score in details['confidence_scores'].items():
                        st.metric(component.replace('_', ' ').title(), f"{score:.1%}")
    
    def _show_performance_metrics(self, metrics: Dict):
        """Show performance metrics during processing"""
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if 'processing_speed' in metrics:
                st.metric("Processing Speed", f"{metrics['processing_speed']:.1f} docs/sec")
        
        with col2:
            if 'memory_usage' in metrics:
                st.metric("Memory Usage", f"{metrics['memory_usage']:.1f} MB")
        
        with col3:
            if 'efficiency_score' in metrics:
                st.metric("Efficiency", f"{metrics['efficiency_score']:.1%}")
    
    def display_results(self, results: DemoResults):
        """
        Display comprehensive demo results with tabs for Crawling, Documents, Financial Data.
        
        Args:
            results: DemoResults containing all execution results
        """
        if not results.context_analysis:
            st.warning("⚠️ No results to display. Please run the demo first.")
            return
            
        st.success("✅ Completed successfully!")
        
        # Results tabs with enhanced organization
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📊 Executive Summary", 
            "🕷️ Crawling Results", 
            "📄 Document Discovery", 
            "💰 Financial Data",
            "🔍 Quality Metrics"
        ])
        
        with tab1:
            self._display_summary(results)
        
        with tab2:
            self._display_crawling_results(results)
        
        with tab3:
            self._display_document_results(results)
        
        with tab4:
            self.render_financial_data(results.financial_data)
        
        with tab5:
            self._display_quality_metrics(results)
    
    def _display_summary(self, results: DemoResults):
        """Display executive summary of results"""
        st.subheader("📊 Executive Summary")
        
        # Generate summary if not provided
        if not results.summary and results.context_analysis:
            company = results.context_analysis.company
            intent = self._get_intent_display(results.context_analysis.intent)
            results.summary = f"Successfully demonstrated {intent.lower()} extraction for {company} using contextual crawling and intelligent document discovery."
        
        st.markdown(results.summary or "Demo execution completed successfully.")
        
        # Key metrics in enhanced layout
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            processing_time_display = f"{results.processing_time:.1f}s"
            if results.cached:
                processing_time_display += " (cached)"
            st.metric(
                "Processing Time", 
                processing_time_display,
                help="Total time for complete execution"
            )
        
        with col2:
            pages_crawled = results.crawl_results.pages_crawled if results.crawl_results else 0
            st.metric(
                "Pages Crawled", 
                pages_crawled,
                help="Number of web pages processed during crawling"
            )
        
        with col3:
            docs_found = results.crawl_results.documents_found if results.crawl_results else 0
            relevant_docs = len(results.crawl_results.relevant_documents) if results.crawl_results else 0
            st.metric(
                "Documents Found", 
                f"{relevant_docs}/{docs_found}",
                help="Relevant documents out of total documents discovered"
            )
        
        with col4:
            if results.financial_data and results.financial_data.confidence_scores:
                overall_confidence = results.financial_data.confidence_scores.get('overall', 0)
                st.metric(
                    "Extraction Confidence", 
                    f"{overall_confidence:.1%}",
                    help="Overall confidence in financial data extraction accuracy"
                )
            else:
                st.metric("Extraction Confidence", "N/A")
        
        # Stage timing breakdown
        if results.stage_timings:
            st.subheader("⏱️ Stage Performance Breakdown")
            
            # Create timing chart
            stage_names = []
            stage_times = []
            stage_percentages = []
            
            total_time = sum(results.stage_timings.values())
            
            for stage_name, stage_time in results.stage_timings.items():
                if stage_name == 'crawling_simulation':
                    display_name = 'Crawling'
                else:
                    display_name = stage_name.replace('_', ' ').title()
                stage_names.append(display_name)
                stage_times.append(stage_time)
                stage_percentages.append((stage_time / total_time) * 100 if total_time > 0 else 0)
            
            # Display timing table
            timing_data = {
                'Stage': stage_names,
                'Time (s)': [f"{t:.2f}" for t in stage_times],
                'Percentage': [f"{p:.1f}%" for p in stage_percentages]
            }
            
            import pandas as pd
            timing_df = pd.DataFrame(timing_data)
            st.dataframe(timing_df, use_container_width=True, hide_index=True)
            
            # Show performance insights
            if stage_times:
                longest_stage_idx = stage_times.index(max(stage_times))
                longest_stage = stage_names[longest_stage_idx]
                longest_time = stage_times[longest_stage_idx]
                
                st.info(f"💡 **Performance Insight**: {longest_stage} took the longest ({longest_time:.2f}s, {stage_percentages[longest_stage_idx]:.1f}% of total time)")
                
                if results.cached:
                    st.success("🚀 **Cache Hit**: This scenario was loaded from cache, saving significant processing time!")
        
        # Context analysis summary
        if results.context_analysis:
            st.subheader("🎯 Context Analysis Results")
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"**Company:** {results.context_analysis.company}")
                st.markdown(f"**Intent:** {self._get_intent_display(results.context_analysis.intent)}")
                st.markdown(f"**Time Period:** {results.context_analysis.time_period}")
            
            with col2:
                st.markdown("**Data Types Requested:**")
                for data_type in results.context_analysis.data_types:
                    st.markdown(f"• {data_type.replace('_', ' ').title()}")
                st.markdown(f"**Analysis Confidence:** {results.context_analysis.confidence:.1%}")
    
    def _display_crawling_results(self, results: DemoResults):
        """Display crawling results"""
        st.subheader("🕷️ Crawling Results")
        
        if not results.crawl_results:
            st.warning("No crawling results available.")
            return
        
        crawl_data = results.crawl_results
        
        # Crawling statistics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Pages Crawled", crawl_data.pages_crawled)
            st.metric("Crawl Time", f"{crawl_data.crawl_time:.1f}s")
        
        with col2:
            st.metric("Documents Found", crawl_data.documents_found)
            st.metric("Relevant Documents", len(crawl_data.relevant_documents))
        
        with col3:
            if crawl_data.relevant_documents:
                avg_relevance = sum(doc.relevance_score for doc in crawl_data.relevant_documents) / len(crawl_data.relevant_documents)
                st.metric("Avg Relevance Score", f"{avg_relevance:.2f}")
            
            duplicates = sum(1 for doc in crawl_data.relevant_documents if doc.is_duplicate)
            st.metric("Duplicates Detected", duplicates)
        
        # URLs processed
        st.subheader("🌐 URLs Processed")
        if crawl_data.urls_processed:
            for i, url in enumerate(crawl_data.urls_processed[:10], 1):  # Show first 10
                st.markdown(f"{i}. `{url}`")
            
            if len(crawl_data.urls_processed) > 10:
                st.caption(f"... and {len(crawl_data.urls_processed) - 10} more URLs")
        
        # Crawling strategy insights
        if results.context_analysis:
            st.subheader("🎯 Crawling Strategy")
            st.markdown("**Target Sections:**")
            target_sections = ["investor-relations", "annual-reports", "financial-information", "sec-filings"]
            for section in target_sections:
                st.markdown(f"• {section.replace('-', ' ').title()}")
            
            st.markdown("**Document Types Prioritized:**")
            doc_types = ["10-K Annual Report", "Annual Report PDF", "Quarterly Earnings", "Financial Statements"]
            for doc_type in doc_types:
                st.markdown(f"• {doc_type}")
    
    def _display_document_results(self, results: DemoResults):
        """Display document discovery results with source attribution"""
        st.subheader("📄 Document Discovery")
        
        if not results.crawl_results or not results.crawl_results.relevant_documents:
            st.warning("No documents discovered.")
            return
        
        documents = results.crawl_results.relevant_documents
        
        # Document summary
        st.markdown(f"**{len(documents)} relevant financial documents discovered:**")
        
        # Add source attribution section
        if results.context_analysis and results.context_analysis.company:
            company = results.context_analysis.company.upper()
            crawler = CrawlingSimulator()
            source_attribution = crawler.get_source_attribution(company)
            
            # Display source attribution
            with st.expander("🔗 Source Attribution & Document Provenance", expanded=False):
                presenter = ResultsPresenter()
                presenter.display_source_attribution(results.financial_data, source_attribution)
                
                # Display document provenance tracking
                st.markdown("---")
                presenter.display_document_provenance(documents)
        
        # Display documents in cards
        for i, doc in enumerate(documents, 1):
            with st.expander(f"📋 {doc.title}", expanded=(i == 1)):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"**URL:** `{doc.url}`")
                    st.markdown(f"**Document Type:** {doc.document_type}")
                    st.markdown(f"**Source:** {doc.source_type.replace('_', ' ').title()}")
                    
                    if doc.is_duplicate:
                        st.warning(f"🔄 Duplicate of: {doc.duplicate_of}")
                        if doc.duplicate_confidence:
                            st.caption(f"Confidence: {doc.duplicate_confidence:.1%}")
                
                with col2:
                    st.metric("Relevance Score", f"{doc.relevance_score:.2f}")
                    st.metric("File Size", doc.file_size)
                    
                    if doc.pages:
                        st.metric("Pages", doc.pages)
                    
                    if doc.tables_found:
                        st.metric("Tables Found", doc.tables_found)
                
                # Processing status
                status_color = {
                    "completed": "🟢",
                    "downloading": "🟡", 
                    "pending": "⚪",
                    "failed": "🔴"
                }.get(doc.download_status, "⚪")
                
                st.markdown(f"**Status:** {status_color} {doc.download_status.title()}")
                
                if doc.extraction_time:
                    st.caption(f"Processing time: {doc.extraction_time:.1f}s")
        
        # Document type breakdown
        st.subheader("📊 Document Type Analysis")
        doc_types = {}
        for doc in documents:
            doc_types[doc.document_type] = doc_types.get(doc.document_type, 0) + 1
        
        for doc_type, count in doc_types.items():
            st.markdown(f"• **{doc_type}:** {count} document{'s' if count != 1 else ''}")
        
        # Duplicate detection results
        duplicates = [doc for doc in documents if doc.is_duplicate]
        if duplicates:
            st.subheader("🔍 Duplicate Detection")
            st.markdown(f"**{len(duplicates)} duplicate document{'s' if len(duplicates) != 1 else ''} detected:**")
            
            for dup in duplicates:
                st.markdown(f"• `{dup.title}` is a duplicate of `{dup.duplicate_of}`")
                if dup.duplicate_confidence:
                    st.caption(f"  Confidence: {dup.duplicate_confidence:.1%}")
        
        # Source distribution
        st.subheader("🌐 Source Distribution")
        sources = {}
        for doc in documents:
            sources[doc.source_type] = sources.get(doc.source_type, 0) + 1
        
        for source, count in sources.items():
            st.markdown(f"• **{source.replace('_', ' ').title()}:** {count} document{'s' if count != 1 else ''}")
    
    def render_financial_data(self, financial_data: Optional[FinancialExtractionResult]):
        """
        Render comprehensive financial data presentation with charts and tables.
        
        Args:
            financial_data: FinancialExtractionResult containing extracted financial data
        """
        if not financial_data:
            st.warning("No financial data available.")
            return
        
        st.subheader("💰 Financial Data Extraction Results")
        
        # Document metadata
        st.markdown("### 📋 Document Information")
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"**Company:** {financial_data.company}")
            st.markdown(f"**Document Source:** {financial_data.document_source}")
            if financial_data.metadata:
                filing_type = financial_data.metadata.filing_type or "N/A"
                period_type = financial_data.metadata.period_type or "N/A"
                st.markdown(f"**Filing Type:** {filing_type}")
                st.markdown(f"**Period:** {period_type}")
        
        with col2:
            if financial_data.metadata:
                filing_date = financial_data.metadata.filing_date or "N/A"
                fiscal_year = financial_data.metadata.fiscal_year or "N/A"
                filing_source = financial_data.metadata.filing_source or "N/A"
                st.markdown(f"**Filing Date:** {filing_date}")
                st.markdown(f"**Fiscal Year:** {fiscal_year}")
                st.markdown(f"**Filing Source:** {filing_source}")
        
        # Add source verification summary
        # Get company from session state or financial data
        company = None
        if hasattr(st.session_state, 'current_results') and st.session_state.current_results:
            if st.session_state.current_results.context_analysis:
                company = st.session_state.current_results.context_analysis.company
        
        if company:
            crawler = CrawlingSimulator()
            source_attribution = crawler.get_source_attribution(company.upper())
            
            with st.expander("🔒 Source Verification & Reliability", expanded=False):
                presenter = ResultsPresenter()
                verification_summary = presenter.create_source_verification_summary(source_attribution)
                st.markdown(verification_summary)
        
        # Display document source links
        presenter = ResultsPresenter()
        presenter.display_document_source_links(financial_data)
        
        st.markdown("---")
        
        # Use results presenter for detailed financial data display
        if hasattr(self, 'results_presenter'):
            self.results_presenter.display_financial_data(financial_data)
        else:
            # Fallback display if results presenter not available
            self._display_financial_data_fallback(financial_data)
    
    def _display_financial_data_fallback(self, financial_data: FinancialExtractionResult):
        """Fallback method to display financial data if results presenter is not available"""
        
        # Financial statements tabs
        if any([financial_data.balance_sheet, financial_data.income_statement, financial_data.cash_flow_statement]):
            fin_tab1, fin_tab2, fin_tab3 = st.tabs(["📊 Balance Sheet", "💹 Income Statement", "💰 Cash Flow"])
            
            with fin_tab1:
                if financial_data.balance_sheet:
                    st.markdown("#### Balance Sheet")
                    st.json(financial_data.balance_sheet.dict() if hasattr(financial_data.balance_sheet, 'dict') else str(financial_data.balance_sheet))
                else:
                    st.info("Balance sheet data not available")
            
            with fin_tab2:
                if financial_data.income_statement:
                    st.markdown("#### Income Statement")
                    st.json(financial_data.income_statement.dict() if hasattr(financial_data.income_statement, 'dict') else str(financial_data.income_statement))
                else:
                    st.info("Income statement data not available")
            
            with fin_tab3:
                if financial_data.cash_flow_statement:
                    st.markdown("#### Cash Flow Statement")
                    st.json(financial_data.cash_flow_statement.dict() if hasattr(financial_data.cash_flow_statement, 'dict') else str(financial_data.cash_flow_statement))
                else:
                    st.info("Cash flow statement data not available")
        
        # Confidence scores
        if financial_data.confidence_scores:
            st.markdown("### 🎯 Extraction Confidence")
            conf_cols = st.columns(len(financial_data.confidence_scores))
            
            for i, (metric, score) in enumerate(financial_data.confidence_scores.items()):
                with conf_cols[i]:
                    st.metric(metric.replace('_', ' ').title(), f"{score:.1%}")
    
    def _display_quality_metrics(self, results: DemoResults):
        """Display quality metrics and validation results"""
        st.subheader("🔍 Quality Metrics & Validation")
        
        if not results.financial_data:
            st.warning("No quality metrics available.")
            return
        
        # Validation results
        if results.financial_data.validation_results:
            st.markdown("### ✅ Validation Results")
            validation = results.financial_data.validation_results
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Schema Validation", "✅ Passed" if validation.is_valid else "❌ Failed")
            with col2:
                st.metric("Confidence Score", f"{validation.confidence_score:.1%}")
            
            if validation.errors:
                st.markdown("**Validation Errors:**")
                for error in validation.errors:
                    st.error(error)
            
            if validation.warnings:
                st.markdown("**Warnings:**")
                for warning in validation.warnings:
                    st.warning(warning)
        
        # Confidence breakdown
        if results.financial_data.confidence_scores:
            st.markdown("### 📊 Confidence Score Breakdown")
            
            scores = results.financial_data.confidence_scores
            
            if PLOTLY_AVAILABLE:
                fig = go.Figure(data=[
                    go.Bar(
                        x=list(scores.keys()),
                        y=list(scores.values()),
                        text=[f"{v:.1%}" for v in scores.values()],
                        textposition='auto',
                    )
                ])
                
                fig.update_layout(
                    title="Extraction Confidence by Component",
                    xaxis_title="Financial Component",
                    yaxis_title="Confidence Score",
                    yaxis=dict(tickformat=".0%")
                )
                
                st.plotly_chart(fig, use_container_width=True)
            else:
                # Fallback to simple bar chart using Streamlit
                st.bar_chart(scores)
        
        # Processing metrics
        st.markdown("### ⚡ Processing Performance")
        perf_col1, perf_col2, perf_col3 = st.columns(3)
        
        with perf_col1:
            st.metric("Total Processing Time", f"{results.processing_time:.2f}s")
        
        with perf_col2:
            if results.crawl_results:
                st.metric("Crawling Efficiency", f"{results.crawl_results.pages_crawled / results.crawl_results.crawl_time:.1f} pages/sec")
        
        with perf_col3:
            if results.crawl_results and results.crawl_results.relevant_documents:
                avg_extraction_time = sum(doc.extraction_time or 0 for doc in results.crawl_results.relevant_documents) / len(results.crawl_results.relevant_documents)
                st.metric("Avg Extraction Time", f"{avg_extraction_time:.2f}s/doc")
    
    def _execute_demo(self, context: str, base_url: str):
        """
        Execute the complete demo workflow with enhanced timing, progress tracking, and caching.
        
        Args:
            context: User context describing what to extract
            base_url: Base URL for crawling
        """
        # Check cache first
        cached_results = self._get_cached_results(context, base_url)
        if cached_results:
            self._show_cached_results(cached_results, context, base_url)
            return
        
        start_time = time.time()
        stage_timings = {}
        
        # Create containers for progress display
        progress_container = st.container()
        results_container = st.container()
        
        with progress_container:
            st.markdown("### 🚀 Execution in Progress")
            
            # Enhanced progress tracking with realistic timing
            for stage in self.progress_stages:
                stage_start_time = time.time()
                
                # Execute stage with progressive updates
                if stage.name == "context_analysis":
                    context_analysis = self._execute_context_analysis_stage(stage, context, base_url)
                    if not context_analysis:
                        return
                
                elif stage.name == "strategy_planning":
                    crawling_strategy = self._execute_strategy_planning_stage(stage, context_analysis, base_url)
                    if not crawling_strategy:
                        return
                
                elif stage.name == "crawling_simulation":
                    crawl_results = self._execute_crawling_stage(stage, crawling_strategy, context_analysis)
                    if not crawl_results:
                        return
                
                elif stage.name == "document_discovery":
                    documents = self._execute_document_discovery_stage(stage, crawling_strategy, context_analysis)
                    crawl_results.relevant_documents = documents
                
                elif stage.name == "pdf_processing":
                    self._execute_pdf_processing_stage(stage, documents)
                
                elif stage.name == "financial_extraction":
                    company = context_analysis.company.lower()
                    financial_data = self._execute_financial_extraction_stage(stage, company, context)
                    if not financial_data:
                        return
                
                elif stage.name == "results_generation":
                    self._execute_results_generation_stage(stage)
                
                # Record stage timing
                stage_timings[stage.name] = time.time() - stage_start_time
            
            # Calculate total processing time
            processing_time = time.time() - start_time
            
            # Create comprehensive results
            self.results = DemoResults(
                context_analysis=context_analysis,
                crawl_results=crawl_results,
                financial_data=financial_data,
                processing_time=processing_time,
                stage_timings=stage_timings,
                summary=f"Successfully demonstrated {self._get_intent_display(context_analysis.intent).lower()} extraction for {context_analysis.company} using contextual crawling.",
                cached=False
            )
            
            # Cache results for future use
            self._cache_results(context, base_url, self.results)
            
            # Final completion message
            st.success(f"✅ Completed successfully in {processing_time:.1f} seconds!")
            time.sleep(1)
            
            # Clear progress and show results
            progress_container.empty()
            
        with results_container:
            st.session_state.current_results = self.results  # Store for source attribution
            self.display_results(self.results)
    
    def _show_cached_results(self, cached_results: DemoResults, context: str, base_url: str):
        """Show cached results with quick loading simulation"""
        st.info("🚀 Loading cached results for faster demonstration...")
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Quick loading simulation
        for i in range(101):
            progress_bar.progress(i / 100)
            if i < 30:
                status_text.text("Loading cached context analysis...")
            elif i < 60:
                status_text.text("Loading cached crawling results...")
            elif i < 90:
                status_text.text("Loading cached financial data...")
            else:
                status_text.text("Finalizing cached results...")
            time.sleep(0.02)  # Very fast loading for cached results
        
        # Update cache stats
        if cached_results.processing_time:
            st.session_state.cache_stats['total_time_saved'] += cached_results.processing_time
        
        # Show cache performance
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Cache Hit", "✅ Found")
        with col2:
            st.metric("Time Saved", f"{cached_results.processing_time:.1f}s")
        with col3:
            st.metric("Loading Time", "~2.0s")
        
        progress_bar.empty()
        status_text.empty()
        
        # Re-execute demo with cached data for display
        try:
            # Recreate full results from cache
            context_analysis = self.context_processor.parse_context(context)
            crawling_strategy = self.context_processor.determine_strategy(context_analysis, base_url)
            crawl_results = self.crawling_simulator.simulate_crawl(crawling_strategy, context_analysis=context_analysis)
            documents = self.crawling_simulator.discover_documents(crawling_strategy, context_analysis.company.lower(), context_analysis)
            crawl_results.relevant_documents = documents
            company = context_analysis.company.lower()
            financial_data = self.financial_extractor.extract_financial_data(company, context)
            
            # Create full results object
            full_results = DemoResults(
                context_analysis=context_analysis,
                crawl_results=crawl_results,
                financial_data=financial_data,
                processing_time=cached_results.processing_time,
                stage_timings=cached_results.stage_timings,
                summary=cached_results.summary,
                cached=True
            )
            
            self.display_results(full_results)
            
        except Exception as e:
            st.error(f"Error loading cached results: {str(e)}")
            # Fall back to normal execution without cache check
            self._execute_demo_without_cache(context, base_url)
    
    def _execute_context_analysis_stage(self, stage: ProgressStage, context: str, base_url: str):
        """Execute context analysis stage with progressive updates"""
        import random
        
        # Progressive updates within the stage
        for progress in range(stage.progress_start, stage.progress_end + 1, 3):
            elapsed_time = (progress - stage.progress_start) / (stage.progress_end - stage.progress_start) * stage.max_duration
            details = {
                'elapsed_time': elapsed_time,
                'phase': 'analysis'
            }
            self.show_progress(stage.description, progress, details)
            time.sleep(random.uniform(0.1, 0.3))
        
        try:
            context_analysis = self.context_processor.parse_context(context)
            return context_analysis
        except Exception as e:
            st.error(f"Context analysis failed: {str(e)}")
            return None
    
    def _execute_strategy_planning_stage(self, stage: ProgressStage, context_analysis, base_url: str):
        """Execute strategy planning stage with progressive updates"""
        import random
        
        for progress in range(stage.progress_start, stage.progress_end + 1, 2):
            elapsed_time = (progress - stage.progress_start) / (stage.progress_end - stage.progress_start) * stage.max_duration
            details = {
                'elapsed_time': elapsed_time,
                'phase': 'planning'
            }
            self.show_progress(stage.description, progress, details)
            time.sleep(random.uniform(0.1, 0.2))
        
        try:
            crawling_strategy = self.context_processor.determine_strategy(context_analysis, base_url)
            priority_urls = self.context_processor.prioritize_urls(crawling_strategy)
            return crawling_strategy
        except Exception as e:
            st.error(f"Strategy planning failed: {str(e)}")
            return None
    
    def _execute_crawling_stage(self, stage: ProgressStage, crawling_strategy, context_analysis):
        """Execute crawling stage with detailed progress"""
        import random
        
        # Create progress callback for detailed crawling updates
        def crawling_progress_callback(message, progress_percent, details):
            # Map crawling progress to stage progress range
            stage_progress = stage.progress_start + (progress_percent / 100) * (stage.progress_end - stage.progress_start)
            
            stage_details = {
                'elapsed_time': details.get('elapsed_time', 0),
                'phase': details.get('phase', 'crawling'),
                'pages_crawled': details.get('pages_crawled', 0),
                'urls_processed': details.get('urls_processed', []),
                'documents_found': details.get('documents_found', 0)
            }
            
            self.show_progress(f"Crawling: {message}", int(stage_progress), stage_details)
        
        try:
            crawl_results = self.crawling_simulator.simulate_crawl(
                crawling_strategy, 
                progress_callback=crawling_progress_callback,
                context_analysis=context_analysis
            )
            return crawl_results
        except Exception as e:
            st.error(f"Crawling failed: {str(e)}")
            return None
    
    def _execute_document_discovery_stage(self, stage: ProgressStage, crawling_strategy, context_analysis):
        """Execute document discovery stage"""
        import random
        
        for progress in range(stage.progress_start, stage.progress_end + 1, 2):
            elapsed_time = (progress - stage.progress_start) / (stage.progress_end - stage.progress_start) * stage.max_duration
            details = {
                'elapsed_time': elapsed_time,
                'phase': 'discovery'
            }
            self.show_progress(stage.description, progress, details)
            time.sleep(random.uniform(0.2, 0.4))
        
        try:
            documents = self.crawling_simulator.discover_documents(
                crawling_strategy, 
                context_analysis.company.lower(), 
                context_analysis
            )
            return documents
        except Exception as e:
            st.error(f"Document discovery failed: {str(e)}")
            return []
    
    def _execute_pdf_processing_stage(self, stage: ProgressStage, documents):
        """Execute PDF processing stage with detailed progress"""
        
        # Create progress callback for PDF processing
        def pdf_progress_callback(message, progress_percent, details):
            # Map PDF progress to stage progress range
            stage_progress = stage.progress_start + (progress_percent / 100) * (stage.progress_end - stage.progress_start)
            
            stage_details = {
                'elapsed_time': details.get('elapsed_time', 0),
                'phase': details.get('phase', 'processing'),
                'document': details.get('document', ''),
                'pages': details.get('pages', 0),
                'tables': details.get('tables', 0),
                'extraction_time': details.get('extraction_time', 0)
            }
            
            self.show_progress(f"PDF: {message}", int(stage_progress), stage_details)
        
        # Simulate PDF processing with progress callback
        processed_docs = self.crawling_simulator.simulate_pdf_download_and_processing(
            documents, 
            pdf_progress_callback
        )
        
        return processed_docs
    
    def _execute_financial_extraction_stage(self, stage: ProgressStage, company: str, context: str):
        """Execute financial data extraction stage"""
        import random
        
        for progress in range(stage.progress_start, stage.progress_end + 1, 2):
            elapsed_time = (progress - stage.progress_start) / (stage.progress_end - stage.progress_start) * stage.max_duration
            details = {
                'elapsed_time': elapsed_time,
                'phase': 'extraction'
            }
            self.show_progress(stage.description, progress, details)
            time.sleep(random.uniform(0.3, 0.6))
        
        try:
            financial_data = self.financial_extractor.extract_financial_data(company, context)
            validation_results = self.financial_extractor.validate_extraction(financial_data)
            financial_data.validation_results = validation_results
            return financial_data
        except Exception as e:
            st.error(f"Financial data extraction failed: {str(e)}")
            return None
    
    def _execute_results_generation_stage(self, stage: ProgressStage):
        """Execute results generation stage"""
        import random
        
        for progress in range(stage.progress_start, stage.progress_end + 1, 1):
            elapsed_time = (progress - stage.progress_start) / (stage.progress_end - stage.progress_start) * stage.max_duration
            details = {
                'elapsed_time': elapsed_time,
                'phase': 'generation'
            }
            self.show_progress(stage.description, progress, details)
            time.sleep(random.uniform(0.1, 0.2))
    
    def _execute_demo_without_cache(self, context: str, base_url: str):
        """Execute demo without checking cache (used as fallback)"""
        # Temporarily disable caching and re-run
        original_cache = st.session_state.demo_cache
        st.session_state.demo_cache = {}
        
        try:
            self._execute_demo(context, base_url)
        finally:
            # Restore original cache
            st.session_state.demo_cache = original_cache
    
    def _display_strategy_comparison(self, scenario1: Dict[str, Any], scenario2: Dict[str, Any]):
        """Display comparison between two context strategies"""
        st.markdown("### 🔄 Strategy Comparison")
        
        # Get context comparison
        comparison = self.context_processor.compare_context_strategies(
            scenario1['context'], 
            scenario2['context']
        )
        
        # Display side-by-side comparison
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"**Scenario 1**")
            st.caption(f"Context: {scenario1['context']}")
            
            analysis1 = comparison['context1']['analysis']
            strategy1 = comparison['context1']['strategy']
            
            st.markdown("**Analysis Results:**")
            st.markdown(f"• Intent: {analysis1.intent.replace('_', ' ').title()}")
            st.markdown(f"• Data Types: {', '.join([dt.replace('_', ' ').title() for dt in analysis1.data_types])}")
            st.markdown(f"• Time Period: {analysis1.time_period}")
            
            st.markdown("**Crawling Strategy:**")
            st.markdown(f"• Max Pages: {strategy1.max_pages}")
            st.markdown(f"• Target Sections: {len(strategy1.target_sections)}")
            st.markdown(f"• Document Types: {len(strategy1.document_types)}")
        
        with col2:
            st.markdown(f"**Scenario 2**")
            st.caption(f"Context: {scenario2['context']}")
            
            analysis2 = comparison['context2']['analysis']
            strategy2 = comparison['context2']['strategy']
            
            st.markdown("**Analysis Results:**")
            st.markdown(f"• Intent: {analysis2.intent.replace('_', ' ').title()}")
            st.markdown(f"• Data Types: {', '.join([dt.replace('_', ' ').title() for dt in analysis2.data_types])}")
            st.markdown(f"• Time Period: {analysis2.time_period}")
            
            st.markdown("**Crawling Strategy:**")
            st.markdown(f"• Max Pages: {strategy2.max_pages}")
            st.markdown(f"• Target Sections: {len(strategy2.target_sections)}")
            st.markdown(f"• Document Types: {len(strategy2.document_types)}")
        
        # Highlight key differences
        differences = comparison['differences']
        if any(differences.values()):
            st.markdown("### 🎯 Key Strategy Differences")
            
            if differences['intent_difference']:
                st.markdown("• **Different Intent Focus**: Strategies optimized for different types of financial analysis")
            
            if differences['data_types_difference']:
                st.markdown("• **Different Data Priorities**: Focus on different financial statement types")
            
            if differences['max_pages_difference']:
                st.markdown(f"• **Crawl Scope**: {strategy1.max_pages} vs {strategy2.max_pages} pages")
            
            if differences['target_sections_difference']:
                st.markdown("• **Target Sections**: Different website sections prioritized")
            
            if differences['document_types_difference']:
                st.markdown("• **Document Types**: Different document types prioritized")
        else:
            st.success("✅ Similar strategies - contexts have comparable crawling approaches")
    
    def _show_scenario_strategy(self, scenario: Dict[str, Any]):
        """Show detailed strategy for a specific scenario"""
        st.markdown("### 🎯 Detailed Crawling Strategy")
        
        # Parse the scenario context
        analysis = self.context_processor.parse_context(scenario['context'])
        strategy = self.context_processor.determine_strategy(analysis, scenario['base_url'])
        adaptations = self.context_processor.get_context_specific_adaptations(analysis)
        
        # Strategy overview
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Max Pages", strategy.max_pages)
            st.metric("Target Sections", len(strategy.target_sections))
        
        with col2:
            st.metric("Document Types", len(strategy.document_types))
            st.metric("Priority Keywords", len(strategy.priority_keywords))
        
        with col3:
            st.metric("URL Patterns", len(strategy.url_patterns))
            st.metric("Confidence", f"{analysis.confidence:.1%}")
        
        # Detailed breakdown
        tab1, tab2, tab3 = st.tabs(["🎯 Document Prioritization", "🔍 Extraction Focus", "⚙️ Crawl Parameters"])
        
        with tab1:
            st.markdown("**Document Prioritization Strategy:**")
            prioritization = adaptations['document_prioritization']
            
            for doc in prioritization:
                priority_color = {1: "🥇", 2: "🥈", 3: "🥉", 4: "4️⃣"}.get(doc['priority'], "📄")
                st.markdown(f"{priority_color} **{doc['type'].upper()}** - {doc['reason']}")
        
        with tab2:
            st.markdown("**Extraction Focus:**")
            focus = adaptations['extraction_focus']
            
            st.markdown("**Primary Statements:**")
            for stmt in focus['primary_statements']:
                st.markdown(f"• {stmt.replace('_', ' ').title()}")
            
            st.markdown("**Key Metrics:**")
            for metric in focus['key_metrics']:
                st.markdown(f"• {metric.replace('_', ' ').title()}")
            
            st.markdown(f"**Analysis Depth:** {focus['analysis_depth'].replace('_', ' ').title()}")
        
        with tab3:
            st.markdown("**Adaptive Crawl Parameters:**")
            params = adaptations['crawl_parameters']
            
            for param, value in params.items():
                st.markdown(f"• **{param.replace('_', ' ').title()}:** {value}")
            
            st.markdown("**Quality Thresholds:**")
            thresholds = adaptations['quality_thresholds']
            
            for threshold, value in thresholds.items():
                st.markdown(f"• **{threshold.replace('_', ' ').title()}:** {value:.1%}")
        
        # Target sections and document types
        st.markdown("### 🌐 Crawling Targets")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Target Website Sections:**")
            for section in strategy.target_sections:
                st.markdown(f"• {section.replace('-', ' ').title()}")
        
        with col2:
            st.markdown("**Priority Document Types:**")
            for doc_type in strategy.document_types:
                st.markdown(f"• {doc_type.replace('-', ' ').title()}")
        
        # URL patterns
        st.markdown("**Priority URL Patterns:**")
        for i, url in enumerate(strategy.url_patterns[:5], 1):  # Show first 5
            st.markdown(f"{i}. `{url}`")
        
        if len(strategy.url_patterns) > 5:
            st.caption(f"... and {len(strategy.url_patterns) - 5} more URL patterns")
    
    def _render_context_comparison(self):
        """Render context comparison and strategy analysis interface"""
        st.subheader("🔍 Context Strategy Comparison")
        st.markdown("Compare how different contexts lead to different crawling strategies and document prioritization.")
        
        # Get predefined scenarios for comparison
        predefined_scenarios = self.context_processor.get_predefined_scenarios()
        scenario_names = {
            "ibm_financial_data": "IBM Financial Data",
            "apple_quarterly_earnings": "Apple Quarterly Earnings", 
            "ibm_annual_comprehensive": "IBM Annual Report Deep Dive",
            "apple_10k_filing": "Apple 10-K Filing Analysis"
        }
        
        # Context comparison section
        st.markdown("### 📊 Compare Context Strategies")
        
        col1, col2 = st.columns(2)
        
        with col1:
            context1 = st.selectbox(
                "First Context",
                list(scenario_names.keys()),
                format_func=lambda x: scenario_names[x],
                key="context1"
            )
            
            if context1:
                scenario1 = predefined_scenarios[context1]
                st.text_area("Context 1", value=scenario1['context'], disabled=True, height=68)
        
        with col2:
            context2 = st.selectbox(
                "Second Context", 
                list(scenario_names.keys()),
                format_func=lambda x: scenario_names[x],
                key="context2"
            )
            
            if context2:
                scenario2 = predefined_scenarios[context2]
                st.text_area("Context 2", value=scenario2['context'], disabled=True, height=68)
        
        if context1 and context2 and context1 != context2:
            if st.button("🔄 Compare Strategies", type="primary", use_container_width=True):
                self._display_detailed_context_comparison(
                    predefined_scenarios[context1], 
                    predefined_scenarios[context2],
                    scenario_names[context1],
                    scenario_names[context2]
                )
        
        # Multiple context showcase
        st.markdown("### 🎯 Context Scenario Showcase")
        st.markdown("Explore how different contexts adapt crawling and extraction strategies:")
        
        # Create tabs for each scenario
        tab_names = list(scenario_names.values())
        tabs = st.tabs(tab_names)
        
        for i, (scenario_key, scenario_name) in enumerate(scenario_names.items()):
            with tabs[i]:
                scenario = predefined_scenarios[scenario_key]
                self._display_scenario_showcase(scenario, scenario_name)
    
    def _display_detailed_context_comparison(self, scenario1: Dict[str, Any], scenario2: Dict[str, Any], name1: str, name2: str):
        """Display detailed comparison between two contexts"""
        st.markdown("### 🔄 Detailed Strategy Comparison")
        
        # Get analyses and strategies
        analysis1 = self.context_processor.parse_predefined_scenario(scenario1.get('key', ''))
        analysis2 = self.context_processor.parse_predefined_scenario(scenario2.get('key', ''))
        
        if not analysis1 or not analysis2:
            # Fallback to regular parsing
            analysis1 = self.context_processor.parse_context(scenario1['context'])
            analysis2 = self.context_processor.parse_context(scenario2['context'])
        
        strategy1 = self.context_processor.determine_strategy(analysis1, scenario1.get('base_url', 'example.com'))
        strategy2 = self.context_processor.determine_strategy(analysis2, scenario2.get('base_url', 'example.com'))
        
        adaptations1 = self.context_processor.get_context_specific_adaptations(analysis1)
        adaptations2 = self.context_processor.get_context_specific_adaptations(analysis2)
        
        # Side-by-side comparison
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"#### 📊 {name1}")
            st.caption(f"Context: {scenario1['context']}")
            
            # Key metrics
            st.markdown("**Strategy Metrics:**")
            st.markdown(f"• Intent: {analysis1.intent.replace('_', ' ').title()}")
            st.markdown(f"• Max Pages: {strategy1.max_pages}")
            st.markdown(f"• Document Types: {len(strategy1.document_types)}")
            st.markdown(f"• Target Sections: {len(strategy1.target_sections)}")
            
            # Document prioritization
            st.markdown("**Document Priority:**")
            for doc in adaptations1['document_prioritization'][:3]:
                priority_icon = {1: "🥇", 2: "🥈", 3: "🥉"}.get(doc['priority'], "📄")
                st.markdown(f"{priority_icon} {doc['type'].upper()}")
            
            # Extraction focus
            st.markdown("**Extraction Focus:**")
            focus1 = adaptations1['extraction_focus']
            st.markdown(f"• Depth: {focus1['analysis_depth'].replace('_', ' ').title()}")
            st.markdown(f"• Primary: {', '.join(focus1['primary_statements'])}")
        
        with col2:
            st.markdown(f"#### 📊 {name2}")
            st.caption(f"Context: {scenario2['context']}")
            
            # Key metrics
            st.markdown("**Strategy Metrics:**")
            st.markdown(f"• Intent: {analysis2.intent.replace('_', ' ').title()}")
            st.markdown(f"• Max Pages: {strategy2.max_pages}")
            st.markdown(f"• Document Types: {len(strategy2.document_types)}")
            st.markdown(f"• Target Sections: {len(strategy2.target_sections)}")
            
            # Document prioritization
            st.markdown("**Document Priority:**")
            for doc in adaptations2['document_prioritization'][:3]:
                priority_icon = {1: "🥇", 2: "🥈", 3: "🥉"}.get(doc['priority'], "📄")
                st.markdown(f"{priority_icon} {doc['type'].upper()}")
            
            # Extraction focus
            st.markdown("**Extraction Focus:**")
            focus2 = adaptations2['extraction_focus']
            st.markdown(f"• Depth: {focus2['analysis_depth'].replace('_', ' ').title()}")
            st.markdown(f"• Primary: {', '.join(focus2['primary_statements'])}")
        
        # Highlight key differences
        st.markdown("### 🎯 Key Strategic Differences")
        
        differences = []
        
        if analysis1.intent != analysis2.intent:
            differences.append(f"**Intent Focus**: {analysis1.intent.replace('_', ' ').title()} vs {analysis2.intent.replace('_', ' ').title()}")
        
        if strategy1.max_pages != strategy2.max_pages:
            differences.append(f"**Crawl Scope**: {strategy1.max_pages} vs {strategy2.max_pages} pages")
        
        if set(strategy1.document_types) != set(strategy2.document_types):
            differences.append("**Document Types**: Different document types prioritized")
        
        if adaptations1['extraction_focus']['analysis_depth'] != adaptations2['extraction_focus']['analysis_depth']:
            depth1 = adaptations1['extraction_focus']['analysis_depth'].replace('_', ' ').title()
            depth2 = adaptations2['extraction_focus']['analysis_depth'].replace('_', ' ').title()
            differences.append(f"**Analysis Depth**: {depth1} vs {depth2}")
        
        if differences:
            for diff in differences:
                st.markdown(f"• {diff}")
        else:
            st.success("✅ Similar strategies - contexts have comparable approaches")
        
        # Strategy effectiveness comparison
        st.markdown("### ⚡ Strategy Effectiveness")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Scenario 1 Efficiency", f"{strategy1.max_pages / len(strategy1.document_types):.0f} pages/doc type")
            st.metric("Scenario 2 Efficiency", f"{strategy2.max_pages / len(strategy2.document_types):.0f} pages/doc type")
        
        with col2:
            st.metric("Scenario 1 Focus Score", f"{len(adaptations1['extraction_focus']['key_metrics']) * 0.2:.1f}")
            st.metric("Scenario 2 Focus Score", f"{len(adaptations2['extraction_focus']['key_metrics']) * 0.2:.1f}")
        
        with col3:
            st.metric("Scenario 1 Confidence", f"{analysis1.confidence:.1%}")
            st.metric("Scenario 2 Confidence", f"{analysis2.confidence:.1%}")
    
    def _display_scenario_showcase(self, scenario: Dict[str, Any], scenario_name: str):
        """Display showcase for a single scenario"""
        st.markdown(f"**Context**: {scenario['context']}")
        
        # Parse scenario
        if 'key' in scenario:
            analysis = self.context_processor.parse_predefined_scenario(scenario['key'])
        else:
            analysis = self.context_processor.parse_context(scenario['context'])
        
        if not analysis:
            st.error("Could not parse scenario")
            return
        
        strategy = self.context_processor.determine_strategy(analysis, scenario.get('base_url', 'example.com'))
        adaptations = self.context_processor.get_context_specific_adaptations(analysis)
        
        # Key characteristics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**Intent & Focus**")
            st.markdown(f"• Intent: {analysis.intent.replace('_', ' ').title()}")
            st.markdown(f"• Company: {analysis.company}")
            st.markdown(f"• Time Period: {analysis.time_period}")
        
        with col2:
            st.markdown("**Crawling Strategy**")
            st.markdown(f"• Max Pages: {strategy.max_pages}")
            st.markdown(f"• Document Types: {len(strategy.document_types)}")
            st.markdown(f"• URL Patterns: {len(strategy.url_patterns)}")
        
        with col3:
            st.markdown("**Extraction Focus**")
            focus = adaptations['extraction_focus']
            st.markdown(f"• Analysis Depth: {focus['analysis_depth'].replace('_', ' ').title()}")
            st.markdown(f"• Key Metrics: {len(focus['key_metrics'])}")
            st.markdown(f"• Primary Statements: {len(focus['primary_statements'])}")
        
        # Document prioritization
        st.markdown("**Document Prioritization Strategy:**")
        prioritization = adaptations['document_prioritization']
        
        for doc in prioritization[:4]:  # Show top 4
            priority_color = {1: "🥇", 2: "🥈", 3: "🥉", 4: "4️⃣"}.get(doc['priority'], "📄")
            st.markdown(f"{priority_color} **{doc['type'].upper()}** - {doc['reason']}")
        
        # Show unique characteristics
        if analysis.intent == Intent.QUARTERLY_EARNINGS:
            st.info("🎯 **Quarterly Focus**: Optimized for recent earnings data with emphasis on income statement metrics")
        elif analysis.intent == Intent.ANNUAL_REPORT:
            st.info("📊 **Comprehensive Analysis**: Deep dive into all financial statements with complete data extraction")
        elif analysis.intent == Intent.FINANCIAL_DATA:
            st.info("💰 **Balanced Approach**: General financial data extraction covering all major statements")
        
        # Show scenario completion
        st.success("🎉 Scenario analysis completed!")
        
        # Display scenario-specific insights
        with st.expander("📊 Scenario Insights", expanded=True):
            st.markdown("**This scenario demonstrates:**")
            st.markdown(f"• **Intent-driven strategy**: Optimized for {analysis.intent.replace('_', ' ').title()}")
            st.markdown(f"• **Company focus**: Tailored for {analysis.company} data extraction")
            st.markdown(f"• **Confidence level**: {analysis.confidence:.1%} accuracy in strategy selection")