# CrawlMaster Demo Showcase

A standalone Streamlit application that demonstrates CrawlMaster's intelligent contextual crawling and financial data extraction capabilities.

## Overview

This demo showcases the complete workflow from contextual input through intelligent crawling to structured financial data extraction. It's designed for client presentations and sales demonstrations.

## Features

- **Contextual Intelligence**: Analyzes user context to determine optimal crawling strategy
- **Smart Document Discovery**: Identifies relevant financial documents based on context
- **Financial Data Extraction**: Extracts structured financial data with validation
- **Professional Presentation**: Clean, professional interface suitable for client demos
- **Realistic Simulation**: Demonstrates actual capabilities with realistic timing and progress

## Quick Start

### Installation

1. Navigate to the demo directory:
```bash
cd demo/
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the demo:
```bash
streamlit run main.py
```

The demo will open in your browser at `http://localhost:8501`

### Usage

1. **Interactive Demo**: Enter custom context and base URL
2. **Preset Scenarios**: Choose from predefined IBM or Apple scenarios
3. **Watch the Demo**: See contextual crawling and extraction in action
4. **Review Results**: Examine extracted financial data and metrics

## Demo Scenarios

### IBM Financial Data
- **Context**: "Get me the latest financial data for IBM"
- **Base URL**: ibm.com
- **Demonstrates**: Annual report processing and comprehensive financial extraction

### Apple Quarterly Earnings
- **Context**: "Get me Apple's quarterly earnings"  
- **Base URL**: apple.com
- **Demonstrates**: Context-aware quarterly report discovery and earnings extraction

## Architecture

The demo is built with a modular architecture:

```
demo/
├── main.py                    # Streamlit entry point
├── components/                # Core demo components
│   ├── demo_interface.py      # Main UI interface
│   ├── context_processor.py   # Context analysis engine
│   ├── crawling_simulator.py  # Crawling simulation
│   ├── financial_extractor.py # Data extraction engine
│   └── results_presenter.py   # Results formatting
├── models/                    # Financial data models
│   └── financial_models.py    # Pydantic schemas
├── data/                      # Company data profiles
│   └── company_profiles.py    # Company-specific data
└── requirements.txt           # Dependencies
```

## Key Components

### Context Processor
Analyzes user input to extract:
- Intent (financial data, quarterly earnings, etc.)
- Company identification
- Data type requirements
- Time period specifications

### Crawling Simulator
Simulates intelligent crawling with:
- Realistic progress indicators
- Context-aware URL prioritization
- Document discovery and relevance scoring
- Duplicate detection

### Financial Extractor
Extracts structured financial data:
- Balance sheet information
- Income statement data
- Cash flow statements
- Validation and confidence scoring

### Results Presenter
Professional presentation of results:
- Interactive charts and visualizations
- Formatted financial tables
- Executive summaries
- Confidence metrics

## Customization

### Adding New Companies
1. Add company profile to `data/company_profiles.py`
2. Include financial data and crawling parameters
3. Update context processor with company keywords

### Modifying Demo Flow
1. Edit `components/demo_interface.py` for UI changes
2. Adjust `components/crawling_simulator.py` for simulation behavior
3. Update `components/results_presenter.py` for presentation changes

## Technical Requirements

- Python 3.8+
- Streamlit 1.28+
- Pandas, Plotly for data visualization
- Pydantic for data validation

## Deployment

### Local Deployment
```bash
streamlit run main.py
```

### Production Deployment
The demo can be deployed to Streamlit Cloud, Heroku, or any Python hosting platform.

## Troubleshooting

### Common Issues

**Demo won't start**
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check Python version compatibility (3.8+)

**Charts not displaying**
- Verify Plotly installation: `pip install plotly`
- Check browser JavaScript is enabled

**Slow performance**
- Reduce simulation delays in `crawling_simulator.py`
- Optimize chart rendering in `results_presenter.py`

## Support

For technical support or questions about the demo:
1. Check this README for common solutions
2. Review component documentation in source files
3. Contact the development team

## Removal

To remove the demo completely:
```bash
rm -rf demo/
```

The demo is completely self-contained and won't affect the main application.

---

**Version**: 1.0.0  
**Last Updated**: 2025-01-29  
**Compatibility**: CrawlMaster v2.0+