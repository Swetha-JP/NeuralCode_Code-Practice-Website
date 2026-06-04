import docker
import tempfile
import os
import asyncio
import time
from typing import Dict, Any

class DockerExecutor:
    def __init__(self):
        try:
            import warnings
            warnings.filterwarnings("ignore", category=UserWarning, module="docker.credentials.store")
            
            self.client = docker.from_env()
            # Test Docker connection
            self.client.ping()
            
            # Test simple execution
            test_result = self.client.containers.run(
                'python:3.9-slim',
                'python -c "print(\'test\')"',
                remove=True
            )
            
            self.available = True
            print("Docker is available and working")
        except Exception as e:
            print(f"Docker not available: {e}")
            self.client = None
            self.available = False
    
    def execute_interactive(self, code: str, language: str) -> Dict[str, Any]:
        """Execute code using Docker"""
        if not self.available or not self.client:
            return {
                'success': False,
                'output': 'Docker not available. Please ensure Docker Desktop is running.',
                'error': 'Docker unavailable',
                'interactive': False
            }
        
        containers = {
            'python': 'python:3.9-slim',
            'javascript': 'node:16-slim',
            'java': 'openjdk:11-slim',
            'cpp': 'gcc:latest',
            'c': 'gcc:latest',
            'go': 'golang:alpine'
        }
        
        if language not in containers:
            return {
                'success': False,
                'output': f'{language} not supported in Docker',
                'error': 'Unsupported language',
                'interactive': False
            }
        
        try:
            return self._execute_code_in_docker(code, language, containers[language])
        except Exception as e:
            return {
                'success': False,
                'output': '',
                'error': f'Docker execution failed: {str(e)}',
                'interactive': False
            }
    
    def _check_interactive_code(self, code: str, language: str) -> bool:
        """Check if code requires user input"""
        interactive_patterns = {
            'cpp': ['cin >>', 'getline(', 'scanf('],
            'c': ['scanf(', 'getchar(', 'gets('],
            'python': ['input(', 'raw_input('],
            'java': ['Scanner', '.nextInt(', '.nextLine(', '.next('],
            'javascript': ['prompt(', 'readline(']
        }
        
        patterns = interactive_patterns.get(language, [])
        return any(pattern in code for pattern in patterns)
    
    def _execute_code_in_docker(self, code: str, language: str, image: str) -> Dict[str, Any]:
        """Execute code in Docker container"""
        try:
            # Create temp directory
            with tempfile.TemporaryDirectory() as temp_dir:
                # Write code to file
                filename = self._get_filename(language)
                file_path = os.path.join(temp_dir, filename)
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(code)
                
                # Get execution command
                command = self._get_command(language, filename)
                
                # Run container
                try:
                    result = self.client.containers.run(
                        image,
                        f'sh -c "{command}"',
                        volumes={temp_dir: {'bind': '/app', 'mode': 'rw'}},
                        working_dir='/app',
                        mem_limit='256m',
                        remove=True,
                        stdout=True,
                        stderr=True
                    )
                    
                    output = result.decode('utf-8', errors='replace')
                    return {
                        'success': True,
                        'output': output,
                        'error': '',
                        'interactive': False
                    }
                    
                except docker.errors.ContainerError as e:
                    stderr = e.stderr.decode('utf-8', errors='replace') if e.stderr else ''
                    return {
                        'success': False,
                        'output': stderr,
                        'error': 'Execution error',
                        'interactive': False
                    }
                    
        except Exception as e:
            return {
                'success': False,
                'output': '',
                'error': f'Docker execution failed: {str(e)}',
                'interactive': False
            }
    
    def _get_filename(self, language: str) -> str:
        filenames = {
            'python': 'code.py',
            'javascript': 'code.js', 
            'java': 'Code.java',
            'cpp': 'code.cpp',
            'c': 'code.c',
            'go': 'code.go'
        }
        return filenames.get(language, 'code.txt')
    
    def _get_command(self, language: str, filename: str) -> str:
        commands = {
            'python': f'python {filename}',
            'javascript': f'node {filename}',
            'java': f'javac {filename} && java Code',
            'cpp': f'g++ -o code {filename} && ./code',
            'c': f'gcc -o code {filename} && ./code',
            'go': f'go run {filename}'
        }
        return commands.get(language, f'cat {filename}')

docker_executor = DockerExecutor()