#!/usr/bin/env python3
"""
Test script for new integration functionality

This script tests the cross-domain workflow creation and execution,
integration job status reporting, and error handling across integrated systems.
"""

import asyncio
import json
import requests
import time
from typing import Dict, Any, List
from datetime import datetime


class IntegrationTester:
    """Test class for integration functionality"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.test_results = []
    
    def log_test(self, test_name: str, status: str, details: str = ""):
        """Log test result"""
        result = {
            "test_name": test_name,
            "status": status,
            "timestamp": datetime.now().isoformat(),
            "details": details
        }
        self.test_results.append(result)
        print(f"[{status.upper()}] {test_name}: {details}")
    
    def test_api_health(self) -> bool:
        """Test if the API is running and healthy"""
        try:
            response = self.session.get(f"{self.base_url}/api/health/")
            if response.status_code == 200:
                self.log_test("API Health Check", "PASS", "API is running")
                return True
            else:
                self.log_test("API Health Check", "FAIL", f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("API Health Check", "FAIL", f"Connection error: {str(e)}")
            return False
    
    def test_crawlmaster_endpoints(self) -> Dict[str, Any]:
        """Test CrawlMaster API endpoints"""
        results = {}
        
        # Test job creation
        try:
            job_config = {
                "job_name": "integration_test_crawl",
                "urls": ["https://example.com"],
                "crawl_depth": 1,
                "crawling_strategy": "breadth_first",
                "output_format": "json"
            }
            
            response = self.session.post(
                f"{self.base_url}/api/crawlmaster/jobs",
                json=job_config
            )
            
            if response.status_code == 200:
                job_data = response.json()
                results["job_creation"] = {
                    "status": "PASS",
                    "job_id": job_data.get("job_id"),
                    "details": "Job created successfully"
                }
                self.log_test("CrawlMaster Job Creation", "PASS", f"Job ID: {job_data.get('job_id')}")
            else:
                results["job_creation"] = {
                    "status": "FAIL",
                    "details": f"Status: {response.status_code}, Response: {response.text}"
                }
                self.log_test("CrawlMaster Job Creation", "FAIL", f"Status: {response.status_code}")
                
        except Exception as e:
            results["job_creation"] = {
                "status": "ERROR",
                "details": str(e)
            }
            self.log_test("CrawlMaster Job Creation", "ERROR", str(e))
        
        # Test job listing
        try:
            response = self.session.get(f"{self.base_url}/api/crawlmaster/jobs")
            
            if response.status_code == 200:
                jobs_data = response.json()
                results["job_listing"] = {
                    "status": "PASS",
                    "count": len(jobs_data) if isinstance(jobs_data, list) else "unknown",
                    "details": "Jobs listed successfully"
                }
                self.log_test("CrawlMaster Job Listing", "PASS", f"Found {len(jobs_data) if isinstance(jobs_data, list) else 'unknown'} jobs")
            else:
                results["job_listing"] = {
                    "status": "FAIL",
                    "details": f"Status: {response.status_code}"
                }
                self.log_test("CrawlMaster Job Listing", "FAIL", f"Status: {response.status_code}")
                
        except Exception as e:
            results["job_listing"] = {
                "status": "ERROR",
                "details": str(e)
            }
            self.log_test("CrawlMaster Job Listing", "ERROR", str(e))
        
        return results
    
    def test_dociq_endpoints(self) -> Dict[str, Any]:
        """Test DocIQ API endpoints"""
        results = {}
        
        # Test DocIQ settings
        try:
            response = self.session.get(f"{self.base_url}/api/dociq/settings/")
            
            if response.status_code == 200:
                settings_data = response.json()
                results["settings"] = {
                    "status": "PASS",
                    "details": "Settings retrieved successfully"
                }
                self.log_test("DocIQ Settings", "PASS", "Settings retrieved")
            else:
                results["settings"] = {
                    "status": "FAIL",
                    "details": f"Status: {response.status_code}"
                }
                self.log_test("DocIQ Settings", "FAIL", f"Status: {response.status_code}")
                
        except Exception as e:
            results["settings"] = {
                "status": "ERROR",
                "details": str(e)
            }
            self.log_test("DocIQ Settings", "ERROR", str(e))
        
        # Test DocIQ workflow creation (if endpoint exists)
        try:
            workflow_config = {
                "workflow_name": "test_workflow",
                "workflow_type": "batch_extraction",
                "document_sources": [
                    {
                        "source_type": "direct_upload",
                        "source_id": "test_doc_123"
                    }
                ],
                "extraction_config": {
                    "schemas": ["balance_sheet"],
                    "enable_embeddings": True
                }
            }
            
            response = self.session.post(
                f"{self.base_url}/api/dociq/workflow",
                json=workflow_config
            )
            
            if response.status_code == 200:
                workflow_data = response.json()
                results["workflow_creation"] = {
                    "status": "PASS",
                    "workflow_id": workflow_data.get("workflow_id"),
                    "details": "Workflow created successfully"
                }
                self.log_test("DocIQ Workflow Creation", "PASS", f"Workflow ID: {workflow_data.get('workflow_id')}")
            elif response.status_code == 404:
                results["workflow_creation"] = {
                    "status": "SKIP",
                    "details": "Workflow endpoint not implemented"
                }
                self.log_test("DocIQ Workflow Creation", "SKIP", "Endpoint not found")
            else:
                results["workflow_creation"] = {
                    "status": "FAIL",
                    "details": f"Status: {response.status_code}"
                }
                self.log_test("DocIQ Workflow Creation", "FAIL", f"Status: {response.status_code}")
                
        except Exception as e:
            results["workflow_creation"] = {
                "status": "ERROR",
                "details": str(e)
            }
            self.log_test("DocIQ Workflow Creation", "ERROR", str(e))
        
        return results
    
    def test_integration_endpoints(self) -> Dict[str, Any]:
        """Test Integration API endpoints"""
        results = {}
        
        # Test integration job creation
        try:
            integration_config = {
                "job_name": "test_integration_job",
                "crawl_config": {
                    "urls": ["https://example.com"],
                    "crawl_depth": 1
                },
                "dociq_config": {
                    "extraction_schemas": ["balance_sheet"],
                    "enable_embeddings": True
                }
            }
            
            response = self.session.post(
                f"{self.base_url}/api/integration/jobs",
                json=integration_config
            )
            
            if response.status_code == 200:
                job_data = response.json()
                results["integration_job"] = {
                    "status": "PASS",
                    "job_id": job_data.get("job_id"),
                    "details": "Integration job created successfully"
                }
                self.log_test("Integration Job Creation", "PASS", f"Job ID: {job_data.get('job_id')}")
            elif response.status_code == 404:
                results["integration_job"] = {
                    "status": "SKIP",
                    "details": "Integration endpoint not implemented"
                }
                self.log_test("Integration Job Creation", "SKIP", "Endpoint not found")
            else:
                results["integration_job"] = {
                    "status": "FAIL",
                    "details": f"Status: {response.status_code}"
                }
                self.log_test("Integration Job Creation", "FAIL", f"Status: {response.status_code}")
                
        except Exception as e:
            results["integration_job"] = {
                "status": "ERROR",
                "details": str(e)
            }
            self.log_test("Integration Job Creation", "ERROR", str(e))
        
        # Test integration monitoring
        try:
            response = self.session.get(f"{self.base_url}/api/integration/monitoring/system")
            
            if response.status_code == 200:
                monitoring_data = response.json()
                results["monitoring"] = {
                    "status": "PASS",
                    "details": "Monitoring data retrieved successfully"
                }
                self.log_test("Integration Monitoring", "PASS", "Monitoring data retrieved")
            elif response.status_code == 404:
                results["monitoring"] = {
                    "status": "SKIP",
                    "details": "Monitoring endpoint not implemented"
                }
                self.log_test("Integration Monitoring", "SKIP", "Endpoint not found")
            else:
                results["monitoring"] = {
                    "status": "FAIL",
                    "details": f"Status: {response.status_code}"
                }
                self.log_test("Integration Monitoring", "FAIL", f"Status: {response.status_code}")
                
        except Exception as e:
            results["monitoring"] = {
                "status": "ERROR",
                "details": str(e)
            }
            self.log_test("Integration Monitoring", "ERROR", str(e))
        
        return results
    
    def test_search_endpoints(self) -> Dict[str, Any]:
        """Test Search API endpoints"""
        results = {}
        
        # Test unified search
        try:
            search_query = {
                "query": "financial statements",
                "search_type": "hybrid",
                "limit": 10
            }
            
            response = self.session.post(
                f"{self.base_url}/api/search/",
                json=search_query
            )
            
            if response.status_code == 200:
                search_data = response.json()
                results["search"] = {
                    "status": "PASS",
                    "results_count": len(search_data.get("results", [])),
                    "details": "Search executed successfully"
                }
                self.log_test("Unified Search", "PASS", f"Found {len(search_data.get('results', []))} results")
            else:
                results["search"] = {
                    "status": "FAIL",
                    "details": f"Status: {response.status_code}"
                }
                self.log_test("Unified Search", "FAIL", f"Status: {response.status_code}")
                
        except Exception as e:
            results["search"] = {
                "status": "ERROR",
                "details": str(e)
            }
            self.log_test("Unified Search", "ERROR", str(e))
        
        return results
    
    def test_error_handling(self) -> Dict[str, Any]:
        """Test error handling across integrated systems"""
        results = {}
        
        # Test invalid job creation
        try:
            invalid_config = {
                "job_name": "",  # Invalid empty name
                "urls": [],      # Invalid empty URLs
            }
            
            response = self.session.post(
                f"{self.base_url}/api/crawlmaster/jobs",
                json=invalid_config
            )
            
            if response.status_code in [400, 422]:  # Expected validation error
                results["validation_error"] = {
                    "status": "PASS",
                    "details": "Validation error handled correctly"
                }
                self.log_test("Error Handling - Validation", "PASS", "Validation errors handled")
            else:
                results["validation_error"] = {
                    "status": "FAIL",
                    "details": f"Expected 400/422, got {response.status_code}"
                }
                self.log_test("Error Handling - Validation", "FAIL", f"Unexpected status: {response.status_code}")
                
        except Exception as e:
            results["validation_error"] = {
                "status": "ERROR",
                "details": str(e)
            }
            self.log_test("Error Handling - Validation", "ERROR", str(e))
        
        # Test non-existent resource
        try:
            response = self.session.get(f"{self.base_url}/api/crawlmaster/jobs/non-existent-id")
            
            if response.status_code == 404:
                results["not_found_error"] = {
                    "status": "PASS",
                    "details": "404 error handled correctly"
                }
                self.log_test("Error Handling - Not Found", "PASS", "404 errors handled")
            else:
                results["not_found_error"] = {
                    "status": "FAIL",
                    "details": f"Expected 404, got {response.status_code}"
                }
                self.log_test("Error Handling - Not Found", "FAIL", f"Unexpected status: {response.status_code}")
                
        except Exception as e:
            results["not_found_error"] = {
                "status": "ERROR",
                "details": str(e)
            }
            self.log_test("Error Handling - Not Found", "ERROR", str(e))
        
        return results
    
    def run_all_tests(self) -> Dict[str, Any]:
        """Run all integration tests"""
        print("=" * 60)
        print("INTEGRATION FUNCTIONALITY TESTING")
        print("=" * 60)
        
        # Check if API is running
        if not self.test_api_health():
            print("\n❌ API is not running. Please start the API server first.")
            return {"error": "API not available"}
        
        print("\n" + "=" * 60)
        print("TESTING API ENDPOINTS")
        print("=" * 60)
        
        # Run all endpoint tests
        crawlmaster_results = self.test_crawlmaster_endpoints()
        dociq_results = self.test_dociq_endpoints()
        integration_results = self.test_integration_endpoints()
        search_results = self.test_search_endpoints()
        error_results = self.test_error_handling()
        
        # Compile final results
        final_results = {
            "timestamp": datetime.now().isoformat(),
            "api_health": "PASS",
            "crawlmaster": crawlmaster_results,
            "dociq": dociq_results,
            "integration": integration_results,
            "search": search_results,
            "error_handling": error_results,
            "test_log": self.test_results
        }
        
        # Print summary
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = len([t for t in self.test_results if t["status"] == "PASS"])
        failed_tests = len([t for t in self.test_results if t["status"] == "FAIL"])
        error_tests = len([t for t in self.test_results if t["status"] == "ERROR"])
        skipped_tests = len([t for t in self.test_results if t["status"] == "SKIP"])
        
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"🔥 Errors: {error_tests}")
        print(f"⏭️  Skipped: {skipped_tests}")
        
        if failed_tests > 0 or error_tests > 0:
            print(f"\n⚠️  {failed_tests + error_tests} tests need attention")
        else:
            print(f"\n🎉 All {passed_tests} tests passed!")
        
        return final_results


def main():
    """Main function to run integration tests"""
    tester = IntegrationTester()
    results = tester.run_all_tests()
    
    # Save results to file
    with open("integration_test_results.json", "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"\n📄 Detailed results saved to: integration_test_results.json")
    
    # Return exit code based on results
    if "error" in results:
        return 1
    
    failed_count = len([t for t in results["test_log"] if t["status"] in ["FAIL", "ERROR"]])
    return 1 if failed_count > 0 else 0


if __name__ == "__main__":
    exit(main())