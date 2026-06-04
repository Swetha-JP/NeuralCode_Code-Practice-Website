#!/usr/bin/env python3
"""
Test Docker execution directly
"""
import sys
import os
sys.path.append('backend')

from docker_executor import docker_executor

def test_docker():
    print("Testing Docker executor...")
    
    # Test Python code
    python_code = """
print("Hello from Docker!")
for i in range(5):
    print(f"Number: {i}")
"""
    
    print("Testing Python execution:")
    result = docker_executor.execute_interactive(python_code, 'python')
    print(f"Success: {result['success']}")
    print(f"Output: {result['output']}")
    print(f"Error: {result['error']}")
    print("-" * 50)
    
    # Test C++ code
    cpp_code = """
#include <iostream>
using namespace std;

int main() {
    cout << "Hello from C++ in Docker!" << endl;
    for(int i = 0; i < 5; i++) {
        cout << "Number: " << i << endl;
    }
    return 0;
}
"""
    
    print("Testing C++ execution:")
    result = docker_executor.execute_interactive(cpp_code, 'cpp')
    print(f"Success: {result['success']}")
    print(f"Output: {result['output']}")
    print(f"Error: {result['error']}")

if __name__ == "__main__":
    test_docker()