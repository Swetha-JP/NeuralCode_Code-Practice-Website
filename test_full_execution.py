#!/usr/bin/env python3
"""
Test full execution pipeline
"""
import sys
import os
sys.path.append('backend')

from simple_docker_executor import simple_docker_executor

def test_languages():
    """Test execution in multiple languages"""
    
    tests = [
        {
            'language': 'python',
            'code': '''
print("Hello from Python!")
for i in range(3):
    print(f"Count: {i}")
'''
        },
        {
            'language': 'cpp',
            'code': '''
#include <iostream>
using namespace std;

int main() {
    cout << "Hello from C++!" << endl;
    for(int i = 0; i < 3; i++) {
        cout << "Count: " << i << endl;
    }
    return 0;
}
'''
        }
    ]
    
    print("Testing Docker execution for multiple languages:")
    print("=" * 50)
    
    for test in tests:
        print(f"\nTesting {test['language'].upper()}:")
        result = simple_docker_executor.execute_interactive(test['code'], test['language'])
        
        if result['success']:
            print("SUCCESS: Code executed successfully")
            print("Output:")
            print(result['output'])
        else:
            print("FAILED: Execution failed")
            print(f"Error: {result['error']}")
        
        print("-" * 30)

if __name__ == "__main__":
    print(f"Docker available: {simple_docker_executor.available}")
    if simple_docker_executor.available:
        test_languages()
    else:
        print("Docker not available - install Docker Desktop first")