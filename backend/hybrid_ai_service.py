import os
from typing import Dict, List
from openai_service import openai_service
from free_ai_service import free_ai_service

class HybridAIService:
    def __init__(self):
        self.use_openai = True
        self.fallback_count = 0
    
    def analyze_code_with_ai(self, code: str, question: str = None) -> str:
        """Try OpenAI first, fallback to free AI if needed"""
        
        if self.use_openai:
            try:
                response = openai_service.analyze_code_with_ai(code, question)
                
                # Check if response indicates API issues
                if "unavailable" in response.lower() or "error" in response.lower():
                    return self._fallback_to_free_ai(code, question)
                
                return f"🤖 {response}"
                
            except Exception as e:
                error_msg = str(e).lower()
                
                # Check for common API expiration/quota errors
                if any(keyword in error_msg for keyword in [
                    'quota', 'limit', 'expired', 'invalid', 'unauthorized', 
                    'billing', 'usage', 'exceeded'
                ]):
                    return self._fallback_to_free_ai(code, question)
                
                # For other errors, try fallback
                return self._fallback_to_free_ai(code, question)
        
        else:
            return self._fallback_to_free_ai(code, question)
    
    def _fallback_to_free_ai(self, code: str, question: str = None) -> str:
        """Switch to free AI service"""
        self.fallback_count += 1
        
        if self.fallback_count == 1:
            # First time falling back - disable OpenAI for this session
            self.use_openai = False
        
        try:
            response = free_ai_service.analyze_code_with_ai(code, question)
            return f"⚡ {response}"
        except Exception as e:
            return f"🔧 Basic analysis: Code appears to be Python. Try asking specific questions like 'What does this do?' or 'How can I optimize this?'"
    
    def get_optimization_suggestions(self, code: str, complexity_result: Dict) -> Dict:
        """Get optimization suggestions and optimized code with fallback"""
        
        if self.use_openai:
            try:
                return openai_service.get_optimization_suggestions(code, complexity_result)
            except Exception:
                self.use_openai = False
        
        return free_ai_service.get_optimization_suggestions(code, complexity_result)
    
    def explain_complexity(self, code: str, complexity_result: Dict) -> str:
        """Explain complexity with fallback"""
        
        if self.use_openai:
            try:
                return openai_service.explain_complexity(code, complexity_result)
            except Exception:
                self.use_openai = False
        
        return free_ai_service.explain_complexity(code, complexity_result)
    
    def get_status(self) -> Dict[str, any]:
        """Get current AI service status"""
        return {
            "using_openai": self.use_openai,
            "fallback_count": self.fallback_count,
            "service": "OpenAI GPT-4" if self.use_openai else "Free AI"
        }

# Create hybrid AI service instance
hybrid_ai_service = HybridAIService()