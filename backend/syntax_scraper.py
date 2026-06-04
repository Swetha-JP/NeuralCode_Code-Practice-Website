import requests
from bs4 import BeautifulSoup
import json
import re
from typing import Dict, List

class SyntaxScraper:
    def __init__(self):
        self.sources = {
            'python': 'https://docs.python.org/3/library/functions.html',
            'javascript': 'https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects',
            'cpp': 'https://en.cppreference.com/w/cpp/header',
            'java': 'https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/package-summary.html',
            'go': 'https://pkg.go.dev/builtin',
            'rust': 'https://doc.rust-lang.org/std/prelude/index.html'
        }
        
    def scrape_syntax_data(self, language: str) -> Dict:
        """Scrape syntax patterns from official docs"""
        try:
            url = self.sources.get(language)
            if not url:
                return self._fallback_syntax(language)
            
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            if language == 'python':
                return self._parse_python_docs(soup)
            elif language == 'cpp':
                return self._parse_cpp_docs(soup)
            else:
                return self._generic_parse(soup, language)
                
        except Exception:
            return self._fallback_syntax(language)
    
    def _parse_python_docs(self, soup) -> Dict:
        """Parse Python official documentation"""
        functions = []
        for dt in soup.find_all('dt', class_='sig'):
            if dt.find('code'):
                func_name = dt.find('code').get_text().strip()
                functions.append(func_name)
        
        return {
            'functions': functions[:50],  # Limit to avoid overload
            'keywords': ['def', 'class', 'if', 'for', 'while', 'import', 'from', 'return'],
            'headers': ['# Built-in functions', '# Standard library'],
            'common_patterns': ['print()', 'len()', 'range()', 'enumerate()']
        }
    
    def _parse_cpp_docs(self, soup) -> Dict:
        """Parse C++ reference documentation"""
        headers = []
        for link in soup.find_all('a'):
            href = link.get('href', '')
            if 'header/' in href:
                header = link.get_text().strip()
                if header.startswith('<') and header.endswith('>'):
                    headers.append(header)
        
        return {
            'headers': headers[:20],
            'keywords': ['#include', 'using namespace', 'int', 'bool', 'void', 'return'],
            'common_patterns': ['std::', 'cout <<', 'cin >>', 'endl']
        }
    
    def _generic_parse(self, soup, language: str) -> Dict:
        """Generic parsing for other languages"""
        code_blocks = soup.find_all(['code', 'pre'])
        patterns = []
        
        for block in code_blocks[:10]:
            text = block.get_text().strip()
            if len(text) < 100:  # Short snippets only
                patterns.append(text)
        
        return {
            'patterns': patterns,
            'language': language,
            'scraped': True
        }
    
    def _fallback_syntax(self, language: str) -> Dict:
        """Fallback syntax data when scraping fails"""
        fallbacks = {
            'python': {
                'functions': ['print', 'len', 'range', 'enumerate', 'zip', 'map', 'filter'],
                'headers': ['import os', 'import sys', 'import math', 'import random'],
                'patterns': ['def function():', 'for i in range():', 'if condition:']
            },
            'cpp': {
                'headers': ['<iostream>', '<cmath>', '<vector>', '<string>', '<algorithm>'],
                'patterns': ['#include <iostream>', 'using namespace std;', 'int main() {']
            },
            'javascript': {
                'functions': ['console.log', 'parseInt', 'parseFloat', 'Math.max', 'Math.min'],
                'patterns': ['function name() {', 'const variable =', 'let variable =']
            }
        }
        
        return fallbacks.get(language, {'patterns': [], 'language': language})

# Enhanced template generator using scraped data
class SmartTemplateGenerator:
    def __init__(self):
        self.scraper = SyntaxScraper()
        
    def generate_template(self, language: str, algorithm_type: str = 'basic') -> str:
        """Generate smart templates using scraped syntax data"""
        syntax_data = self.scraper.scrape_syntax_data(language)
        
        if language == 'cpp':
            headers = syntax_data.get('headers', ['<iostream>', '<cmath>'])
            return f"""// NeuralCode - Smart C++ Template
{chr(10).join(headers[:3])}
using namespace std;

bool isPrime(int n) {{
    if (n <= 1) return false;
    for (int i = 2; i <= sqrt(n); i++) {{
        if (n % i == 0) return false;
    }}
    return true;
}}

int main() {{
    cout << "Prime numbers: ";
    for (int i = 2; i <= 20; i++) {{
        if (isPrime(i)) cout << i << " ";
    }}
    cout << endl;
    return 0;
}}"""
        
        elif language == 'python':
            functions = syntax_data.get('functions', [])
            return f"""# NeuralCode - Smart Python Template
# Available functions: {', '.join(functions[:5])}

def find_primes(limit):
    primes = []
    for num in range(2, limit + 1):
        is_prime = True
        for i in range(2, int(num ** 0.5) + 1):
            if num % i == 0:
                is_prime = False
                break
        if is_prime:
            primes.append(num)
    return primes

# Execute
result = find_primes(20)
print("Prime numbers:", result)"""
        
        return f"// Smart template for {language}\n// Syntax data loaded from official docs"

# Create instances
syntax_scraper = SyntaxScraper()
template_generator = SmartTemplateGenerator()