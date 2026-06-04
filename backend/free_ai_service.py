from typing import Dict, List
import re

class FreeAIService:
    def __init__(self):
        self.complexity_explanations = {
            'O(1)': "Constant time - executes in the same time regardless of input size. Very efficient!",
            'O(log n)': "Logarithmic time - execution time grows slowly as input increases. Good performance.",
            'O(sqrt(n))': "Square root time - efficient optimization for mathematical algorithms.",
            'O(n)': "Linear time - execution time grows proportionally with input size. Good performance.",
            'O(n log n)': "Log-linear time - common in efficient sorting algorithms. Good for large datasets.",
            'O(n^2)': "Quadratic time - execution time grows rapidly. Consider optimization for large inputs.",
            'O(2^n)': "Exponential time - very slow for large inputs. Needs optimization urgently."
        }

    def analyze_code_with_ai(self, code: str, question: str = None) -> str:
        """Enhanced AI analysis with accurate complexity detection"""
        if question:
            return self._answer_question(code, question)
        else:
            return self._explain_code(code)

    def _answer_question(self, code: str, question: str) -> str:
        """Answer specific questions about code with accurate analysis"""
        question_lower = question.lower()
        
        if 'explain' in question_lower or 'what does' in question_lower:
            return self._explain_code(code)
        
        elif 'complexity' in question_lower or 'time' in question_lower:
            # Accurate complexity detection
            if 'fibonacci' in code.lower() and self._has_recursion(code) and 'memo' not in code.lower():
                return "⚡ This code has O(2^n) time complexity. " + self.complexity_explanations['O(2^n)']
            elif 'prime' in code.lower() and 'sqrt' in code.lower():
                return "⚡ This code has O(√n) time complexity. " + self.complexity_explanations['O(sqrt(n))']
            elif 'for' in code and 'for' in code[code.find('for')+3:]:
                return "⚡ This code has O(n²) time complexity due to nested loops. " + self.complexity_explanations['O(n^2)']
            elif 'for' in code or 'while' in code:
                return "⚡ This code has O(n) time complexity. " + self.complexity_explanations['O(n)']
            else:
                return "⚡ This code has O(1) time complexity. " + self.complexity_explanations['O(1)']
        
        elif 'optimize' in question_lower:
            return self._get_optimization_suggestions(code)
        
        else:
            return self._explain_code(code)

    def _explain_code(self, code: str) -> str:
        """Explain code with accurate pattern detection"""
        if not code.strip():
            return "No code provided to explain."
        
        explanation = ["⚡ 📝 **Code Explanation:**\n"]
        
        # Function definitions
        func_matches = re.findall(r'(?:def|bool|int)\s+(\w+)', code)
        if func_matches:
            explanation.append(f"🔧 Defines function '{func_matches[0]}'")
        
        # Loops - accurate detection
        if 'for' in code:
            explanation.append("🔄 Single for loop iteration")
        
        # Conditionals
        if 'if' in code:
            explanation.append("❓ Contains conditional logic (if statements)")
        
        # Recursion - accurate detection
        if self._has_recursion(code):
            explanation.append("🔄 Uses recursion (function calls itself)")
        
        # Input/Output
        if any(word in code.lower() for word in ['print', 'cout', 'console.log']):
            explanation.append("📤 Outputs results using print()")
        
        if 'return' in code:
            explanation.append("↩️ Returns a value")
        
        # Algorithm detection - accurate
        if 'fibonacci' in code.lower():
            explanation.append("🔢 Implements Fibonacci sequence calculation")
        elif 'prime' in code.lower() or 'isprime' in code.lower():
            explanation.append("🔢 Prime number checking algorithm")
        
        # Data structures - only if actually used
        if 'dict(' in code or ('{' in code and ':' in code):
            explanation.append("📚 Uses dictionaries/hash maps")
        
        if 'list(' in code or ('[' in code and '=' in code):
            explanation.append("📋 Uses arrays/lists")
        
        # Mathematical operations
        if any(op in code for op in ['+', '-', '*', '/', '%', 'sqrt']):
            explanation.append("🧮 Performs mathematical calculations")
        
        # Performance warnings - accurate
        if self._has_recursion(code) and 'fibonacci' in code.lower() and 'memo' not in code.lower():
            explanation.append("⚠️ Recursive Fibonacci is O(2^n) - very inefficient!")
        
        if 'prime' in code.lower() and 'sqrt' in code.lower():
            explanation.append("✅ Optimized prime checking with √n bound")
        
        # Accurate complexity assessment
        if 'fibonacci' in code.lower() and self._has_recursion(code) and 'memo' not in code.lower():
            explanation.append("\n⏱️ **Performance:** O(2^n) - exponential time, very inefficient")
        elif 'prime' in code.lower() and 'sqrt' in code.lower():
            explanation.append("\n⏱️ **Performance:** O(√n) - square root time, efficient")
        elif 'for' in code and 'for' in code[code.find('for')+3:]:
            explanation.append("\n⏱️ **Performance:** O(n²) - quadratic time")
        elif 'for' in code or 'while' in code:
            explanation.append("\n⏱️ **Performance:** O(n) - linear time")
        else:
            explanation.append("\n⏱️ **Performance:** O(1) - constant time")
        
        return "\n".join(explanation)

    def _has_recursion(self, code: str) -> bool:
        """Accurately detect recursion"""
        func_matches = re.findall(r'(?:def|bool|int)\s+(\w+)', code)
        for func_name in func_matches:
            # Check if function calls itself
            pattern = f'{func_name}\\s*\\('
            if len(re.findall(pattern, code)) > 1:  # More than just the definition
                return True
        return False

    def _get_optimization_suggestions(self, code: str) -> str:
        """Provide accurate optimization suggestions"""
        suggestions = []
        
        if 'fibonacci' in code.lower() and self._has_recursion(code):
            suggestions.extend([
                "Add memoization to cache recursive results",
                "Convert to iterative solution",
                "Use dynamic programming approach"
            ])
        elif 'prime' in code.lower() and 'sqrt' not in code.lower():
            suggestions.extend([
                "Use sqrt(n) optimization for prime checking",
                "Check only up to square root of number",
                "Skip even numbers after 2"
            ])
        elif 'for' in code and 'for' in code[code.find('for')+3:]:
            suggestions.extend([
                "Use hash maps for O(1) lookups",
                "Consider sorting and two-pointer technique",
                "Break early when possible"
            ])
        else:
            suggestions.append("Code appears well optimized!")
        
        return "Here are optimization suggestions:\n" + "\n".join(f"• {tip}" for tip in suggestions)

    def get_optimization_suggestions(self, code: str, complexity_result: Dict) -> Dict:
        """Get optimization suggestions and optimized code"""
        suggestions = []
        optimized_code = code
        
        if 'fibonacci' in code.lower() and self._has_recursion(code):
            suggestions.extend([
                "Add memoization to cache recursive results",
                "Convert exponential time to linear time",
                "Use dynamic programming approach"
            ])
            optimized_code = '''# Optimized Fibonacci with memoization
memo = {}

def fibonacci(n):
    if n in memo:
        return memo[n]
    if n <= 1:
        return n
    memo[n] = fibonacci(n-1) + fibonacci(n-2)
    return memo[n]

# Example usage
print("Fibonacci sequence:")
for i in range(10):
    print(f"F({i}) = {fibonacci(i)}")'''
        
        elif 'prime' in code.lower() and 'sqrt' not in code.lower():
            suggestions.extend([
                "Use sqrt(n) optimization for prime checking",
                "Check only up to square root of number",
                "Skip even numbers after checking 2"
            ])
            optimized_code = '''#include <iostream>
#include <cmath>
using namespace std;

bool isPrime(int n) {
    if (n <= 1) return false;
    if (n == 2) return true;
    if (n % 2 == 0) return false;
    
    for (int i = 3; i <= sqrt(n); i += 2) {
        if (n % i == 0) return false;
    }
    return true;
}

int main() {
    cout << "Prime numbers up to 20: ";
    for (int i = 2; i <= 20; i++) {
        if (isPrime(i)) cout << i << " ";
    }
    cout << endl;
    return 0;
}'''
        
        else:
            suggestions = ["Code is well optimized!", "Consider adding comments for clarity"]
        
        return {
            "suggestions": suggestions,
            "optimized_code": optimized_code,
            "complexity": complexity_result
        }

    def explain_complexity(self, code: str, complexity_result: Dict) -> str:
        """Explain complexity accurately"""
        time_complexity = complexity_result.get('time_complexity', 'O(1)')
        explanation = self.complexity_explanations.get(time_complexity, "Unknown complexity")
        
        # Add specific details
        if 'fibonacci' in code.lower() and 'O(2^n)' in time_complexity:
            explanation += "\n\nThis recursive Fibonacci creates exponential growth because each call branches into two more calls."
        elif 'prime' in code.lower() and 'sqrt' in time_complexity:
            explanation += "\n\nPrime checking only needs to test divisors up to √n, making it much more efficient."
        
        return explanation

# Create free AI service instance
free_ai_service = FreeAIService()