#!/usr/bin/env python3
"""
Monitoring and health check validation script for the reorganized API structure.

This script tests:
1. Health check endpoints for all modules
2. Cross-system monitoring functionality
3. Metrics collection and reporting
4. Service availability and status
"""

import asyncio
import aiohttp
import json
import time
import os
import sys
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import logging

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app.config.settings import settings

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class HealthCheckResult:
    """Result of a health check"""
    endpoint: str
    status: str
    response_time: float
    success: bool
    details: Dict[str, Any]
    error_message: Optional[str] = None

@dataclass
class MonitoringMetrics:
    """Monitoring metrics for a service"""
    service_name: str
    status: str
    uptime: Optional[float]
    response_time: float
    memory_usage: Optional[Dict[str, Any]]
    cpu_usage: Optional[float]
    active_connections: Optional[int]
    error_rate: Optional[float]
    throughput: Optional[float]

class MonitoringHealthTester:
    """Comprehensive monitoring and health check tester"""
    
    def __init__(self, base_url: str = None):
        self.base_url = base_url or f"http://{settings.api_host}:{settings.api_port}"
        self.session = None
        
        # Define health check endpoints
        self.health_endpoints = {
            # Core system health
            "system_health": {
                "url": "/api/health",
                "expected_keys": ["status", "timestamp", "services", "system_info"]
            },
            "system_info": {
                "url": "/api/info",
                "expected_keys": ["system", "api", "databases", "features"]
            },
            
            # Crawlmaster health checks
            "crawlmaster_health": {
                "url": "/api/crawlmaster/health",
                "expected_keys": ["status", "service", "timestamp"]
            },
            
            # DocIQ health checks
            "dociq_chromadb": {
                "url": "/api/dociq/chromadb/status",
                "expected_keys": ["status", "collections"]
            },
            
            # Integration monitoring
            "integration_monitoring": {
                "url": "/api/integration/monitoring/health",
                "expected_keys": ["status", "services", "timestamp"]
            },
        }
        
        # Define monitoring endpoints
        self.monitoring_endpoints = {
            "integration_metrics": {
                "url": "/api/integration/monitoring/metrics",
                "expected_keys": ["system_metrics", "service_metrics"]
            },
            "active_jobs": {
                "url": "/api/integration/monitoring/jobs/active",
                "expected_keys": ["active_jobs", "total_count"]
            },
        }
    
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=30)
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def check_health_endpoint(self, name: str, config: Dict[str, Any]) -> HealthCheckResult:
        """Check a single health endpoint"""
        url = f"{self.base_url}{config['url']}"
        start_time = time.time()
        
        try:
            async with self.session.get(url) as response:
                response_time = time.time() - start_time
                response_data = await response.json()
                
                success = 200 <= response.status < 400
                
                # Validate expected keys
                expected_keys = config.get('expected_keys', [])
                missing_keys = [key for key in expected_keys if key not in response_data]
                
                if missing_keys:
                    logger.warning(f"{name}: Missing expected keys: {missing_keys}")
                
                return HealthCheckResult(
                    endpoint=config['url'],
                    status=response_data.get('status', 'unknown'),
                    response_time=response_time,
                    success=success and not missing_keys,
                    details=response_data,
                    error_message=None if success and not missing_keys else f"Missing keys: {missing_keys}"
                )
                
        except Exception as e:
            response_time = time.time() - start_time
            logger.error(f"Error checking {name}: {e}")
            return HealthCheckResult(
                endpoint=config['url'],
                status="error",
                response_time=response_time,
                success=False,
                details={},
                error_message=str(e)
            )
    
    async def check_monitoring_endpoint(self, name: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Check a monitoring endpoint and return metrics"""
        url = f"{self.base_url}{config['url']}"
        start_time = time.time()
        
        try:
            async with self.session.get(url) as response:
                response_time = time.time() - start_time
                
                if 200 <= response.status < 400:
                    response_data = await response.json()
                    
                    # Validate expected keys
                    expected_keys = config.get('expected_keys', [])
                    missing_keys = [key for key in expected_keys if key not in response_data]
                    
                    return {
                        "success": True,
                        "response_time": response_time,
                        "data": response_data,
                        "missing_keys": missing_keys,
                        "status_code": response.status
                    }
                else:
                    return {
                        "success": False,
                        "response_time": response_time,
                        "error": f"HTTP {response.status}",
                        "status_code": response.status
                    }
                    
        except Exception as e:
            response_time = time.time() - start_time
            logger.error(f"Error checking monitoring endpoint {name}: {e}")
            return {
                "success": False,
                "response_time": response_time,
                "error": str(e)
            }
    
    async def test_service_dependencies(self) -> Dict[str, Any]:
        """Test dependencies and external services"""
        dependencies = {
            "mongodb": await self._test_mongodb_connection(),
            "chromadb": await self._test_chromadb_connection(),
        }
        
        return dependencies
    
    async def _test_mongodb_connection(self) -> Dict[str, Any]:
        """Test MongoDB connection through API"""
        try:
            # Test through system info endpoint
            url = f"{self.base_url}/api/info"
            async with self.session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    mongodb_info = data.get("databases", {}).get("mongodb", {})
                    return {
                        "status": "available" if mongodb_info else "unknown",
                        "details": mongodb_info
                    }
                else:
                    return {
                        "status": "error",
                        "details": {"error": f"HTTP {response.status}"}
                    }
        except Exception as e:
            return {
                "status": "error",
                "details": {"error": str(e)}
            }
    
    async def _test_chromadb_connection(self) -> Dict[str, Any]:
        """Test ChromaDB connection through API"""
        try:
            url = f"{self.base_url}/api/dociq/chromadb/status"
            async with self.session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    return {
                        "status": data.get("status", "unknown"),
                        "details": data
                    }
                else:
                    return {
                        "status": "error",
                        "details": {"error": f"HTTP {response.status}"}
                    }
        except Exception as e:
            return {
                "status": "error",
                "details": {"error": str(e)}
            }
    
    async def test_cross_system_monitoring(self) -> Dict[str, Any]:
        """Test cross-system monitoring functionality"""
        results = {}
        
        # Test integration monitoring health
        try:
            url = f"{self.base_url}/api/integration/monitoring/health"
            async with self.session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    results["integration_health"] = {
                        "success": True,
                        "status": data.get("status"),
                        "services": data.get("services", {}),
                        "details": data
                    }
                else:
                    results["integration_health"] = {
                        "success": False,
                        "error": f"HTTP {response.status}"
                    }
        except Exception as e:
            results["integration_health"] = {
                "success": False,
                "error": str(e)
            }
        
        # Test metrics collection
        try:
            url = f"{self.base_url}/api/integration/monitoring/metrics"
            async with self.session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    results["metrics_collection"] = {
                        "success": True,
                        "metrics_available": list(data.keys()),
                        "details": data
                    }
                else:
                    results["metrics_collection"] = {
                        "success": False,
                        "error": f"HTTP {response.status}"
                    }
        except Exception as e:
            results["metrics_collection"] = {
                "success": False,
                "error": str(e)
            }
        
        # Test active jobs monitoring
        try:
            url = f"{self.base_url}/api/integration/monitoring/jobs/active"
            async with self.session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    results["active_jobs_monitoring"] = {
                        "success": True,
                        "active_jobs_count": data.get("total_count", 0),
                        "details": data
                    }
                else:
                    results["active_jobs_monitoring"] = {
                        "success": False,
                        "error": f"HTTP {response.status}"
                    }
        except Exception as e:
            results["active_jobs_monitoring"] = {
                "success": False,
                "error": str(e)
            }
        
        return results
    
    async def run_comprehensive_monitoring_tests(self) -> Dict[str, Any]:
        """Run comprehensive monitoring and health check tests"""
        logger.info("Starting comprehensive monitoring and health check tests")
        
        test_results = {
            "test_start_time": time.time(),
            "health_checks": {},
            "monitoring_endpoints": {},
            "service_dependencies": {},
            "cross_system_monitoring": {},
            "summary": {}
        }
        
        # Test health check endpoints
        logger.info("Testing health check endpoints")
        for name, config in self.health_endpoints.items():
            try:
                result = await self.check_health_endpoint(name, config)
                test_results["health_checks"][name] = {
                    "endpoint": result.endpoint,
                    "status": result.status,
                    "response_time": result.response_time,
                    "success": result.success,
                    "error_message": result.error_message,
                    "details": result.details
                }
                
                status_icon = "✓" if result.success else "✗"
                logger.info(f"{name}: {result.status} ({result.response_time:.3f}s) {status_icon}")
                
            except Exception as e:
                logger.error(f"Error testing {name}: {e}")
                test_results["health_checks"][name] = {
                    "success": False,
                    "error": str(e)
                }
        
        # Test monitoring endpoints
        logger.info("Testing monitoring endpoints")
        for name, config in self.monitoring_endpoints.items():
            try:
                result = await self.check_monitoring_endpoint(name, config)
                test_results["monitoring_endpoints"][name] = result
                
                status_icon = "✓" if result["success"] else "✗"
                logger.info(f"{name}: {result.get('response_time', 0):.3f}s {status_icon}")
                
            except Exception as e:
                logger.error(f"Error testing monitoring endpoint {name}: {e}")
                test_results["monitoring_endpoints"][name] = {
                    "success": False,
                    "error": str(e)
                }
        
        # Test service dependencies
        logger.info("Testing service dependencies")
        test_results["service_dependencies"] = await self.test_service_dependencies()
        
        # Test cross-system monitoring
        logger.info("Testing cross-system monitoring")
        test_results["cross_system_monitoring"] = await self.test_cross_system_monitoring()
        
        # Generate summary
        test_results["test_end_time"] = time.time()
        test_results["total_test_duration"] = test_results["test_end_time"] - test_results["test_start_time"]
        
        # Calculate summary statistics
        health_checks = test_results["health_checks"]
        successful_health_checks = sum(1 for result in health_checks.values() if result.get("success", False))
        total_health_checks = len(health_checks)
        
        monitoring_endpoints = test_results["monitoring_endpoints"]
        successful_monitoring = sum(1 for result in monitoring_endpoints.values() if result.get("success", False))
        total_monitoring = len(monitoring_endpoints)
        
        dependencies = test_results["service_dependencies"]
        healthy_dependencies = sum(1 for dep in dependencies.values() if dep.get("status") == "available")
        total_dependencies = len(dependencies)
        
        cross_system = test_results["cross_system_monitoring"]
        successful_cross_system = sum(1 for result in cross_system.values() if result.get("success", False))
        total_cross_system = len(cross_system)
        
        test_results["summary"] = {
            "health_checks": {
                "successful": successful_health_checks,
                "total": total_health_checks,
                "success_rate": (successful_health_checks / total_health_checks * 100) if total_health_checks > 0 else 0
            },
            "monitoring_endpoints": {
                "successful": successful_monitoring,
                "total": total_monitoring,
                "success_rate": (successful_monitoring / total_monitoring * 100) if total_monitoring > 0 else 0
            },
            "service_dependencies": {
                "healthy": healthy_dependencies,
                "total": total_dependencies,
                "health_rate": (healthy_dependencies / total_dependencies * 100) if total_dependencies > 0 else 0
            },
            "cross_system_monitoring": {
                "successful": successful_cross_system,
                "total": total_cross_system,
                "success_rate": (successful_cross_system / total_cross_system * 100) if total_cross_system > 0 else 0
            },
            "overall_health": all([
                successful_health_checks / total_health_checks >= 0.8 if total_health_checks > 0 else False,
                successful_monitoring / total_monitoring >= 0.8 if total_monitoring > 0 else False,
                healthy_dependencies / total_dependencies >= 0.8 if total_dependencies > 0 else False
            ])
        }
        
        return test_results

def print_monitoring_report(results: Dict[str, Any]):
    """Print a formatted monitoring and health check report"""
    print("\n" + "="*80)
    print("MONITORING & HEALTH CHECK TEST REPORT")
    print("="*80)
    
    print(f"\nTest Duration: {results['total_test_duration']:.2f} seconds")
    print(f"Test Start: {time.ctime(results['test_start_time'])}")
    
    # Health checks
    print("\n🏥 HEALTH CHECK RESULTS")
    print("-" * 60)
    for name, result in results["health_checks"].items():
        if result.get("success"):
            status = result.get("status", "unknown")
            response_time = result.get("response_time", 0)
            print(f"{name:25} {status:10} {response_time:8.3f}s ✓")
        else:
            error = result.get("error_message", result.get("error", "unknown error"))
            print(f"{name:25} {'ERROR':10} {'':8} ✗ ({error})")
    
    # Monitoring endpoints
    if results["monitoring_endpoints"]:
        print("\n📊 MONITORING ENDPOINTS")
        print("-" * 60)
        for name, result in results["monitoring_endpoints"].items():
            if result.get("success"):
                response_time = result.get("response_time", 0)
                missing_keys = result.get("missing_keys", [])
                status = "✓" if not missing_keys else f"⚠️  (missing: {', '.join(missing_keys)})"
                print(f"{name:25} {response_time:8.3f}s {status}")
            else:
                error = result.get("error", "unknown error")
                print(f"{name:25} {'ERROR':8} ✗ ({error})")
    
    # Service dependencies
    print("\n🔗 SERVICE DEPENDENCIES")
    print("-" * 60)
    for name, result in results["service_dependencies"].items():
        status = result.get("status", "unknown")
        if status == "available":
            print(f"{name:25} {status:10} ✓")
        elif status == "error":
            error = result.get("details", {}).get("error", "unknown error")
            print(f"{name:25} {status:10} ✗ ({error})")
        else:
            print(f"{name:25} {status:10} ⚠️")
    
    # Cross-system monitoring
    print("\n🌐 CROSS-SYSTEM MONITORING")
    print("-" * 60)
    for name, result in results["cross_system_monitoring"].items():
        if result.get("success"):
            if name == "active_jobs_monitoring":
                count = result.get("active_jobs_count", 0)
                print(f"{name:25} {'SUCCESS':10} ✓ ({count} active jobs)")
            elif name == "metrics_collection":
                metrics = result.get("metrics_available", [])
                print(f"{name:25} {'SUCCESS':10} ✓ ({len(metrics)} metrics)")
            else:
                print(f"{name:25} {'SUCCESS':10} ✓")
        else:
            error = result.get("error", "unknown error")
            print(f"{name:25} {'ERROR':10} ✗ ({error})")
    
    # Summary
    summary = results["summary"]
    print(f"\n📈 SUMMARY")
    print("-" * 60)
    print(f"Health Checks: {summary['health_checks']['successful']}/{summary['health_checks']['total']} "
          f"({summary['health_checks']['success_rate']:.1f}%)")
    print(f"Monitoring Endpoints: {summary['monitoring_endpoints']['successful']}/{summary['monitoring_endpoints']['total']} "
          f"({summary['monitoring_endpoints']['success_rate']:.1f}%)")
    print(f"Service Dependencies: {summary['service_dependencies']['healthy']}/{summary['service_dependencies']['total']} "
          f"({summary['service_dependencies']['health_rate']:.1f}%)")
    print(f"Cross-System Monitoring: {summary['cross_system_monitoring']['successful']}/{summary['cross_system_monitoring']['total']} "
          f"({summary['cross_system_monitoring']['success_rate']:.1f}%)")
    
    overall_status = "✅ HEALTHY" if summary["overall_health"] else "⚠️  ISSUES DETECTED"
    print(f"\nOverall System Health: {overall_status}")
    
    print("\n" + "="*80)

async def main():
    """Main function to run monitoring and health check tests"""
    print("🏥 Starting Monitoring & Health Check Tests")
    print(f"Testing API at: http://{settings.api_host}:{settings.api_port}")
    
    try:
        async with MonitoringHealthTester() as tester:
            results = await tester.run_comprehensive_monitoring_tests()
            
            # Print report
            print_monitoring_report(results)
            
            # Save detailed results to file
            with open("monitoring_test_results.json", "w") as f:
                json.dump(results, f, indent=2, default=str)
            
            print(f"\n📄 Detailed results saved to: monitoring_test_results.json")
            
            # Validation
            print("\n✅ MONITORING VALIDATION")
            print("-" * 50)
            
            summary = results["summary"]
            
            # Check health check success rate
            health_rate = summary["health_checks"]["success_rate"]
            if health_rate >= 80:
                print(f"✓ Health checks: {health_rate:.1f}% success rate (target: ≥80%)")
            else:
                print(f"⚠️  Health checks: {health_rate:.1f}% success rate (target: ≥80%)")
            
            # Check monitoring endpoints
            monitoring_rate = summary["monitoring_endpoints"]["success_rate"]
            if monitoring_rate >= 80:
                print(f"✓ Monitoring endpoints: {monitoring_rate:.1f}% success rate (target: ≥80%)")
            else:
                print(f"⚠️  Monitoring endpoints: {monitoring_rate:.1f}% success rate (target: ≥80%)")
            
            # Check service dependencies
            dependency_rate = summary["service_dependencies"]["health_rate"]
            if dependency_rate >= 80:
                print(f"✓ Service dependencies: {dependency_rate:.1f}% healthy (target: ≥80%)")
            else:
                print(f"⚠️  Service dependencies: {dependency_rate:.1f}% healthy (target: ≥80%)")
            
            # Check cross-system monitoring
            cross_system_rate = summary["cross_system_monitoring"]["success_rate"]
            if cross_system_rate >= 80:
                print(f"✓ Cross-system monitoring: {cross_system_rate:.1f}% success rate (target: ≥80%)")
            else:
                print(f"⚠️  Cross-system monitoring: {cross_system_rate:.1f}% success rate (target: ≥80%)")
            
            # Overall assessment
            if summary["overall_health"]:
                print("\n🎉 Overall system monitoring is healthy!")
            else:
                print("\n⚠️  System monitoring has issues that need attention.")
            
            return results
            
    except Exception as e:
        logger.error(f"Monitoring test failed: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())