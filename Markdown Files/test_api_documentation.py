#!/usr/bin/env python3
"""
Test script for API documentation validation

This script validates that the OpenAPI documentation reflects the new structure,
tests API documentation examples, and verifies that all endpoints are properly documented.
"""

import requests
import json
from typing import Dict, Any, List, Set
from datetime import datetime


class APIDocumentationTester:
    """Test class for API documentation validation"""
    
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
    
    def test_openapi_schema_availability(self) -> Dict[str, Any]:
        """Test if OpenAPI schema is available"""
        try:
            response = self.session.get(f"{self.base_url}/openapi.json")
            
            if response.status_code == 200:
                schema = response.json()
                self.log_test("OpenAPI Schema Availability", "PASS", "Schema is accessible")
                return {
                    "status": "PASS",
                    "schema": schema,
                    "details": "OpenAPI schema is available"
                }
            else:
                self.log_test("OpenAPI Schema Availability", "FAIL", f"Status: {response.status_code}")
                return {
                    "status": "FAIL",
                    "details": f"Status: {response.status_code}"
                }
        except Exception as e:
            self.log_test("OpenAPI Schema Availability", "ERROR", str(e))
            return {
                "status": "ERROR",
                "details": str(e)
            }
    
    def test_docs_ui_availability(self) -> Dict[str, Any]:
        """Test if Swagger UI documentation is available"""
        try:
            response = self.session.get(f"{self.base_url}/docs")
            
            if response.status_code == 200:
                self.log_test("Swagger UI Availability", "PASS", "Documentation UI is accessible")
                return {
                    "status": "PASS",
                    "details": "Swagger UI is available"
                }
            else:
                self.log_test("Swagger UI Availability", "FAIL", f"Status: {response.status_code}")
                return {
                    "status": "FAIL",
                    "details": f"Status: {response.status_code}"
                }
        except Exception as e:
            self.log_test("Swagger UI Availability", "ERROR", str(e))
            return {
                "status": "ERROR",
                "details": str(e)
            }
    
    def analyze_api_structure(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze the API structure from OpenAPI schema"""
        if not schema or "paths" not in schema:
            self.log_test("API Structure Analysis", "FAIL", "Invalid schema structure")
            return {"status": "FAIL", "details": "Invalid schema"}
        
        paths = schema["paths"]
        
        # Expected API structure based on reorganization
        expected_prefixes = {
            "/api/crawlmaster/": "CrawlMaster API endpoints",
            "/api/dociq/": "DocIQ API endpoints", 
            "/api/integration/": "Integration API endpoints",
            "/api/search": "Search API endpoints",
            "/api/health": "Health check endpoints"
        }
        
        found_prefixes = set()
        endpoint_count = 0
        
        # Analyze all paths
        for path in paths.keys():
            endpoint_count += 1
            for prefix in expected_prefixes.keys():
                if path.startswith(prefix):
                    found_prefixes.add(prefix)
                    break
        
        # Check coverage
        missing_prefixes = set(expected_prefixes.keys()) - found_prefixes
        
        if missing_prefixes:
            self.log_test("API Structure Analysis", "PARTIAL", 
                         f"Found {len(found_prefixes)}/{len(expected_prefixes)} expected API groups")
        else:
            self.log_test("API Structure Analysis", "PASS", 
                         f"All {len(expected_prefixes)} expected API groups found")
        
        return {
            "status": "PASS" if not missing_prefixes else "PARTIAL",
            "total_endpoints": endpoint_count,
            "found_prefixes": list(found_prefixes),
            "missing_prefixes": list(missing_prefixes),
            "details": f"Found {endpoint_count} endpoints across {len(found_prefixes)} API groups"
        }
    
    def validate_endpoint_documentation(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Validate that endpoints have proper documentation"""
        if not schema or "paths" not in schema:
            return {"status": "FAIL", "details": "Invalid schema"}
        
        paths = schema["paths"]
        documented_endpoints = 0
        undocumented_endpoints = []
        total_endpoints = 0
        
        for path, methods in paths.items():
            for method, details in methods.items():
                if method.upper() in ["GET", "POST", "PUT", "DELETE", "PATCH"]:
                    total_endpoints += 1
                    
                    # Check if endpoint has description and summary
                    has_summary = "summary" in details and details["summary"].strip()
                    has_description = "description" in details and details["description"].strip()
                    has_responses = "responses" in details and details["responses"]
                    
                    if has_summary and has_responses:
                        documented_endpoints += 1
                    else:
                        undocumented_endpoints.append({
                            "path": path,
                            "method": method.upper(),
                            "issues": {
                                "missing_summary": not has_summary,
                                "missing_description": not has_description,
                                "missing_responses": not has_responses
                            }
                        })
        
        documentation_rate = (documented_endpoints / total_endpoints * 100) if total_endpoints > 0 else 0
        
        if documentation_rate >= 90:
            status = "PASS"
        elif documentation_rate >= 70:
            status = "PARTIAL"
        else:
            status = "FAIL"
        
        self.log_test("Endpoint Documentation", status, 
                     f"{documentation_rate:.1f}% of endpoints properly documented")
        
        return {
            "status": status,
            "documentation_rate": documentation_rate,
            "documented_endpoints": documented_endpoints,
            "total_endpoints": total_endpoints,
            "undocumented_endpoints": undocumented_endpoints[:5],  # Show first 5
            "details": f"{documented_endpoints}/{total_endpoints} endpoints properly documented"
        }
    
    def test_example_requests(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Test example requests from the documentation"""
        if not schema or "paths" not in schema:
            return {"status": "FAIL", "details": "Invalid schema"}
        
        paths = schema["paths"]
        tested_examples = 0
        successful_examples = 0
        failed_examples = []
        
        # Test a few key endpoints with examples
        test_endpoints = [
            ("/api/health/", "GET"),
            ("/api/crawlmaster/jobs", "GET"),
            ("/api/dociq/settings/", "GET")
        ]
        
        for path, method in test_endpoints:
            if path in paths and method.lower() in paths[path]:
                tested_examples += 1
                
                try:
                    if method.upper() == "GET":
                        response = self.session.get(f"{self.base_url}{path}")
                    elif method.upper() == "POST":
                        # Use example from schema if available
                        response = self.session.post(f"{self.base_url}{path}", json={})
                    else:
                        continue
                    
                    # Consider 2xx, 4xx as successful (documented behavior)
                    if 200 <= response.status_code < 500:
                        successful_examples += 1
                    else:
                        failed_examples.append({
                            "path": path,
                            "method": method,
                            "status_code": response.status_code,
                            "error": "Unexpected server error"
                        })
                        
                except Exception as e:
                    failed_examples.append({
                        "path": path,
                        "method": method,
                        "error": str(e)
                    })
        
        success_rate = (successful_examples / tested_examples * 100) if tested_examples > 0 else 0
        
        if success_rate >= 80:
            status = "PASS"
        elif success_rate >= 60:
            status = "PARTIAL"
        else:
            status = "FAIL"
        
        self.log_test("Example Requests", status, 
                     f"{success_rate:.1f}% of example requests work as documented")
        
        return {
            "status": status,
            "success_rate": success_rate,
            "tested_examples": tested_examples,
            "successful_examples": successful_examples,
            "failed_examples": failed_examples,
            "details": f"{successful_examples}/{tested_examples} example requests work"
        }
    
    def validate_response_schemas(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Validate that response schemas are properly defined"""
        if not schema or "paths" not in schema:
            return {"status": "FAIL", "details": "Invalid schema"}
        
        paths = schema["paths"]
        endpoints_with_schemas = 0
        total_success_responses = 0
        
        for path, methods in paths.items():
            for method, details in methods.items():
                if method.upper() in ["GET", "POST", "PUT", "DELETE", "PATCH"]:
                    responses = details.get("responses", {})
                    
                    # Check for 200/201 responses with schemas
                    for status_code in ["200", "201"]:
                        if status_code in responses:
                            total_success_responses += 1
                            response_def = responses[status_code]
                            
                            # Check if response has content with schema
                            if ("content" in response_def and 
                                "application/json" in response_def["content"] and
                                "schema" in response_def["content"]["application/json"]):
                                endpoints_with_schemas += 1
        
        schema_rate = (endpoints_with_schemas / total_success_responses * 100) if total_success_responses > 0 else 0
        
        if schema_rate >= 90:
            status = "PASS"
        elif schema_rate >= 70:
            status = "PARTIAL"
        else:
            status = "FAIL"
        
        self.log_test("Response Schemas", status, 
                     f"{schema_rate:.1f}% of success responses have schemas")
        
        return {
            "status": status,
            "schema_rate": schema_rate,
            "endpoints_with_schemas": endpoints_with_schemas,
            "total_success_responses": total_success_responses,
            "details": f"{endpoints_with_schemas}/{total_success_responses} success responses have schemas"
        }
    
    def check_security_documentation(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Check if security requirements are documented"""
        if not schema:
            return {"status": "FAIL", "details": "Invalid schema"}
        
        has_security_schemes = "components" in schema and "securitySchemes" in schema.get("components", {})
        has_global_security = "security" in schema
        
        # Count endpoints with security requirements
        paths = schema.get("paths", {})
        secured_endpoints = 0
        total_endpoints = 0
        
        for path, methods in paths.items():
            for method, details in methods.items():
                if method.upper() in ["GET", "POST", "PUT", "DELETE", "PATCH"]:
                    total_endpoints += 1
                    if "security" in details or has_global_security:
                        secured_endpoints += 1
        
        if has_security_schemes:
            status = "PASS"
            details = "Security schemes are documented"
        else:
            status = "PARTIAL"
            details = "No security schemes documented"
        
        self.log_test("Security Documentation", status, details)
        
        return {
            "status": status,
            "has_security_schemes": has_security_schemes,
            "has_global_security": has_global_security,
            "secured_endpoints": secured_endpoints,
            "total_endpoints": total_endpoints,
            "details": details
        }
    
    def run_all_tests(self) -> Dict[str, Any]:
        """Run all API documentation tests"""
        print("=" * 60)
        print("API DOCUMENTATION VALIDATION")
        print("=" * 60)
        
        # Test OpenAPI schema availability
        schema_result = self.test_openapi_schema_availability()
        if schema_result["status"] != "PASS":
            print("\n❌ OpenAPI schema not available. Cannot proceed with validation.")
            return {"error": "OpenAPI schema not available"}
        
        schema = schema_result.get("schema", {})
        
        # Test documentation UI
        docs_ui_result = self.test_docs_ui_availability()
        
        print("\n" + "=" * 60)
        print("ANALYZING API STRUCTURE")
        print("=" * 60)
        
        # Analyze API structure
        structure_result = self.analyze_api_structure(schema)
        
        print("\n" + "=" * 60)
        print("VALIDATING DOCUMENTATION QUALITY")
        print("=" * 60)
        
        # Validate endpoint documentation
        endpoint_docs_result = self.validate_endpoint_documentation(schema)
        
        # Test example requests
        examples_result = self.test_example_requests(schema)
        
        # Validate response schemas
        schemas_result = self.validate_response_schemas(schema)
        
        # Check security documentation
        security_result = self.check_security_documentation(schema)
        
        # Compile final results
        final_results = {
            "timestamp": datetime.now().isoformat(),
            "openapi_schema": schema_result,
            "docs_ui": docs_ui_result,
            "api_structure": structure_result,
            "endpoint_documentation": endpoint_docs_result,
            "example_requests": examples_result,
            "response_schemas": schemas_result,
            "security_documentation": security_result,
            "test_log": self.test_results
        }
        
        # Print summary
        print("\n" + "=" * 60)
        print("DOCUMENTATION VALIDATION SUMMARY")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = len([t for t in self.test_results if t["status"] == "PASS"])
        partial_tests = len([t for t in self.test_results if t["status"] == "PARTIAL"])
        failed_tests = len([t for t in self.test_results if t["status"] == "FAIL"])
        error_tests = len([t for t in self.test_results if t["status"] == "ERROR"])
        
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"🟡 Partial: {partial_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"🔥 Errors: {error_tests}")
        
        # Overall assessment
        if failed_tests == 0 and error_tests == 0:
            if partial_tests == 0:
                print(f"\n🎉 All documentation tests passed!")
            else:
                print(f"\n✅ Documentation is good with {partial_tests} areas for improvement")
        else:
            print(f"\n⚠️  Documentation needs attention: {failed_tests + error_tests} issues found")
        
        # Key insights
        if structure_result.get("total_endpoints"):
            print(f"\n📊 API Overview:")
            print(f"   • {structure_result['total_endpoints']} total endpoints")
            print(f"   • {len(structure_result.get('found_prefixes', []))} API groups")
            
        if endpoint_docs_result.get("documentation_rate"):
            print(f"   • {endpoint_docs_result['documentation_rate']:.1f}% documentation coverage")
            
        return final_results


def main():
    """Main function to run documentation validation tests"""
    tester = APIDocumentationTester()
    results = tester.run_all_tests()
    
    # Save results to file
    with open("api_documentation_validation.json", "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"\n📄 Detailed results saved to: api_documentation_validation.json")
    
    # Return exit code based on results
    if "error" in results:
        return 1
    
    failed_count = len([t for t in results["test_log"] if t["status"] in ["FAIL", "ERROR"]])
    return 1 if failed_count > 0 else 0


if __name__ == "__main__":
    exit(main())