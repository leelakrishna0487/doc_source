#!/usr/bin/env python3
"""
Test Environment Setup for DocIQ-Crawling Integration

Tests the environment configuration and database setup to ensure
the system is properly configured before running the application.
"""

import asyncio
import sys
import os
from pathlib import Path
import logging

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.config.settings import IntegratedSystemSettings
from app.config.integrated_validation import validate_system_configuration
from app.db.database_manager import DatabaseManager
from app.startup import SystemStartup

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def test_environment_configuration():
    """Test environment configuration loading and validation"""
    print("\n" + "="*60)
    print("TESTING ENVIRONMENT CONFIGURATION")
    print("="*60)
    
    try:
        # Test 1: Load configuration
        print("\n1. Loading configuration...")
        try:
            settings = IntegratedSystemSettings()
            print("   ✓ Configuration loaded successfully")
            print(f"   - App: {settings.app_name} v{settings.app_version}")
            print(f"   - Environment: {settings.environment}")
            print(f"   - Debug: {settings.debug}")
        except Exception as e:
            print(f"   ✗ Configuration loading failed: {str(e)}")
            return False
        
        # Test 2: Validate configuration
        print("\n2. Validating configuration...")
        validation_result = await validate_system_configuration(settings)
        
        if validation_result.is_valid:
            print("   ✓ Configuration validation passed")
            
            warnings = validation_result.get_warnings()
            if warnings:
                print(f"   - Found {len(warnings)} warnings:")
                for warning in warnings[:3]:  # Show first 3 warnings
                    print(f"     • {warning.message}")
        else:
            print("   ✗ Configuration validation failed")
            
            errors = validation_result.get_errors()
            print(f"   - Found {len(errors)} errors:")
            for error in errors[:5]:  # Show first 5 errors
                print(f"     • [{error.category}] {error.message}")
            
            if validation_result.missing_required:
                print(f"   - Missing required variables: {', '.join(validation_result.missing_required)}")
            
            return False
        
        # Test 3: Check critical paths
        print("\n3. Checking storage paths...")
        paths_to_check = [
            ("Upload Path", settings.upload_path),
            ("Raw Files Path", settings.raw_files_path),
            ("Processed Files Path", settings.processed_files_path),
            ("ChromaDB Persist Directory", settings.chromadb_persist_directory)
        ]
        
        all_paths_ok = True
        for path_name, path_value in paths_to_check:
            try:
                path = Path(path_value)
                if path.exists() and path.is_dir() and os.access(path, os.W_OK):
                    print(f"   ✓ {path_name}: {path_value}")
                else:
                    # Try to create the path
                    path.mkdir(parents=True, exist_ok=True)
                    if os.access(path, os.W_OK):
                        print(f"   ✓ {path_name}: {path_value} (created)")
                    else:
                        print(f"   ✗ {path_name}: {path_value} (not writable)")
                        all_paths_ok = False
            except Exception as e:
                print(f"   ✗ {path_name}: {path_value} (error: {str(e)})")
                all_paths_ok = False
        
        if not all_paths_ok:
            return False
        
        print("\n✓ Environment configuration test passed")
        return True
        
    except Exception as e:
        print(f"\n✗ Environment configuration test failed: {str(e)}")
        return False


