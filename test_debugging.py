#!/usr/bin/env python3
"""
Test script for debugging functionality
"""

import requests
import json
import time

API_BASE = "http://localhost:8000/api"

# Test code for debugging
test_code = """
def factorial(n):
    if n <= 1:
        return 1
    result = n * factorial(n - 1)
    return result

def fibonacci(n):
    if n <= 1:
        return n
    a, b = 0, 1
    for i in range(2, n + 1):
        a, b = b, a + b
    return b

# Test variables
x = 5
y = 10
fact_result = factorial(x)
fib_result = fibonacci(y)

print(f"Factorial of {x} is {fact_result}")
print(f"Fibonacci of {y} is {fib_result}")
"""

def test_debug_execution():
    """Test debug execution endpoint"""
    print("🔍 Testing Debug Execution...")
    
    # You'll need a valid token - register/login first
    token = "your-jwt-token-here"  # Replace with actual token
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }
    
    payload = {
        "code": test_code,
        "language": "python"
    }
    
    try:
        response = requests.post(f"{API_BASE}/debug/execute", 
                               json=payload, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Debug execution successful!")
            print(f"Session ID: {result.get('session_id')}")
            print(f"Output: {result.get('output', '')[:100]}...")
            print(f"Variables found: {len(result.get('final_variables', {}))}")
            print(f"Trace entries: {len(result.get('trace', []))}")
            return result.get('session_id')
        else:
            print(f"❌ Debug execution failed: {response.status_code}")
            print(response.text)
            return None
            
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return None

def test_breakpoints(session_id):
    """Test breakpoint management"""
    if not session_id:
        return
        
    print("\n🔴 Testing Breakpoints...")
    
    token = "your-jwt-token-here"  # Replace with actual token
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }
    
    # Set breakpoint at line 5
    payload = {
        "session_id": session_id,
        "line_number": 5,
        "action": "set"
    }
    
    try:
        response = requests.post(f"{API_BASE}/debug/breakpoint", 
                               json=payload, headers=headers)
        
        if response.status_code == 200:
            print("✅ Breakpoint set successfully!")
        else:
            print(f"❌ Breakpoint failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Breakpoint request failed: {e}")

def test_variable_inspection(session_id):
    """Test variable inspection"""
    if not session_id:
        return
        
    print("\n🔍 Testing Variable Inspection...")
    
    token = "your-jwt-token-here"  # Replace with actual token
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }
    
    # Inspect variable 'x'
    payload = {
        "session_id": session_id,
        "variable_name": "x"
    }
    
    try:
        response = requests.post(f"{API_BASE}/debug/variable", 
                               json=payload, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Variable inspection successful!")
            print(f"Variable value: {result}")
        else:
            print(f"❌ Variable inspection failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Variable inspection request failed: {e}")

def test_performance_analysis():
    """Test performance analysis"""
    print("\n📊 Testing Performance Analysis...")
    
    token = "your-jwt-token-here"  # Replace with actual token
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }
    
    payload = {"code": test_code}
    
    try:
        response = requests.post(f"{API_BASE}/debug/performance", 
                               json=payload, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Performance analysis successful!")
            print(f"Total calls: {result.get('total_calls', 'N/A')}")
            print(f"Total time: {result.get('total_time', 'N/A')}")
        else:
            print(f"❌ Performance analysis failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Performance analysis request failed: {e}")

def test_memory_analysis():
    """Test memory analysis"""
    print("\n💾 Testing Memory Analysis...")
    
    token = "your-jwt-token-here"  # Replace with actual token
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}"
    }
    
    payload = {"code": test_code}
    
    try:
        response = requests.post(f"{API_BASE}/debug/memory", 
                               json=payload, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Memory analysis successful!")
            print(f"Peak memory: {result.get('memory_mb', 'N/A')} MB")
        else:
            print(f"❌ Memory analysis failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Memory analysis request failed: {e}")

def main():
    """Run all debugging tests"""
    print("🚀 Starting Debugging Feature Tests")
    print("=" * 50)
    
    # Test debug execution
    session_id = test_debug_execution()
    
    # Test other features
    test_breakpoints(session_id)
    test_variable_inspection(session_id)
    test_performance_analysis()
    test_memory_analysis()
    
    print("\n" + "=" * 50)
    print("🎉 Debugging tests completed!")
    print("\nNote: Replace 'your-jwt-token-here' with actual JWT token")
    print("You can get a token by registering/logging in through the web interface")

if __name__ == "__main__":
    main()