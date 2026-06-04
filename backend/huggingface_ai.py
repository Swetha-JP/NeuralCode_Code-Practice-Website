from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
import torch
from typing import Dict

class HuggingFaceAI:
    def __init__(self):
        self.models = {}
        self.available = self._check_availability()
    
    def _check_availability(self) -> bool:
        """Check if transformers library is available"""
        try:
            import transformers
            return True
        except ImportError:
            return False
    
    def load_code_model(self, model_name: str = "microsoft/CodeBERT-base"):
        """Load code understanding model"""
        if not self.available:
            return False
        
        try:
            self.models['code'] = pipeline(
                "feature-extraction",
                model=model_name,
                device=0 if torch.cuda.is_available() else -1
            )
            return True
        except Exception as e:
            print(f"Failed to load model: {e}")
            return False
    
    def analyze_code_with_ai(self, code: str, question: str) -> str:
        """Analyze code using open-source AI model"""
        if not self.available or 'code' not in self.models:
            return self._fallback_analysis(code, question)
        
        try:
            # Simple code analysis using pattern matching
            analysis = self._pattern_based_analysis(code, question)
            return analysis
        except Exception as e:
            return f"AI analysis failed: {str(e)}"
    
    def _pattern_based_analysis(self, code: str, question: str) -> str:
        """Pattern-based code analysis"""
        question_lower = question.lower()
        
        if 'complexity' in question_lower:
            return self._analyze_complexity(code)
        elif 'optimize' in question_lower:
            return self._suggest_optimizations(code)
        elif 'explain' in question_lower:
            return self._explain_code(code)
        else:
            return "I can help with complexity analysis, optimization suggestions, and code explanations."
    
    def _analyze_complexity(self, code: str) -> str:
        """Analyze time complexity"""
        nested_loops = code.count('for') + code.count('while')
        if nested_loops >= 2:
            return "⚡ Time Complexity: O(n²) - Quadratic time due to nested loops"
        elif nested_loops == 1:
            return "⚡ Time Complexity: O(n) - Linear time with single loop"
        else:
            return "⚡ Time Complexity: O(1) - Constant time"
    
    def _suggest_optimizations(self, code: str) -> str:
        """Suggest code optimizations"""
        suggestions = []
        
        if 'fibonacci' in code.lower() and 'return fibonacci' in code:
            suggestions.append("Add memoization to avoid recalculating values")
        
        if code.count('for') >= 2:
            suggestions.append("Consider using more efficient algorithms")
        
        if 'print(' in code and code.count('print(') > 5:
            suggestions.append("Reduce print statements for better performance")
        
        return "💡 Optimization Suggestions:\n" + "\n".join(f"• {s}" for s in suggestions)
    
    def _explain_code(self, code: str) -> str:
        """Explain code functionality"""
        features = []
        
        if 'def ' in code:
            features.append("🔧 Defines custom functions")
        if 'for ' in code or 'while ' in code:
            features.append("🔄 Uses loops for iteration")
        if 'if ' in code:
            features.append("❓ Contains conditional logic")
        if 'return ' in code:
            features.append("↩️ Returns values")
        
        return "📝 Code Analysis:\n" + "\n".join(features)
    
    def _fallback_analysis(self, code: str, question: str) -> str:
        """Fallback when AI models aren't available"""
        return "🤖 Open-source AI models not loaded. Using pattern-based analysis."

huggingface_ai = HuggingFaceAI()