import ast
import re
from typing import Dict, List, Any

class ASTCodeAnalyzer:
    def __init__(self):
        self.patterns = {}
    
    def analyze_code_structure(self, code: str) -> Dict[str, Any]:
        """Analyze code using AST for better accuracy"""
        try:
            tree = ast.parse(code)
            analysis = {
                'functions': [],
                'classes': [],
                'loops': [],
                'conditionals': 0,
                'imports': [],
                'variables': [],
                'complexity_score': 0
            }
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    analysis['functions'].append({
                        'name': node.name,
                        'args': len(node.args.args),
                        'line': node.lineno
                    })
                
                elif isinstance(node, ast.ClassDef):
                    analysis['classes'].append(node.name)
                
                elif isinstance(node, (ast.For, ast.While)):
                    analysis['loops'].append({
                        'type': type(node).__name__,
                        'line': node.lineno
                    })
                
                elif isinstance(node, ast.If):
                    analysis['conditionals'] += 1
                
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        analysis['imports'].append(alias.name)
                
                elif isinstance(node, ast.ImportFrom):
                    analysis['imports'].append(f"{node.module}.{node.names[0].name}")
            
            # Calculate complexity score
            analysis['complexity_score'] = (
                len(analysis['loops']) * 2 +
                analysis['conditionals'] +
                len(analysis['functions'])
            )
            
            return analysis
            
        except SyntaxError:
            return {'error': 'Invalid Python syntax'}
    
    def get_smart_suggestions(self, code: str, analysis: Dict) -> List[str]:
        """Generate smarter suggestions based on AST analysis"""
        suggestions = []
        
        # Check for nested loops
        loop_lines = [loop['line'] for loop in analysis.get('loops', [])]
        if len(loop_lines) > 1:
            suggestions.append("🔄 Multiple loops detected - consider vectorization or list comprehensions")
        
        # Check function complexity
        for func in analysis.get('functions', []):
            if func['args'] > 5:
                suggestions.append(f"📝 Function '{func['name']}' has many parameters - consider using a config object")
        
        # Check for missing imports
        if 'math.' in code and 'math' not in str(analysis.get('imports', [])):
            suggestions.append("📦 Add 'import math' at the top")
        
        if not suggestions:
            suggestions.append("✅ Code structure looks good!")
        
        return suggestions

analyzer = ASTCodeAnalyzer()