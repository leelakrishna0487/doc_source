#!/usr/bin/env python3
"""
Performance testing script for the reorganized API structure.

This script tests:
1. Response times for all API endpoints
2. Concurrent job execution across domains
3. Load testing for critical endpoints
4. Memory and CPU usage monitoring
"""

import asyncio
import aiohttp
import time
import statistics
import json
import psutil
import os
import sys
from typing import Dict, List, Tuple, Any
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor
import threading
import logging

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app.config.settings import settings

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class PerformanceMetrics:
    """Performance metrics for an endpoint"""
    endpoint: str
    method: str
    response_times: List[float]
    success_count: int
    error_count: int
    avg_response_time: float
    min_response_time: float
    max_response_time: float
    p95_response_time: float
    p99_response_time: float
    requests_per_second: float
    
    @classmethod
    def from_results(cls, endpoint: str, method: str, results: List[Tuple[float, bool]], duration: float):
        """Create metrics from test results"""
        response_times = [r[0] for r in results]
        success_count = sum(1 for r in results if r[1])
        error_count = len(results) - success_count
        
        if response_times:
            avg_response_time = statistics.mean(response_times)
            min_response_time = min(response_times)
            max_response_time = max(response_times)
            p95_response_time = statistics.quantiles(response_times, n=20)[18] if len(response_times) > 1 else response_times[0]
            p99_response_time = statistics.quantiles(response_times, n=100)[98] if len(response_times) > 1 else response_times[0]
        else:
            avg_response_time = min_response_time = max_response_time = p95_response_time = p99_response_time = 0
        
        requests_per_second = len(results) / duration if duration > 0 else 0
        
        return cls(
            endpoint=endpoint,
            method=method,
            response_times=response_times,
            success_count=success_count,
            error_count=error_count,
            avg_response_time=avg_response_time,
            min_response_time=min_response_time,
            max_response_time=max_response_time,
            p95_response_time=p95_response_time,
            p99_response_time=p99_response_time,
            requests_per_second=requests_per_second
        )

