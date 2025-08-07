#!/usr/bin/env python3
"""
Test script for AI configuration integration in Streamlit
"""

import asyncio
import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app.services.config_generation_service import ConfigGenerationService, ConfigGenerationRequest
from app.services.llm_config_generator import LLMConfigGenerator

async def test_ai_integration():
    """Test the AI configuration generation integration"""
    
    print("🤖 Testing AI Configuration Generation Integration")
    print("=" * 60)
    
    # Test 1: Basic configuration generation
    print("\n1. Testing basic configuration generation...")
    
    service = ConfigGenerationService()
    
    request = ConfigGenerationRequest(
        task_description="Extract financial reports from IBM's investor relations pages",
        user_feedback="Focus on quarterly earnings and annual reports",
        target_urls=["https://www.ibm.com/investor/"],
        max_urls=500
    )
    
    try:
        result = await service.generate_configuration(request)
        
        if result.success:
            print("✅ Configuration generated successfully!")
            print(f"   Processing time: {result.processing_time_seconds:.2f}s")
            
            config = result.configuration
            print(f"   Task type: {config.task_analysis.task_type}")
            print(f"   Confidence: {config.task_analysis.confidence_score:.1%}")
            print(f"   Quality score: {config.quality_assessment.quality_score}/10")
            print(f"   Fields in schema: {len(config.output_schema.fields)}")
        else:
            print(f"❌ Configuration generation failed: {result.error_message}")
    
    except Exception as e:
        print(f"❌ Error during generation: {str(e)}")
    
    # Test 2: Legacy format conversion
    print("\n2. Testing legacy format conversion...")
    
    try:
        generator = LLMConfigGenerator()
        
        legacy_config = await generator.generate_from_description(
            task_description="Extract executive contacts from Fortune 500 companies",
            user_feedback="Focus on CEO and CFO information",
            max_urls=200
        )
        
        print("✅ Legacy format conversion successful!")
        print(f"   Task type: {legacy_config.get('task_analysis', {}).get('task_type', 'Unknown')}")
        print(f"   Crawl config keys: {list(legacy_config.get('crawl_config', {}).keys())}")
        print(f"   Has config file content: {'config_file_content' in legacy_config}")
        
    except Exception as e:
        print(f"❌ Error in legacy conversion: {str(e)}")
    
    # Test 3: Task analysis only
    print("\n3. Testing task analysis only...")
    
    try:
        analysis = await service.analyze_task_only(
            "Extract product information from e-commerce websites",
            "Focus on pricing and specifications"
        )
        
        print("✅ Task analysis successful!")
        print(f"   Task type: {analysis.task_type}")
        print(f"   Confidence: {analysis.confidence_score:.1%}")
        print(f"   Keywords: {', '.join(analysis.keywords[:5])}")
        print(f"   Crawl depth: {analysis.crawl_depth}")
        
    except Exception as e:
        print(f"❌ Error in task analysis: {str(e)}")
    
    print("\n" + "=" * 60)
    print("🎉 AI Integration Test Complete!")

if __name__ == "__main__":
    # Run the test
    asyncio.run(test_ai_integration())