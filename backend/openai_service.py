import os
from typing import Dict, List
from dotenv import load_dotenv

load_dotenv()

class OpenAIService:
    def __init__(self):
        try:
            import openai
            api_key = os.getenv('OPENAI_API_KEY')
            # Check if it's a valid OpenAI key (not Hugging Face)
            if api_key and api_key.startswith('sk-'):
                self.client = openai.OpenAI(api_key=api_key)
                self.available = True
            else:
                print("OpenAI API key not found or invalid format")
                self.client = None
                self.available = False
        except Exception as e:
            print(f"OpenAI not available: {e}")
            self.client = None
            self.available = False
    
    def analyze_code_with_ai(self, code: str, question: str = None) -> str:
        """Use GPT-4 for intelligent code analysis"""
        
        if not self.available:
            raise Exception("OpenAI service not available")
        
        if question:
            prompt = f"""
You are an expert code analyst. Analyze this Python code and answer the question.

Code:
```python
{code}
```

Question: {question}

Provide a clear, detailed answer with examples if helpful.
"""
        else:
            prompt = f"""
You are an expert code analyst. Analyze this Python code and provide insights.

Code:
```python
{code}
```

Please provide:
1. What the code does
2. Time/space complexity
3. Potential issues or improvements
4. Best practices suggestions

Be concise but thorough.
"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert Python developer and code analyst. Provide clear, actionable insights."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"AI analysis unavailable: {str(e)}"
    
    def get_optimization_suggestions(self, code: str, complexity_result: Dict) -> Dict:
        """Get GPT-4 optimization suggestions and optimized code"""
        
        if not self.available:
            raise Exception("OpenAI service not available")
        
        prompt = f"""
Analyze this Python code and provide optimization:

```python
{code}
```

Current complexity: {complexity_result.get('time_complexity', 'Unknown')}

Provide:
1. 3-5 optimization suggestions as bullet points
2. Optimized version of the code

Format your response as:
SUGGESTIONS:
• suggestion 1
• suggestion 2

OPTIMIZED CODE:
```python
optimized code here
```
"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a performance optimization expert. Provide specific suggestions and optimized code."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,
                temperature=0.2
            )
            
            content = response.choices[0].message.content
            
            # Parse suggestions and optimized code
            suggestions = []
            optimized_code = ""
            
            lines = content.split('\n')
            in_suggestions = False
            in_code = False
            
            for line in lines:
                if 'SUGGESTIONS:' in line.upper():
                    in_suggestions = True
                    in_code = False
                elif 'OPTIMIZED CODE:' in line.upper() or '```python' in line:
                    in_suggestions = False
                    in_code = True
                elif '```' in line and in_code:
                    in_code = False
                elif in_suggestions and line.strip().startswith(('•', '-', '*')):
                    suggestions.append(line.strip('• -*').strip())
                elif in_code and line.strip():
                    optimized_code += line + '\n'
            
            return {
                "suggestions": suggestions[:5] if suggestions else ["Code appears well optimized!"],
                "optimized_code": optimized_code.strip() if optimized_code.strip() else code,
                "complexity": complexity_result
            }
            
        except Exception as e:
            return {
                "suggestions": [f"Optimization analysis unavailable: {str(e)}"],
                "optimized_code": code,
                "complexity": complexity_result
            }
    
    def explain_complexity(self, code: str, complexity_result: Dict) -> str:
        """Get GPT-4 complexity explanation"""
        
        if not self.available:
            raise Exception("OpenAI service not available")
        
        prompt = f"""
Explain the time complexity of this Python code in simple terms:

```python
{code}
```

Detected complexity: {complexity_result.get('time_complexity', 'Unknown')}

Explain why it has this complexity and what it means for performance.
"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a computer science teacher. Explain complexity in simple, understandable terms."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Complexity explanation unavailable: {str(e)}"

# Create OpenAI service instance
openai_service = OpenAIService()