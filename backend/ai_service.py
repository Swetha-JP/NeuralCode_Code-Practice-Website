import openai
import os
from typing import Dict, List
import json

class AIService:
    def __init__(self):
        openai.api_key = os.getenv('OPENAI_API_KEY', 'your-openai-api-key')
        
    def analyze_code_with_ai(self, code: str, question: str = None) -> str:
        """Analyze code and answer questions using AI"""
        
        system_prompt = """You are an expert code analyzer and programming assistant. 
        You can analyze code for complexity, bugs, optimizations, and answer programming questions.
        Provide clear, concise, and helpful responses."""
        
        if question:
            user_prompt = f"""
            Code:
            ```python
            {code}
            ```
            
            Question: {question}
            
            Please analyze the code and answer the question.
            """
        else:
            user_prompt = f"""
            Code:
            ```python
            {code}
            ```
            
            Please analyze this code for:
            1. Time and space complexity
            2. Potential optimizations
            3. Code quality issues
            4. Best practices suggestions
            """
        
        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=1000,
                temperature=0.3
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            return f"AI service error: {str(e)}"
    
    def get_optimization_suggestions(self, code: str, complexity_result: Dict) -> List[str]:
        """Get AI-powered optimization suggestions"""
        
        prompt = f"""
        Code:
        ```python
        {code}
        ```
        
        Current Analysis:
        - Time Complexity: {complexity_result.get('time_complexity', 'Unknown')}
        - Space Complexity: {complexity_result.get('space_complexity', 'Unknown')}
        
        Provide 3-5 specific optimization suggestions for this code.
        Focus on algorithmic improvements and performance enhancements.
        """
        
        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a code optimization expert. Provide specific, actionable optimization suggestions."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )
            
            suggestions = response.choices[0].message.content.strip().split('\n')
            return [s.strip() for s in suggestions if s.strip()]
            
        except Exception as e:
            return [f"AI optimization error: {str(e)}"]

    def explain_complexity(self, code: str, complexity_result: Dict) -> str:
        """Explain complexity analysis in simple terms"""
        
        prompt = f"""
        Code:
        ```python
        {code}
        ```
        
        Analysis Result:
        - Time Complexity: {complexity_result.get('time_complexity', 'Unknown')}
        - Space Complexity: {complexity_result.get('space_complexity', 'Unknown')}
        
        Explain why this code has this complexity in simple terms that a beginner can understand.
        """
        
        try:
            response = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a programming teacher. Explain complex concepts in simple, easy-to-understand terms."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=400,
                temperature=0.3
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            return f"AI explanation error: {str(e)}"

ai_service = AIService()