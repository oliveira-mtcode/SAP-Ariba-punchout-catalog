#!/usr/bin/env python3
"""
Test runner script for SAP Ariba Punchout Catalog Integration
"""
import sys
import subprocess
import os
from pathlib import Path


def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n🔄 {description}")
    print(f"Running: {command}")
    print("-" * 50)
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed with exit code {e.returncode}")
        print("STDOUT:", e.stdout)
        print("STDERR:", e.stderr)
        return False


def main():
    """Main test runner"""
    print("🚀 SAP Ariba Punchout Catalog - Test Runner")
    print("=" * 60)
    
    # Check if we're in the right directory
    if not Path("app").exists() or not Path("tests").exists():
        print("❌ Please run this script from the project root directory")
        sys.exit(1)
    
    # Test commands
    tests = [
        ("python -m pytest tests/test_cxml_handler.py -v", "cXML Handler Tests"),
        ("python -m pytest tests/test_catalog_service.py -v", "Catalog Service Tests"),
        ("python -m pytest tests/test_integration.py -v", "Integration Tests"),
        ("python -m pytest tests/test_workflow_simulation.py -v", "Workflow Simulation Tests"),
        ("python -m pytest tests/ -v --tb=short", "All Tests"),
    ]
    
    # Run tests
    passed = 0
    total = len(tests)
    
    for command, description in tests:
        if run_command(command, description):
            passed += 1
        else:
            print(f"\n⚠️  {description} failed, but continuing with other tests...")
    
    # Summary
    print("\n" + "=" * 60)
    print(f"📊 Test Summary: {passed}/{total} test suites passed")
    
    if passed == total:
        print("🎉 All tests passed successfully!")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the output above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())



