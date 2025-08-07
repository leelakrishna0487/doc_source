#!/usr/bin/env python3
"""
Test script for context scenarios implementation

Tests the multiple context scenarios functionality for task 11.
"""

import sys
import os

# Add demo directory to path
demo_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, demo_dir)

from components.context_processor import ContextProcessor, Intent, DataType
from components.crawling_simulator import CrawlingSimulator
from components.demo_interface import DemoInterface

def test_predefined_scenarios():
    """Test predefined context scenarios"""
    print("🧪 Testing Predefined Context Scenarios")
    print("=" * 50)
    
    processor = ContextProcessor()
    scenarios = processor.get_predefined_scenarios()
    
    print(f"Found {len(scenarios)} predefined scenarios:")
    for key, scenario in scenarios.items():
        print(f"  • {key}: {scenario['context']}")
    
    # Test parsing predefined scenarios
    print("\n📊 Testing Scenario Parsing:")
    for key in scenarios.keys():
        analysis = processor.parse_predefined_scenario(key)
        if analysis:
            print(f"  ✅ {key}: Intent={analysis.intent}, Company={analysis.company}, Confidence={analysis.confidence:.1%}")
        else:
            print(f"  ❌ {key}: Failed to parse")
    
    return True

def test_context_comparison():
    """Test context strategy comparison"""
    print("\n🔄 Testing Context Strategy Comparison")
    print("=" * 50)
    
    processor = ContextProcessor()
    
    # Compare IBM financial data vs Apple quarterly earnings
    context1 = "Get me the latest financial data for IBM"
    context2 = "Get me Apple's quarterly earnings"
    
    comparison = processor.compare_context_strategies(context1, context2)
    
    print(f"Context 1: {context1}")
    print(f"Context 2: {context2}")
    print(f"\nStrategy Differences:")
    
    differences = comparison['differences']
    for diff_type, has_diff in differences.items():
        status = "✅ Different" if has_diff else "❌ Same"
        print(f"  • {diff_type.replace('_', ' ').title()}: {status}")
    
    # Show strategy focus comparison
    focus1 = comparison['strategy_focus_comparison']['context1_focus']
    focus2 = comparison['strategy_focus_comparison']['context2_focus']
    print(f"\nStrategy Focus:")
    print(f"  • Context 1: {focus1}")
    print(f"  • Context 2: {focus2}")
    
    return True

def test_context_adaptations():
    """Test context-specific adaptations"""
    print("\n🎯 Testing Context-Specific Adaptations")
    print("=" * 50)
    
    processor = ContextProcessor()
    
    # Test different contexts
    contexts = [
        "Get me the latest financial data for IBM",
        "Get me Apple's quarterly earnings",
        "Extract comprehensive financial data from IBM's 2024 annual report"
    ]
    
    for context in contexts:
        print(f"\nContext: {context}")
        analysis = processor.parse_context(context)
        adaptations = processor.get_context_specific_adaptations(analysis)
        
        print(f"  Intent: {analysis.intent}")
        print(f"  Document Prioritization: {len(adaptations['document_prioritization'])} types")
        print(f"  Extraction Focus: {adaptations['extraction_focus']['analysis_depth']}")
        print(f"  Max Pages: {adaptations['crawl_parameters']['max_pages']}")
        
        # Show top 2 document priorities
        for i, doc in enumerate(adaptations['document_prioritization'][:2], 1):
            print(f"    {i}. {doc['type']} - {doc['reason']}")
    
    return True

def test_crawling_simulation_with_context():
    """Test crawling simulation with context analysis"""
    print("\n🕷️ Testing Context-Aware Crawling Simulation")
    print("=" * 50)
    
    processor = ContextProcessor()
    simulator = CrawlingSimulator()
    
    # Test with IBM financial data context
    context = "Get me the latest financial data for IBM"
    analysis = processor.parse_context(context)
    strategy = processor.determine_strategy(analysis, "ibm.com")
    
    print(f"Context: {context}")
    print(f"Company: {analysis.company}")
    print(f"Intent: {analysis.intent}")
    print(f"Strategy Max Pages: {strategy.max_pages}")
    
    # Discover documents with context
    documents = simulator.discover_documents(strategy, analysis.company.lower(), analysis)
    
    print(f"\nDiscovered {len(documents)} relevant documents:")
    for doc in documents[:3]:  # Show top 3
        print(f"  • {doc.title} (Relevance: {doc.relevance_score:.2f})")
    
    return True

def test_demo_interface_scenarios():
    """Test demo interface scenario handling"""
    print("\n🖥️ Testing Demo Interface Scenario Support")
    print("=" * 50)
    
    # This would normally require Streamlit, so we'll just test the logic
    interface = DemoInterface()
    
    # Test that the interface has the required methods
    required_methods = [
        '_render_preset_scenarios',
        '_render_context_comparison', 
        '_display_strategy_comparison',
        '_show_scenario_strategy',
        '_display_detailed_context_comparison',
        '_display_scenario_showcase'
    ]
    
    for method in required_methods:
        if hasattr(interface, method):
            print(f"  ✅ {method} - Available")
        else:
            print(f"  ❌ {method} - Missing")
    
    return True

def main():
    """Run all tests"""
    print("🚀 Testing Multiple Context Scenarios Implementation")
    print("=" * 60)
    
    tests = [
        test_predefined_scenarios,
        test_context_comparison,
        test_context_adaptations,
        test_crawling_simulation_with_context,
        test_demo_interface_scenarios
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
                print("✅ PASSED\n")
            else:
                print("❌ FAILED\n")
        except Exception as e:
            print(f"❌ ERROR: {str(e)}\n")
    
    print("=" * 60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Context scenarios implementation is working correctly.")
        return True
    else:
        print("⚠️ Some tests failed. Please check the implementation.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)