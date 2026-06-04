#!/usr/bin/env python3
"""
Test script to verify the complexity analyzer works for different code types
"""

from complexity_analyzer import analyze_code_complexity

def test_analyzer():
    print("Testing Complexity Analyzer...")
    print("=" * 50)
    
    # Test cases
    test_cases = [
        # Simple code
        ("print('Hello World')", "Simple print statement"),
        
        # Loop
        ("""
for i in range(10):
    print(i)
""", "Simple for loop"),
        
        # Nested loops
        ("""
for i in range(10):
    for j in range(10):
        print(i, j)
""", "Nested loops"),
        
        # Recursion
        ("""
def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n-1)
""", "Recursive function"),
        
        # Fibonacci (exponential)
        ("""
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
""", "Fibonacci recursion"),
        
        # Sorting
        ("""
numbers = [3, 1, 4, 1, 5]
numbers.sort()
print(numbers)
""", "Sorting algorithm"),
        
        # Complex algorithm
        ("""
def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        for j in range(0, n-i-1):
            if arr[j] > arr[j+1]:
                arr[j], arr[j+1] = arr[j+1], arr[j]
    return arr
""", "Bubble sort implementation"),
        
        # Empty code
        ("", "Empty code"),
        
        # Invalid syntax (should still work)
        ("for i in range(10", "Invalid syntax"),
    ]
    
    for code, description in test_cases:
        print(f"\nTest: {description}")
        print("-" * 30)
        result = analyze_code_complexity(code)
        print(f"Time Complexity: {result['time_complexity']}")
        print(f"Space Complexity: {result['space_complexity']}")
        print(f"Optimization Score: {result['optimization_score']}")
        print(f"Explanation: {', '.join(result['explanation'])}")
        print(f"Is Optimized: {result['is_optimized']}")

if __name__ == "__main__":
    test_analyzer()