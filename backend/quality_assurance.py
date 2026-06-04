from typing import Dict, List, Tuple
import json
import time

class QualityAssurance:
    def __init__(self):
        self.test_cases = {
            'fibonacci_recursive': {
                'code': '''def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

for i in range(10):
    print(f"F({i}) = {fibonacci(i)}")''',
                'expected': {
                    'time_complexity': 'O(2^n)',
                    'space_complexity': 'O(n)',
                    'algorithms': ['fibonacci_recursive'],
                    'optimization_score': lambda x: x < 50
                }
            },
            'fibonacci_memoized': {
                'code': '''memo = {}
def fibonacci(n):
    if n in memo:
        return memo[n]
    if n <= 1:
        return n
    memo[n] = fibonacci(n-1) + fibonacci(n-2)
    return memo[n]

for i in range(10):
    print(f"F({i}) = {fibonacci(i)}")''',
                'expected': {
                    'time_complexity': 'O(n)',
                    'space_complexity': 'O(n)',
                    'algorithms': ['fibonacci_memoized'],
                    'optimization_score': lambda x: x >= 80
                }
            },
            'prime_sqrt': {
                'code': '''#include <iostream>
#include <cmath>
using namespace std;

bool isPrime(int n) {
    if (n <= 1) return false;
    for (int i = 2; i <= sqrt(n); i++) {
        if (n % i == 0) return false;
    }
    return true;
}

int main() {
    for (int i = 2; i <= 20; i++) {
        if (isPrime(i)) cout << i << " ";
    }
    return 0;
}''',
                'expected': {
                    'time_complexity': 'O(sqrt(n))',
                    'space_complexity': 'O(1)',
                    'algorithms': ['prime_sqrt_optimized'],
                    'optimization_score': lambda x: x >= 80
                }
            },
            'nested_loops': {
                'code': '''for i in range(n):
    for j in range(n):
        print(i, j)''',
                'expected': {
                    'time_complexity': 'O(n^2)',
                    'space_complexity': 'O(1)',
                    'optimization_score': lambda x: x < 70
                }
            }
        }
        
        self.accuracy_threshold = 98.0
        self.test_results = []
    
    def run_comprehensive_tests(self) -> Dict:
        """Run all test cases and validate 98% accuracy"""
        from accuracy_validator import validated_analyzer
        
        total_tests = 0
        passed_tests = 0
        failed_tests = []
        
        for test_name, test_data in self.test_cases.items():
            total_tests += 1
            
            # Run analysis
            start_time = time.time()
            result = validated_analyzer.analyze_with_validation(
                test_data['code'], 
                'cpp' if 'iostream' in test_data['code'] else 'python'
            )
            execution_time = time.time() - start_time
            
            # Validate results
            test_passed = self._validate_test_result(test_name, result, test_data['expected'])
            
            if test_passed:
                passed_tests += 1
            else:
                failed_tests.append({
                    'test_name': test_name,
                    'expected': test_data['expected'],
                    'actual': result,
                    'execution_time': execution_time
                })
            
            self.test_results.append({
                'test_name': test_name,
                'passed': test_passed,
                'confidence': result.get('validation', {}).get('confidence', 0),
                'execution_time': execution_time
            })
        
        accuracy_percentage = (passed_tests / total_tests) * 100
        
        return {
            'accuracy_percentage': accuracy_percentage,
            'total_tests': total_tests,
            'passed_tests': passed_tests,
            'failed_tests': failed_tests,
            'meets_threshold': accuracy_percentage >= self.accuracy_threshold,
            'average_confidence': sum(r['confidence'] for r in self.test_results) / len(self.test_results),
            'average_execution_time': sum(r['execution_time'] for r in self.test_results) / len(self.test_results)
        }
    
    def _validate_test_result(self, test_name: str, actual: Dict, expected: Dict) -> bool:
        """Validate individual test result"""
        
        # Check time complexity
        if expected.get('time_complexity') and actual.get('time_complexity') != expected['time_complexity']:
            return False
        
        # Check space complexity
        if expected.get('space_complexity') and actual.get('space_complexity') != expected['space_complexity']:
            return False
        
        # Check algorithms
        if expected.get('algorithms'):
            actual_algorithms = actual.get('algorithms', [])
            for expected_alg in expected['algorithms']:
                if not any(expected_alg in alg for alg in actual_algorithms):
                    return False
        
        # Check optimization score
        if expected.get('optimization_score'):
            actual_score = actual.get('optimization_score', 0)
            if callable(expected['optimization_score']):
                if not expected['optimization_score'](actual_score):
                    return False
            else:
                if actual_score != expected['optimization_score']:
                    return False
        
        # Check validation confidence
        validation = actual.get('validation', {})
        if validation.get('confidence', 0) < 95.0:
            return False
        
        return True
    
    def generate_accuracy_report(self) -> str:
        """Generate detailed accuracy report"""
        test_results = self.run_comprehensive_tests()
        
        report = f"""
🎯 **NeuralCode Accuracy Report**
================================

📊 **Overall Performance:**
- Accuracy: {test_results['accuracy_percentage']:.1f}%
- Target: {self.accuracy_threshold}%
- Status: {'✅ PASSED' if test_results['meets_threshold'] else '❌ FAILED'}

📈 **Test Statistics:**
- Total Tests: {test_results['total_tests']}
- Passed: {test_results['passed_tests']}
- Failed: {len(test_results['failed_tests'])}
- Average Confidence: {test_results['average_confidence']:.1f}%
- Average Execution Time: {test_results['average_execution_time']:.3f}s

🔍 **Individual Test Results:**
"""
        
        for result in self.test_results:
            status = "✅ PASS" if result['passed'] else "❌ FAIL"
            report += f"- {result['test_name']}: {status} (Confidence: {result['confidence']:.1f}%)\n"
        
        if test_results['failed_tests']:
            report += "\n❌ **Failed Tests Details:**\n"
            for failed in test_results['failed_tests']:
                report += f"\n🔴 {failed['test_name']}:\n"
                report += f"  Expected: {failed['expected']}\n"
                report += f"  Actual: {failed['actual'].get('time_complexity', 'Unknown')}\n"
        
        return report

# Create QA instance
qa_system = QualityAssurance()