async def test_database_connections():
    """Test database connections"""
    print("\n" + "="*60)
    print("TESTING DATABASE CONNECTIONS")
    print("="*60)
    
    try:
        # Load settings
        settings = IntegratedSystemSettings()
        
        # Test database manager initialization
        print("\n1. Initializing database manager...")
        db_manager = DatabaseManager(settings)
        
        # Test database connections
        print("\n2. Testing database connections...")
        connection_success = await db_manager.initialize_connections()
        
        if connection_success:
            print("   ✓ Database connections initialized successfully")
        else:
            print("   ✗ Database connection initialization failed")
            return False
        
        # Test health check
        print("\n3. Performing health check...")
        health_status = await db_manager.health_check()
        
        print(f"   Overall Status: {health_status['overall_status']}")
        
        # Check MongoDB health
        mongodb_status = health_status.get("databases", {}).get("mongodb", {})
        if mongodb_status.get("is_healthy", False):
            print(f"   ✓ MongoDB: Connected ({mongodb_status.get('response_time_ms', 0):.1f}ms)")
            print(f"     - Database: {mongodb_status.get('database', 'unknown')}")
            print(f"     - Collections: {mongodb_status.get('collections_count', 0)}")
        else:
            print(f"   ✗ MongoDB: {mongodb_status.get('error', 'Connection failed')}")
            return False
        
        # Check ChromaDB health
        chromadb_status = health_status.get("databases", {}).get("chromadb", {})
        if chromadb_status.get("is_healthy", False):
            print(f"   ✓ ChromaDB: Connected ({chromadb_status.get('response_time_ms', 0):.1f}ms)")
            print(f"     - Host: {chromadb_status.get('host', 'unknown')}")
            print(f"     - Collections: {chromadb_status.get('collections_count', 0)}")
        else:
            print(f"   ✗ ChromaDB: {chromadb_status.get('error', 'Connection failed')}")
            return False
        
        # Test backup functionality
        print("\n4. Testing backup functionality...")
        backup_path = "./test_backup"
        backup_results = await db_manager.backup_databases(backup_path)
        
        if all(backup_results.values()):
            print("   ✓ Database backup test passed")
            # Clean up test backup
            import shutil
            if os.path.exists(backup_path):
                shutil.rmtree(backup_path)
        else:
            print(f"   ⚠ Database backup test had issues: {backup_results}")
        
        # Close connections
        await db_manager.close_connections()
        
        print("\n✓ Database connection test passed")
        return True
        
    except Exception as e:
        print(f"\n✗ Database connection test failed: {str(e)}")
        return False


async def test_system_startup():
    """Test complete system startup process"""
    print("\n" + "="*60)
    print("TESTING SYSTEM STARTUP")
    print("="*60)
    
    try:
        # Test system startup
        print("\n1. Testing system startup process...")
        startup_manager = SystemStartup()
        
        startup_success = await startup_manager.initialize_system()
        
        if startup_success:
            print("   ✓ System startup completed successfully")
            
            # Get startup info
            startup_info = startup_manager.get_startup_info()
            print(f"   - Startup time: {startup_info['startup_time']}")
            print(f"   - Uptime: {startup_info['uptime_seconds']:.2f} seconds")
            print(f"   - Initialized: {startup_info['initialization_complete']}")
        else:
            print("   ✗ System startup failed")
            return False
        
        # Test shutdown
        print("\n2. Testing graceful shutdown...")
        await startup_manager.shutdown()
        print("   ✓ Graceful shutdown completed")
        
        print("\n✓ System startup test passed")
        return True
        
    except Exception as e:
        print(f"\n✗ System startup test failed: {str(e)}")
        return False


async def main():
    """Run all environment setup tests"""
    print("DocIQ-Crawling Integration - Environment Setup Test")
    print("=" * 60)
    
    # Check if .env file exists
    env_file = Path(".env")
    if not env_file.exists():
        print("\n⚠ WARNING: .env file not found!")
        print("Please copy .env.example to .env and configure your settings.")
        print("Some tests may fail without proper configuration.")
        
        # Ask user if they want to continue
        try:
            response = input("\nContinue with tests anyway? (y/N): ").strip().lower()
            if response != 'y':
                print("Exiting...")
                return False
        except KeyboardInterrupt:
            print("\nExiting...")
            return False
    
    # Run tests
    tests = [
        ("Environment Configuration", test_environment_configuration),
        ("Database Connections", test_database_connections),
        ("System Startup", test_system_startup)
    ]
    
    passed_tests = 0
    total_tests = len(tests)
    
    for test_name, test_func in tests:
        try:
            print(f"\n{'='*20} {test_name} {'='*20}")
            success = await test_func()
            if success:
                passed_tests += 1
                print(f"\n✓ {test_name} PASSED")
            else:
                print(f"\n✗ {test_name} FAILED")
        except Exception as e:
            print(f"\n✗ {test_name} FAILED with exception: {str(e)}")
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Tests Passed: {passed_tests}/{total_tests}")
    
    if passed_tests == total_tests:
        print("🎉 All tests passed! Your environment is properly configured.")
        print("\nYou can now start the application with:")
        print("  python -m uvicorn app.api.main:app --reload")
        return True
    else:
        print("❌ Some tests failed. Please check your configuration.")
        print("\nCommon issues:")
        print("1. Missing or incorrect environment variables in .env file")
        print("2. Database services not running (MongoDB, ChromaDB)")
        print("3. Invalid API keys or connection strings")
        print("4. Insufficient file system permissions")
        print("\nRefer to the setup documentation for help.")
        return False


if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nTest failed with unexpected error: {str(e)}")
        sys.exit(1)