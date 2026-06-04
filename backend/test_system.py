#!/usr/bin/env python3
"""
System Test Script for Coding Platform
Tests all major components to verify the system is working properly.
"""

import sys
import os
import requests
import time
import json
from datetime import datetime

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    try:
        import fastapi
        import uvicorn
        import mysql.connector
        from complexity_analyzer import analyze_code_complexity
        from simple_database import db
        from free_ai_service import free_ai_service
        print("[PASS] All imports successful")
        return True
    except ImportError as e:
        print(f"[FAIL] Import failed: {e}")
        return False

def test_database_connection():
    """Test database connection"""
    print("Testing database connection...")
    try:
        from simple_database import db
        # Try to initialize or connect
        result = db.get_user_by_id("test-id")  # This will test connection
        print("[PASS] Database connection successful")
        return True
    except Exception as e:
        print(f"[FAIL] Database connection failed: {e}")
        return False

def test_complexity_analyzer():
    """Test complexity analyzer"""
    print("Testing complexity analyzer...")
    try:
        from complexity_analyzer import analyze_code_complexity
        
        test_code = """
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

for i in range(10):
    print(fibonacci(i))
"""
        result = analyze_code_complexity(test_code)
        
        if isinstance(result, dict) and 'time_complexity' in result:
            print("[PASS] Complexity analyzer working")
            print(f"  Time complexity: {result.get('time_complexity', 'N/A')}")
            return True
        else:
            print("[FAIL] Complexity analyzer returned unexpected format")
            return False
    except Exception as e:
        print(f"[FAIL] Complexity analyzer failed: {e}")
        return False

def test_ai_service():
    """Test AI service"""
    print("Testing AI service...")
    try:
        from free_ai_service import free_ai_service
        
        test_code = "print('Hello, World!')"
        response = free_ai_service.analyze_code_with_ai(test_code, "What does this code do?")
        
        if response and isinstance(response, str):
            print("[PASS] AI service working")
            print(f"  Response length: {len(response)} characters")
            return True
        else:
            print("[FAIL] AI service returned no response")
            return False
    except Exception as e:
        print(f"[FAIL] AI service failed: {e}")
        return False

def test_code_execution():
    """Test code execution functionality"""
    print("Testing code execution...")
    try:
        import asyncio
        import uuid
        
        # Import the execute function from main
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from main import execute_python_code
        
        test_code = "print('Test execution successful')"
        
        async def run_test():
            result = await execute_python_code(test_code)
            return result
        
        result = asyncio.run(run_test())
        
        if result['success'] and 'Test execution successful' in result['output']:
            print("[PASS] Code execution working")
            return True
        else:
            print(f"[FAIL] Code execution failed: {result}")
            return False
    except Exception as e:
        print(f"[FAIL] Code execution test failed: {e}")
        return False

def test_environment_variables():
    """Test environment variables"""
    print("Testing environment variables...")
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        required_vars = ['SECRET_KEY', 'OPENAI_API_KEY']
        missing_vars = []
        
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            print(f"[FAIL] Missing environment variables: {missing_vars}")
            return False
        else:
            print("[PASS] All required environment variables present")
            return True
    except Exception as e:
        print(f"[FAIL] Environment variables test failed: {e}")
        return False

def run_all_tests():
    """Run all tests and provide summary"""
    print("=" * 50)
    print("CODING PLATFORM SYSTEM TEST")
    print("=" * 50)
    print(f"Test started at: {datetime.now()}")
    print()
    
    tests = [
        ("Environment Variables", test_environment_variables),
        ("Module Imports", test_imports),
        ("Database Connection", test_database_connection),
        ("Complexity Analyzer", test_complexity_analyzer),
        ("AI Service", test_ai_service),
        ("Code Execution", test_code_execution),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n--- {test_name} ---")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"[FAIL] {test_name} crashed: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        symbol = "[PASS]" if result else "[FAIL]"
        print(f"{symbol} {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print("SUCCESS: All tests passed! Your system is ready to use.")
        return True
    else:
        print("WARNING: Some tests failed. Please check the issues above.")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)