class SystemMonitor:
    """Monitor system resources during testing"""
    
    def __init__(self):
        self.monitoring = False
        self.metrics = []
        self.monitor_thread = None
    
    def start_monitoring(self):
        """Start monitoring system resources"""
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop)
        self.monitor_thread.start()
    
    def stop_monitoring(self):
        """Stop monitoring and return metrics"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join()
        return self.metrics
    
    def _monitor_loop(self):
        """Monitor system resources in a loop"""
        while self.monitoring:
            try:
                cpu_percent = psutil.cpu_percent(interval=1)
                memory = psutil.virtual_memory()
                disk = psutil.disk_usage('/')
                
                self.metrics.append({
                    'timestamp': time.time(),
                    'cpu_percent': cpu_percent,
                    'memory_percent': memory.percent,
                    'memory_used_mb': memory.used / (1024 * 1024),
                    'disk_percent': disk.percent,
                    'disk_used_gb': disk.used / (1024 * 1024 * 1024)
                })
            except Exception as e:
                logger.warning(f"Error monitoring system resources: {e}")
            
            time.sleep(1)

class APIPerformanceTester:
    """Performance tester for the reorganized API structure"""
    
    def __init__(self, base_url: str = None):
        self.base_url = base_url or f"http://{settings.api_host}:{settings.api_port}"
        self.session = None
        self.system_monitor = SystemMonitor()
        
        # Define API endpoints to test
        self.endpoints = {
            # Core endpoints
            "root": {"method": "GET", "path": "/"},
            "system_info": {"method": "GET", "path": "/api/info"},
            "health": {"method": "GET", "path": "/api/health"},
            
            # Crawlmaster endpoints
            "crawlmaster_jobs": {"method": "GET", "path": "/api/crawlmaster/jobs"},
            "crawlmaster_health": {"method": "GET", "path": "/api/crawlmaster/health"},
            
            # DocIQ endpoints
            "dociq_jobs": {"method": "GET", "path": "/api/dociq/jobs"},
            "dociq_settings": {"method": "GET", "path": "/api/dociq/settings"},
            "dociq_documents": {"method": "GET", "path": "/api/dociq/documents"},
            "dociq_chromadb": {"method": "GET", "path": "/api/dociq/chromadb/status"},
            
            # Integration endpoints
            "integration_jobs": {"method": "GET", "path": "/api/integration/jobs"},
            "integration_workflows": {"method": "GET", "path": "/api/integration/workflows"},
            "integration_monitoring": {"method": "GET", "path": "/api/integration/monitoring/health"},
        }
    
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=30),
            connector=aiohttp.TCPConnector(limit=100)
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def test_endpoint(self, endpoint_name: str, endpoint_config: Dict[str, str]) -> Tuple[float, bool]:
        """Test a single endpoint and return response time and success status"""
        url = f"{self.base_url}{endpoint_config['path']}"
        method = endpoint_config['method']
        
        start_time = time.time()
        try:
            async with self.session.request(method, url) as response:
                await response.text()  # Read response body
                response_time = time.time() - start_time
                success = 200 <= response.status < 400
                return response_time, success
        except Exception as e:
            response_time = time.time() - start_time
            logger.warning(f"Error testing {endpoint_name}: {e}")
            return response_time, False
    
    async def load_test_endpoint(self, endpoint_name: str, endpoint_config: Dict[str, str], 
                               concurrent_requests: int = 10, duration_seconds: int = 30) -> PerformanceMetrics:
        """Load test a single endpoint"""
        logger.info(f"Load testing {endpoint_name} with {concurrent_requests} concurrent requests for {duration_seconds}s")
        
        results = []
        start_time = time.time()
        end_time = start_time + duration_seconds
        
        async def make_requests():
            while time.time() < end_time:
                tasks = []
                for _ in range(concurrent_requests):
                    if time.time() >= end_time:
                        break
                    tasks.append(self.test_endpoint(endpoint_name, endpoint_config))
                
                if tasks:
                    batch_results = await asyncio.gather(*tasks, return_exceptions=True)
                    for result in batch_results:
                        if isinstance(result, tuple):
                            results.append(result)
                        else:
                            results.append((0.0, False))
                
                # Small delay to prevent overwhelming the server
                await asyncio.sleep(0.1)
        
        await make_requests()
        actual_duration = time.time() - start_time
        
        return PerformanceMetrics.from_results(
            endpoint_name, endpoint_config['method'], results, actual_duration
        )
    
    async def test_concurrent_job_execution(self) -> Dict[str, Any]:
        """Test concurrent job execution across different domains"""
        logger.info("Testing concurrent job execution across domains")
        
        # Test data for different job types
        crawl_job_data = {
            "job_name": "Performance Test Crawl Job",
            "urls": ["https://httpbin.org/json"],
            "priority": "normal"
        }
        
        dociq_job_data = {
            "job_name": "Performance Test DocIQ Job",
            "document_type": "financial",
            "priority": "normal"
        }
        
        integration_job_data = {
            "job_name": "Performance Test Integration Job",
            "crawl_config": crawl_job_data,
            "dociq_config": dociq_job_data,
            "priority": "normal"
        }
        
        # Create jobs concurrently
        start_time = time.time()
        
        tasks = []
        
        # Create crawlmaster jobs
        for i in range(3):
            job_data = crawl_job_data.copy()
            job_data["job_name"] = f"Crawl Job {i+1}"
            tasks.append(self._create_job("crawlmaster", job_data))
        
        # Create DocIQ jobs
        for i in range(3):
            job_data = dociq_job_data.copy()
            job_data["job_name"] = f"DocIQ Job {i+1}"
            tasks.append(self._create_job("dociq", job_data))
        
        # Create integration jobs
        for i in range(2):
            job_data = integration_job_data.copy()
            job_data["job_name"] = f"Integration Job {i+1}"
            tasks.append(self._create_job("integration", job_data))
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        creation_time = time.time() - start_time
        
        # Analyze results
        successful_jobs = []
        failed_jobs = []
        
        for i, result in enumerate(results):
            if isinstance(result, dict) and result.get("success"):
                successful_jobs.append(result)
            else:
                failed_jobs.append({"index": i, "error": str(result)})
        
        return {
            "total_jobs": len(tasks),
            "successful_jobs": len(successful_jobs),
            "failed_jobs": len(failed_jobs),
            "creation_time_seconds": creation_time,
            "jobs_per_second": len(tasks) / creation_time if creation_time > 0 else 0,
            "job_details": successful_jobs,
            "errors": failed_jobs
        }
    
    async def _create_job(self, domain: str, job_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a job in the specified domain"""
        endpoints = {
            "crawlmaster": "/api/crawlmaster/jobs",
            "dociq": "/api/dociq/jobs",
            "integration": "/api/integration/jobs"
        }
        
        url = f"{self.base_url}{endpoints[domain]}"
        
        try:
            async with self.session.post(url, json=job_data) as response:
                response_data = await response.json()
                return {
                    "success": 200 <= response.status < 400,
                    "domain": domain,
                    "job_data": job_data,
                    "response": response_data,
                    "status_code": response.status
                }
        except Exception as e:
            return {
                "success": False,
                "domain": domain,
                "job_data": job_data,
                "error": str(e)
            }
    
    async def run_performance_tests(self) -> Dict[str, Any]:
        """Run comprehensive performance tests"""
        logger.info("Starting comprehensive performance tests")
        
        # Start system monitoring
        self.system_monitor.start_monitoring()
        
        test_results = {
            "test_start_time": time.time(),
            "endpoint_tests": {},
            "load_tests": {},
            "concurrent_job_test": {},
            "system_metrics": {}
        }
        
        try:
            # Test individual endpoints
            logger.info("Testing individual endpoint response times")
            for endpoint_name, endpoint_config in self.endpoints.items():
                try:
                    response_time, success = await self.test_endpoint(endpoint_name, endpoint_config)
                    test_results["endpoint_tests"][endpoint_name] = {
                        "response_time": response_time,
                        "success": success,
                        "endpoint": endpoint_config["path"],
                        "method": endpoint_config["method"]
                    }
                    logger.info(f"{endpoint_name}: {response_time:.3f}s ({'✓' if success else '✗'})")
                except Exception as e:
                    logger.error(f"Error testing {endpoint_name}: {e}")
                    test_results["endpoint_tests"][endpoint_name] = {
                        "error": str(e),
                        "success": False
                    }
            
            # Load test critical endpoints
            logger.info("Running load tests on critical endpoints")
            critical_endpoints = ["health", "system_info", "crawlmaster_jobs", "dociq_jobs", "integration_monitoring"]
            
            for endpoint_name in critical_endpoints:
                if endpoint_name in self.endpoints:
                    try:
                        metrics = await self.load_test_endpoint(
                            endpoint_name, 
                            self.endpoints[endpoint_name],
                            concurrent_requests=5,
                            duration_seconds=10
                        )
                        test_results["load_tests"][endpoint_name] = {
                            "avg_response_time": metrics.avg_response_time,
                            "min_response_time": metrics.min_response_time,
                            "max_response_time": metrics.max_response_time,
                            "p95_response_time": metrics.p95_response_time,
                            "p99_response_time": metrics.p99_response_time,
                            "requests_per_second": metrics.requests_per_second,
                            "success_count": metrics.success_count,
                            "error_count": metrics.error_count,
                            "total_requests": len(metrics.response_times)
                        }
                        logger.info(f"{endpoint_name} load test: {metrics.requests_per_second:.1f} req/s, "
                                  f"avg: {metrics.avg_response_time:.3f}s, p95: {metrics.p95_response_time:.3f}s")
                    except Exception as e:
                        logger.error(f"Error load testing {endpoint_name}: {e}")
                        test_results["load_tests"][endpoint_name] = {"error": str(e)}
            
            # Test concurrent job execution
            logger.info("Testing concurrent job execution")
            try:
                concurrent_results = await self.test_concurrent_job_execution()
                test_results["concurrent_job_test"] = concurrent_results
                logger.info(f"Concurrent job test: {concurrent_results['successful_jobs']}/{concurrent_results['total_jobs']} "
                          f"jobs created in {concurrent_results['creation_time_seconds']:.2f}s")
            except Exception as e:
                logger.error(f"Error testing concurrent job execution: {e}")
                test_results["concurrent_job_test"] = {"error": str(e)}
        
        finally:
            # Stop monitoring and collect metrics
            system_metrics = self.system_monitor.stop_monitoring()
            test_results["system_metrics"] = self._analyze_system_metrics(system_metrics)
            test_results["test_end_time"] = time.time()
            test_results["total_test_duration"] = test_results["test_end_time"] - test_results["test_start_time"]
        
        return test_results
    
    def _analyze_system_metrics(self, metrics: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze system metrics collected during testing"""
        if not metrics:
            return {"error": "No system metrics collected"}
        
        cpu_values = [m["cpu_percent"] for m in metrics]
        memory_values = [m["memory_percent"] for m in metrics]
        memory_used_values = [m["memory_used_mb"] for m in metrics]
        
        return {
            "cpu": {
                "avg_percent": statistics.mean(cpu_values),
                "max_percent": max(cpu_values),
                "min_percent": min(cpu_values)
            },
            "memory": {
                "avg_percent": statistics.mean(memory_values),
                "max_percent": max(memory_values),
                "min_percent": min(memory_values),
                "avg_used_mb": statistics.mean(memory_used_values),
                "max_used_mb": max(memory_used_values)
            },
            "sample_count": len(metrics),
            "monitoring_duration": metrics[-1]["timestamp"] - metrics[0]["timestamp"] if len(metrics) > 1 else 0
        }

def print_performance_report(results: Dict[str, Any]):
    """Print a formatted performance report"""
    print("\n" + "="*80)
    print("API PERFORMANCE TEST REPORT")
    print("="*80)
    
    print(f"\nTest Duration: {results['total_test_duration']:.2f} seconds")
    print(f"Test Start: {time.ctime(results['test_start_time'])}")
    
    # Endpoint tests
    print("\n📊 ENDPOINT RESPONSE TIMES")
    print("-" * 50)
    for endpoint, data in results["endpoint_tests"].items():
        if "response_time" in data:
            status = "✓" if data["success"] else "✗"
            print(f"{endpoint:25} {data['response_time']:8.3f}s {status}")
        else:
            print(f"{endpoint:25} {'ERROR':>8} ✗")
    
    # Load tests
    if results["load_tests"]:
        print("\n🚀 LOAD TEST RESULTS")
        print("-" * 80)
        print(f"{'Endpoint':<20} {'Req/s':<8} {'Avg(ms)':<8} {'P95(ms)':<8} {'P99(ms)':<8} {'Success':<8}")
        print("-" * 80)
        for endpoint, data in results["load_tests"].items():
            if "requests_per_second" in data:
                print(f"{endpoint:<20} {data['requests_per_second']:7.1f} "
                      f"{data['avg_response_time']*1000:7.1f} "
                      f"{data['p95_response_time']*1000:7.1f} "
                      f"{data['p99_response_time']*1000:7.1f} "
                      f"{data['success_count']:7d}")
    
    # Concurrent job test
    if results["concurrent_job_test"] and "total_jobs" in results["concurrent_job_test"]:
        job_data = results["concurrent_job_test"]
        print(f"\n⚡ CONCURRENT JOB EXECUTION")
        print("-" * 50)
        print(f"Total Jobs Created: {job_data['total_jobs']}")
        print(f"Successful: {job_data['successful_jobs']}")
        print(f"Failed: {job_data['failed_jobs']}")
        print(f"Creation Time: {job_data['creation_time_seconds']:.2f}s")
        print(f"Jobs per Second: {job_data['jobs_per_second']:.1f}")
    
    # System metrics
    if results["system_metrics"] and "cpu" in results["system_metrics"]:
        sys_data = results["system_metrics"]
        print(f"\n💻 SYSTEM RESOURCE USAGE")
        print("-" * 50)
        print(f"CPU Usage - Avg: {sys_data['cpu']['avg_percent']:.1f}%, Max: {sys_data['cpu']['max_percent']:.1f}%")
        print(f"Memory Usage - Avg: {sys_data['memory']['avg_percent']:.1f}%, Max: {sys_data['memory']['max_percent']:.1f}%")
        print(f"Memory Used - Avg: {sys_data['memory']['avg_used_mb']:.0f}MB, Max: {sys_data['memory']['max_used_mb']:.0f}MB")
    
    print("\n" + "="*80)

async def main():
    """Main function to run performance tests"""
    print("🚀 Starting API Performance Tests")
    print(f"Testing API at: http://{settings.api_host}:{settings.api_port}")
    
    try:
        async with APIPerformanceTester() as tester:
            results = await tester.run_performance_tests()
            
            # Print report
            print_performance_report(results)
            
            # Save detailed results to file
            with open("performance_test_results.json", "w") as f:
                json.dump(results, f, indent=2, default=str)
            
            print(f"\n📄 Detailed results saved to: performance_test_results.json")
            
            # Performance validation
            print("\n✅ PERFORMANCE VALIDATION")
            print("-" * 50)
            
            # Check if any endpoint is too slow
            slow_endpoints = []
            for endpoint, data in results["endpoint_tests"].items():
                if "response_time" in data and data["response_time"] > 2.0:  # 2 second threshold
                    slow_endpoints.append((endpoint, data["response_time"]))
            
            if slow_endpoints:
                print("⚠️  Slow endpoints detected:")
                for endpoint, time_taken in slow_endpoints:
                    print(f"   {endpoint}: {time_taken:.3f}s")
            else:
                print("✓ All endpoints respond within acceptable time limits")
            
            # Check load test performance
            if results["load_tests"]:
                low_throughput = []
                for endpoint, data in results["load_tests"].items():
                    if "requests_per_second" in data and data["requests_per_second"] < 10:  # 10 req/s threshold
                        low_throughput.append((endpoint, data["requests_per_second"]))
                
                if low_throughput:
                    print("⚠️  Low throughput endpoints:")
                    for endpoint, rps in low_throughput:
                        print(f"   {endpoint}: {rps:.1f} req/s")
                else:
                    print("✓ All tested endpoints meet throughput requirements")
            
            # Check concurrent job execution
            if results["concurrent_job_test"] and "total_jobs" in results["concurrent_job_test"]:
                job_data = results["concurrent_job_test"]
                success_rate = job_data["successful_jobs"] / job_data["total_jobs"] * 100
                if success_rate < 80:  # 80% success rate threshold
                    print(f"⚠️  Low concurrent job success rate: {success_rate:.1f}%")
                else:
                    print(f"✓ Concurrent job execution success rate: {success_rate:.1f}%")
            
            return results
            
    except Exception as e:
        logger.error(f"Performance test failed: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())