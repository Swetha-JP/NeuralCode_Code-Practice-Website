#!/usr/bin/env python3
"""
Test the universal complexity analyzer with various code types
"""

from universal_complexity_analyzer import analyze_code_complexity_universal

def test_universal_analyzer():
    print("Testing Universal Complexity Analyzer...")
    print("=" * 60)
    
    # Comprehensive test cases
    test_cases = [
        # Basic programs
        ("print('Hello World')", "Simple print"),
        ("x = 5\ny = 10\nprint(x + y)", "Simple arithmetic"),
        
        # Loops
        ("""
for i in range(10):
    print(i)
""", "Simple for loop"),
        
        ("""
i = 0
while i < 10:
    print(i)
    i += 1
""", "While loop"),
        
        # Nested loops
        ("""
for i in range(5):
    for j in range(5):
        print(i * j)
""", "Nested loops"),
        
        # Functions
        ("""
def add_numbers(a, b):
    return a + b

result = add_numbers(5, 3)
print(result)
""", "Simple function"),
        
        # Recursion
        ("""
def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n-1)
""", "Factorial recursion"),
        
        # Fibonacci
        ("""
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
""", "Fibonacci recursion"),
        
        # Sorting
        ("""
numbers = [64, 34, 25, 12, 22, 11, 90]
numbers.sort()
print(numbers)
""", "Built-in sorting"),
        
        # Bubble sort
        ("""
def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        for j in range(0, n-i-1):
            if arr[j] > arr[j+1]:
                arr[j], arr[j+1] = arr[j+1], arr[j]
    return arr
""", "Bubble sort algorithm"),
        
        # Binary search
        ("""
def binary_search(arr, target):
    left, right = 0, len(arr) - 1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1
""", "Binary search"),
        
        # List comprehension
        ("""
squares = [x**2 for x in range(10)]
print(squares)
""", "List comprehension"),
        
        # Dictionary operations
        ("""
data = {'a': 1, 'b': 2, 'c': 3}
for key, value in data.items():
    print(f"{key}: {value}")
""", "Dictionary iteration"),
        
        # String processing
        ("""
def is_palindrome(s):
    s = s.lower().replace(' ', '')
    return s == s[::-1]

print(is_palindrome("A man a plan a canal Panama"))
""", "Palindrome check"),
        
        # Mathematical computation
        ("""
def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True

primes = [i for i in range(2, 100) if is_prime(i)]
print(primes)
""", "Prime number generation"),
        
        # File operations
        ("""
try:
    with open('data.txt', 'r') as file:
        content = file.read()
        lines = content.split('\\n')
        for line in lines:
            print(line.strip())
except FileNotFoundError:
    print("File not found")
""", "File processing"),
        
        # Class definition
        ("""
class Calculator:
    def __init__(self):
        self.result = 0
    
    def add(self, x):
        self.result += x
        return self
    
    def multiply(self, x):
        self.result *= x
        return self

calc = Calculator()
calc.add(5).multiply(3)
print(calc.result)
""", "Class with methods"),
        
        # Graph algorithm (DFS)
        ("""
def dfs(graph, start, visited=None):
    if visited is None:
        visited = set()
    visited.add(start)
    print(start)
    
    for neighbor in graph[start]:
        if neighbor not in visited:
            dfs(graph, neighbor, visited)
    return visited

graph = {'A': ['B', 'C'], 'B': ['D'], 'C': ['E'], 'D': [], 'E': []}
dfs(graph, 'A')
""", "DFS graph traversal"),
        
        # Dynamic programming
        ("""
def fibonacci_dp(n, memo={}):
    if n in memo:
        return memo[n]
    if n <= 1:
        return n
    memo[n] = fibonacci_dp(n-1, memo) + fibonacci_dp(n-2, memo)
    return memo[n]

print([fibonacci_dp(i) for i in range(10)])
""", "Fibonacci with memoization"),
        
        # Invalid syntax
        ("for i in range(10", "Invalid syntax"),
        
        # Empty code
        ("", "Empty code"),
    ]
    
    for code, description in test_cases:
        print(f"\nTest: {description}")
        print("-" * 40)
        result = analyze_code_complexity_universal(code)
        print(f"Time Complexity: {result['time_complexity']}")
        print(f"Space Complexity: {result['space_complexity']}")
        print(f"Optimization Score: {result['optimization_score']}")
        print(f"Is Optimized: {result['is_optimized']}")
        print(f"Explanation: {'; '.join(result['explanation'])}")

if __name__ == "__main__":
    test_universal_analyzer()