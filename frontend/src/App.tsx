import { useState, useEffect } from 'react';
import { Toaster } from 'react-hot-toast';
import CodeEditor from './components/CodeEditor';
import ComplexityVisualization from './components/ComplexityVisualization';
import AIChat from './components/AIChat';
import AuthModal from './components/AuthModal';
import DebugPanel from './components/DebugPanel';
import { codeAPI, authAPI } from './services/api';
import { Play, BarChart3, User, LogOut, Code2, Zap, Brain, Sparkles, Terminal, Activity, Bug } from 'lucide-react';
import toast from 'react-hot-toast';

interface User {
  id: string;
  email: string;
  username: string;
}

interface ExecutionResult {
  output: string;
  error: string;
  status: string;
  complexity: any;
  execution_time: number;
}

function App() {
  const [code, setCode] = useState(`# Welcome to NeuralCode!
# Write your Python code here and see real-time analysis

def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

# Try running this code and see the complexity analysis
print("Fibonacci sequence:")
for i in range(10):
    print(f"F({i}) = {fibonacci(i)}")
`);
  
  const [output, setOutput] = useState<string[]>([]);
  const [isRunning, setIsRunning] = useState(false);
  const [complexity, setComplexity] = useState<any>(null);
  const [user, setUser] = useState<User | null>(null);
  const [showAuthModal, setShowAuthModal] = useState(false);
  const [activeTab, setActiveTab] = useState<'editor' | 'analysis' | 'ai' | 'debug'>('editor');
  const [optimizationSuggestions, setOptimizationSuggestions] = useState<string[]>([]);
  const [optimizedCode, setOptimizedCode] = useState<string>('');
  const [isOptimizing, setIsOptimizing] = useState(false);
  const [selectedLanguage, setSelectedLanguage] = useState<string>('python');
  const [userInput, setUserInput] = useState<string>('');
  
  const codeTemplates = {
    python: `# Welcome to NeuralCode!
# Write your Python code here and see real-time analysis

def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

# Try running this code and see the complexity analysis
print("Fibonacci sequence:")
for i in range(10):
    print(f"F({i}) = {fibonacci(i)}")`,
    javascript: `// Welcome to NeuralCode!
// Write your JavaScript code here

function fibonacci(n) {
    if (n <= 1) return n;
    return fibonacci(n - 1) + fibonacci(n - 2);
}

// Try running this code
console.log("Fibonacci sequence:");
for (let i = 0; i < 10; i++) {
    console.log(\`F(\${i}) = \${fibonacci(i)}\`);
}`,
    typescript: `// Welcome to NeuralCode!
// Write your TypeScript code here

function fibonacci(n: number): number {
    if (n <= 1) return n;
    return fibonacci(n - 1) + fibonacci(n - 2);
}

// Try running this code
console.log("Fibonacci sequence:");
for (let i: number = 0; i < 10; i++) {
    console.log(\`F(\${i}) = \${fibonacci(i)}\`);
}`,
    java: `// Welcome to NeuralCode!
// Write your Java code here

public class Main {
    public static int fibonacci(int n) {
        if (n <= 1) return n;
        return fibonacci(n - 1) + fibonacci(n - 2);
    }
    
    public static void main(String[] args) {
        System.out.println("Fibonacci sequence:");
        for (int i = 0; i < 10; i++) {
            System.out.println("F(" + i + ") = " + fibonacci(i));
        }
    }
}`,
    cpp: `// Welcome to NeuralCode!
// Write your C++ code here

#include <iostream>
#include <cmath>
using namespace std;

bool isPrime(int n) {
    if (n <= 1) return false;
    for (int i = 2; i <= sqrt(n); i++) {
        if (n % i == 0)
            return false;
    }
    return true;
}

int main() {
    cout << "Prime numbers up to 20:" << endl;
    for (int i = 2; i <= 20; i++) {
        if (isPrime(i)) {
            cout << i << " ";
        }
    }
    cout << endl;
    return 0;
}`,
    csharp: `// Welcome to NeuralCode!
// Write your C# code here

using System;

class Program {
    static int Fibonacci(int n) {
        if (n <= 1) return n;
        return Fibonacci(n - 1) + Fibonacci(n - 2);
    }
    
    static void Main() {
        Console.WriteLine("Fibonacci sequence:");
        for (int i = 0; i < 10; i++) {
            Console.WriteLine(\$"F({i}) = {Fibonacci(i)}\");
        }
    }
}`,
    go: `// Welcome to NeuralCode!
// Write your Go code here

package main

import "fmt"

func fibonacci(n int) int {
    if n <= 1 {
        return n
    }
    return fibonacci(n-1) + fibonacci(n-2)
}

func main() {
    fmt.Println("Fibonacci sequence:")
    for i := 0; i < 10; i++ {
        fmt.Printf("F(%d) = %d\\n", i, fibonacci(i))
    }
}`,
    rust: `// Welcome to NeuralCode!
// Write your Rust code here

fn fibonacci(n: u32) -> u32 {
    if n <= 1 {
        return n;
    }
    fibonacci(n - 1) + fibonacci(n - 2)
}

fn main() {
    println!("Fibonacci sequence:");
    for i in 0..10 {
        println!("F({}) = {}", i, fibonacci(i));
    }
}`,
    php: `<?php
// Welcome to NeuralCode!
// Write your PHP code here

function fibonacci($n) {
    if ($n <= 1) return $n;
    return fibonacci($n - 1) + fibonacci($n - 2);
}

echo "Fibonacci sequence:\\n";
for ($i = 0; $i < 10; $i++) {
    echo "F($i) = " . fibonacci($i) . "\\n";
}
?>`,
    ruby: `# Welcome to NeuralCode!
# Write your Ruby code here

def fibonacci(n)
    return n if n <= 1
    fibonacci(n - 1) + fibonacci(n - 2)
end

puts "Fibonacci sequence:"
(0...10).each do |i|
    puts "F(#{i}) = #{fibonacci(i)}"
end`
  };

  const testConnection = async () => {
    try {
      const response = await fetch('http://localhost:8000/health');
      if (response.ok) {
        toast.success('Backend connection successful!');
      } else {
        toast.error('Backend server error');
      }
    } catch (error: any) {
      console.error('Connection test failed:', error);
      toast.error('Cannot connect to backend server on port 8000');
    }
  };

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (token) {
      fetchUserProfile();
    }
  }, []);

  const fetchUserProfile = async () => {
    try {
      const response = await authAPI.getProfile();
      setUser(response.data);
    } catch (error) {
      localStorage.removeItem('token');
    }
  };

  const handleLogin = (userData: User) => {
    setUser(userData);
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    setUser(null);
    toast.success('Logged out successfully');
  };

  const handleRunCode = async () => {
    console.log('Run Code clicked, user:', user);
    
    if (!user) {
      setShowAuthModal(true);
      return;
    }

    // Multi-language execution now supported

    setIsRunning(true);
    setOutput(['Executing code...']);

    // Scroll to output section
    setTimeout(() => {
      const outputElement = document.querySelector('.output-panel');
      if (outputElement) {
        outputElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    }, 100);

    try {
      console.log('Sending request to backend...');
      
      const response = await codeAPI.execute({
        code,
        language: selectedLanguage,
        input: userInput
      });

      console.log('Backend response:', response);
      const result: ExecutionResult = response.data;
      
      if (result.output) {
        setOutput(result.output.split('\n').filter(line => line.trim()));
      }
      
      if (result.error) {
        setOutput(prev => [...prev, `Error: ${result.error}`]);
      }

      if (result.complexity) {
        setComplexity(result.complexity);
      }

      toast.success(`Code executed in ${result.execution_time}ms`);
    } catch (error: any) {
      console.error('Execution error:', error);
      
      if (error.code === 'ERR_NETWORK') {
        setOutput(['❌ Cannot connect to backend server']);
        toast.error('Backend server not responding');
      } else if (error.response) {
        setOutput([`❌ Server error: ${error.response.data?.detail || error.response.status}`]);
        toast.error('Server error occurred');
      } else {
        setOutput([`❌ Execution failed: ${error.message}`]);
        toast.error('Execution failed');
      }
    } finally {
      setIsRunning(false);
    }
  };

  const handleAnalyzeCode = async () => {
    if (!user) {
      setShowAuthModal(true);
      return;
    }

    try {
      const response = await codeAPI.analyze(code, selectedLanguage);
      setComplexity(response.data.complexity);
      setActiveTab('analysis');
      
      // Scroll to analysis section
      setTimeout(() => {
        const analysisElement = document.getElementById('analysis-section');
        if (analysisElement) {
          analysisElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
      }, 200);
      
      toast.success('Code analysis completed');
    } catch (error) {
      toast.error('Analysis failed');
    }
  };

  const handleOptimize = async () => {
    if (!user) {
      setShowAuthModal(true);
      return;
    }

    setIsOptimizing(true);
    try {
      const response = await codeAPI.optimize(code, complexity);
      console.log('Optimization response:', response.data);
      setOptimizationSuggestions(response.data.suggestions || []);
      setOptimizedCode(response.data.optimized_code || '');
      
      // Scroll to optimization section
      setTimeout(() => {
        const optimizationElement = document.querySelector('[style*="linear-gradient(135deg, rgba(245, 158, 11, 0.2)"]');
        if (optimizationElement) {
          optimizationElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
      }, 100);
      
      toast.success('Optimization suggestions generated');
    } catch (error) {
      console.error('Optimization error:', error);
      toast.error('Failed to get optimization suggestions');
    } finally {
      setIsOptimizing(false);
    }
  };

  return (
    <div style={{ minHeight: '100vh', background: 'linear-gradient(135deg, #0f172a 0%, #581c87 50%, #0f172a 100%)' }}>
      <Toaster position="top-right" />
      
      {/* Header */}
      <div className="header">
        <div className="logo">
          <div className="logo-icon">
            <Code2 size={24} />
          </div>
          <div>
            <div className="logo-text">NeuralCode</div>
            <div style={{ fontSize: '12px', color: '#c084fc', display: 'flex', alignItems: 'center', gap: '5px' }}>
              <Sparkles size={12} />
              AI-Powered Development
            </div>
          </div>
        </div>
        
        <div className="flex items-center gap-4">
          {user ? (
            <div className="flex items-center gap-4">
              <div style={{ 
                display: 'flex', 
                alignItems: 'center', 
                gap: '10px', 
                background: 'rgba(255,255,255,0.1)', 
                padding: '10px 20px', 
                borderRadius: '25px',
                border: '1px solid rgba(255,255,255,0.2)'
              }}>
                <div style={{
                  width: '32px',
                  height: '32px',
                  background: 'linear-gradient(135deg, #22c55e, #3b82f6)',
                  borderRadius: '50%',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: 'white',
                  fontWeight: 'bold'
                }}>
                  {user.username[0].toUpperCase()}
                </div>
                <span style={{ color: 'white', fontWeight: '500' }}>{user.username}</span>
              </div>
              <button
                onClick={handleLogout}
                className="btn"
                style={{ 
                  background: 'rgba(239, 68, 68, 0.2)', 
                  color: '#fca5a5',
                  border: '1px solid rgba(239, 68, 68, 0.3)'
                }}
              >
                <LogOut size={16} />
                Logout
              </button>
            </div>
          ) : (
            <button
              onClick={() => setShowAuthModal(true)}
              className="btn btn-primary"
            >
              <User size={18} />
              Get Started
            </button>
          )}
        </div>
      </div>

      <div className="container">
        {/* Action Bar */}
        <div className="card">
          <div className="flex justify-between items-center">
            <div className="flex items-center gap-4">
              <button
                onClick={handleRunCode}
                disabled={isRunning || !user}
                className={`btn btn-success ${(isRunning || !user) ? 'disabled' : ''}`}
              >
                <Play size={18} />
                {isRunning ? 'Executing...' : 'Run Code'}
              </button>
              
              <button
                onClick={handleAnalyzeCode}
                disabled={!user}
                className={`btn btn-info ${!user ? 'disabled' : ''}`}
              >
                <Activity size={18} />
                Analyze
              </button>

              <button
                onClick={handleOptimize}
                disabled={!user || isOptimizing}
                className={`btn btn-warning ${(!user || isOptimizing) ? 'disabled' : ''}`}
              >
                <Zap size={18} />
                {isOptimizing ? 'Optimizing...' : 'Optimize'}
              </button>
              
              <button
                onClick={testConnection}
                className="btn"
                style={{ 
                  background: 'rgba(59, 130, 246, 0.2)', 
                  color: '#60a5fa',
                  border: '1px solid rgba(59, 130, 246, 0.3)'
                }}
              >
                🔗 Test API
              </button>
            </div>

            <div className="tabs">
              <button
                onClick={() => setActiveTab('editor')}
                className={`tab ${activeTab === 'editor' ? 'active' : ''}`}
              >
                <Terminal size={16} />
                Editor
              </button>
              <button
                onClick={() => setActiveTab('analysis')}
                className={`tab ${activeTab === 'analysis' ? 'active' : ''}`}
              >
                <BarChart3 size={16} />
                Analysis
              </button>
              <button
                onClick={() => setActiveTab('debug')}
                className={`tab ${activeTab === 'debug' ? 'active' : ''}`}
              >
                <Bug size={16} />
                Debug
              </button>
              <button
                onClick={() => setActiveTab('ai')}
                className={`tab ${activeTab === 'ai' ? 'active' : ''}`}
              >
                <Brain size={16} />
                AI Chat
              </button>
            </div>
          </div>
        </div>

        {/* Main Content */}
        <div className="grid grid-cols-1 gap-6">
          {/* Single Panel - Code Editor */}
          <div className="col-span-1">
            <div className="card">
              <div className="flex justify-between items-center mb-6">
                <div className="flex items-center gap-3">
                  <div style={{
                    width: '40px',
                    height: '40px',
                    background: 'linear-gradient(135deg, #22c55e, #3b82f6)',
                    borderRadius: '12px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center'
                  }}>
                    <Code2 size={20} color="white" />
                  </div>
                  <h2 className="text-xl font-bold">Neural Editor</h2>
                </div>
                
                <select
                  value={selectedLanguage}
                  onChange={(e) => {
                    const newLang = e.target.value;
                    setSelectedLanguage(newLang);
                    setCode(codeTemplates[newLang as keyof typeof codeTemplates]);
                  }}
                  style={{
                    background: 'linear-gradient(135deg, rgba(59, 130, 246, 0.3), rgba(139, 92, 246, 0.3))',
                    border: '1px solid rgba(59, 130, 246, 0.5)',
                    borderRadius: '8px',
                    padding: '8px 12px',
                    color: '#e2e8f0',
                    fontSize: '14px',
                    fontWeight: '500',
                    cursor: 'pointer',
                    outline: 'none'
                  }}
                >
                  <option value="python" style={{ background: '#1e293b', color: '#f1f5f9' }}>🐍 Python</option>
                  <option value="javascript" style={{ background: '#1e293b', color: '#f1f5f9' }}>🟨 JavaScript</option>
                  <option value="typescript" style={{ background: '#1e293b', color: '#f1f5f9' }}>🔷 TypeScript</option>
                  <option value="java" style={{ background: '#1e293b', color: '#f1f5f9' }}>☕ Java</option>
                  <option value="cpp" style={{ background: '#1e293b', color: '#f1f5f9' }}>⚡ C++</option>
                  <option value="csharp" style={{ background: '#1e293b', color: '#f1f5f9' }}>🔵 C#</option>
                  <option value="go" style={{ background: '#1e293b', color: '#f1f5f9' }}>🐹 Go</option>
                  <option value="rust" style={{ background: '#1e293b', color: '#f1f5f9' }}>🦀 Rust</option>
                  <option value="php" style={{ background: '#1e293b', color: '#f1f5f9' }}>🐘 PHP</option>
                  <option value="ruby" style={{ background: '#1e293b', color: '#f1f5f9' }}>💎 Ruby</option>
                </select>
              </div>
              
              <div className="editor-container">
                <CodeEditor
                  value={code}
                  onChange={(value) => setCode(value || '')}
                  language={selectedLanguage}
                  height="400px"
                />
              </div>
              
              {/* Input Field for Interactive Programs */}
              <div className="mt-4">
                <div className="flex items-center gap-3 mb-2">
                  <div style={{
                    width: '24px',
                    height: '24px',
                    background: 'linear-gradient(135deg, #10b981, #059669)',
                    borderRadius: '6px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center'
                  }}>
                    <Terminal size={12} color="white" />
                  </div>
                  <h4 className="text-sm font-bold">Program Input</h4>
                </div>
                <textarea
                  value={userInput}
                  onChange={(e) => setUserInput(e.target.value)}
                  placeholder="Enter input for your program (one value per line)..."
                  style={{
                    width: '100%',
                    minHeight: '80px',
                    background: 'rgba(0, 0, 0, 0.3)',
                    border: '1px solid rgba(255, 255, 255, 0.2)',
                    borderRadius: '8px',
                    padding: '12px',
                    color: '#e2e8f0',
                    fontSize: '14px',
                    fontFamily: 'Monaco, Consolas, "Courier New", monospace',
                    resize: 'vertical',
                    outline: 'none'
                  }}
                />
              </div>
              
              {/* Output Panel */}
              <div className="mt-6 console-output-section">
                <div className="flex items-center gap-3 mb-4">
                  <div style={{
                    width: '32px',
                    height: '32px',
                    background: 'linear-gradient(135deg, #8b5cf6, #ec4899)',
                    borderRadius: '8px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center'
                  }}>
                    <Terminal size={16} color="white" />
                  </div>
                  <h3 className="text-lg font-bold">Console Output</h3>
                </div>
                <div style={{
                  background: 'rgba(0, 0, 0, 0.4)',
                  border: '1px solid rgba(255, 255, 255, 0.1)',
                  borderRadius: '12px',
                  padding: '16px',
                  minHeight: '120px',
                  maxHeight: '200px',
                  overflowY: 'auto',
                  fontFamily: 'Monaco, Consolas, "Courier New", monospace',
                  fontSize: '14px',
                  lineHeight: '1.5',
                  position: 'relative',
                  zIndex: 1
                }}>
                  {output.length > 0 ? (
                    output.map((line, index) => (
                      <div key={index} style={{
                        marginBottom: '4px',
                        color: '#e2e8f0',
                        wordBreak: 'break-word'
                      }}>
                        <span style={{ color: '#059669', marginRight: '8px' }}>❯</span>{line}
                      </div>
                    ))
                  ) : (
                    <div style={{ 
                      color: '#6b7280', 
                      display: 'flex', 
                      alignItems: 'center', 
                      justifyContent: 'center', 
                      height: '100px',
                      flexDirection: 'column',
                      gap: '10px'
                    }}>
                      <Terminal size={24} style={{ opacity: 0.5 }} />
                      <div>{user ? 'Ready for execution...' : 'Please login to run code'}</div>
                      {!user && <div style={{ fontSize: '12px', color: '#9ca3af' }}>Click "Start Your Journey" to begin</div>}
                    </div>
                  )}
                </div>
              </div>

              {/* Analysis Results */}
              {complexity && (
                <div className="mt-6">
                  <ComplexityVisualization complexity={complexity} />
                </div>
              )}

              {/* Neural Features */}
              {(
                <div className="mt-6">
                  <div className="flex items-center gap-3 mb-6">
                    <div style={{
                      width: '40px',
                      height: '40px',
                      background: 'linear-gradient(135deg, #8b5cf6, #ec4899)',
                      borderRadius: '12px',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center'
                    }}>
                      <Sparkles size={20} color="white" />
                    </div>
                    <h3 className="text-xl font-bold">Neural Features</h3>
                  </div>
                  <div className="space-y-6">
                    <div 
                      className="feature-card cursor-pointer hover:scale-105 transition-transform duration-200"
                      onClick={() => {
                        handleRunCode();
                        setTimeout(() => {
                          const outputElement = document.querySelector('.console-output-section');
                          if (outputElement) {
                            outputElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
                          }
                        }, 500);
                      }}
                    >
                      <div className="flex items-start gap-4">
                        <div className="feature-icon">
                          <Play size={20} />
                        </div>
                        <div>
                          <h4 className="font-bold text-lg mb-2" style={{ color: '#dcfce7' }}>Lightning Execution</h4>
                          <p style={{ fontSize: '14px', color: 'rgba(220, 252, 231, 0.8)' }}>Execute code in 10+ languages with real-time feedback and instant results</p>
                        </div>
                      </div>
                    </div>
                    
                    <div 
                      className="feature-card cursor-pointer hover:scale-105 transition-transform duration-200" 
                      style={{
                        background: 'linear-gradient(135deg, rgba(59, 130, 246, 0.2), rgba(6, 182, 212, 0.2))',
                        borderColor: 'rgba(59, 130, 246, 0.3)'
                      }}
                      onClick={() => {
                        handleAnalyzeCode();
                        setTimeout(() => {
                          const analysisElement = document.querySelector('.complexity-visualization');
                          if (analysisElement) {
                            analysisElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
                          }
                        }, 500);
                      }}
                    >
                      <div className="flex items-start gap-4">
                        <div className="feature-icon" style={{ background: 'linear-gradient(135deg, #3b82f6, #06b6d4)' }}>
                          <Activity size={20} />
                        </div>
                        <div>
                          <h4 className="font-bold text-lg mb-2" style={{ color: '#dbeafe' }}>Smart Analysis</h4>
                          <p style={{ fontSize: '14px', color: 'rgba(219, 234, 254, 0.8)' }}>Advanced complexity analysis with beautiful visualizations</p>
                        </div>
                      </div>
                    </div>
                    
                    <div 
                      className="feature-card cursor-pointer hover:scale-105 transition-transform duration-200" 
                      style={{
                        background: 'linear-gradient(135deg, rgba(239, 68, 68, 0.2), rgba(220, 38, 38, 0.2))',
                        borderColor: 'rgba(239, 68, 68, 0.3)'
                      }}
                      onClick={() => setActiveTab('debug')}
                    >
                      <div className="flex items-start gap-4">
                        <div className="feature-icon" style={{ background: 'linear-gradient(135deg, #ef4444, #dc2626)' }}>
                          <Bug size={20} />
                        </div>
                        <div>
                          <h4 className="font-bold text-lg mb-2" style={{ color: '#fecaca' }}>Smart Debugger</h4>
                          <p style={{ fontSize: '14px', color: 'rgba(254, 202, 202, 0.8)' }}>Step-by-step debugging with breakpoints and variable inspection</p>
                        </div>
                      </div>
                    </div>
                    
                    <div 
                      className="feature-card cursor-pointer hover:scale-105 transition-transform duration-200" 
                      style={{
                        background: 'linear-gradient(135deg, rgba(139, 92, 246, 0.2), rgba(236, 72, 153, 0.2))',
                        borderColor: 'rgba(139, 92, 246, 0.3)'
                      }}
                      onClick={() => {
                        const aiChatElement = document.querySelector('.ai-chat-section');
                        if (aiChatElement) {
                          aiChatElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
                        }
                      }}
                    >
                      <div className="flex items-start gap-4">
                        <div className="feature-icon" style={{ background: 'linear-gradient(135deg, #8b5cf6, #ec4899)' }}>
                          <Brain size={20} />
                        </div>
                        <div>
                          <h4 className="font-bold text-lg mb-2" style={{ color: '#e9d5ff' }}>AI Assistant</h4>
                          <p style={{ fontSize: '14px', color: 'rgba(233, 213, 255, 0.8)' }}>Intelligent code suggestions and optimization insights</p>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {/* Optimization Suggestions */}
              {optimizationSuggestions.length > 0 && (
                <div className="mt-6">
                  <div className="flex items-center gap-3 mb-4">
                    <div style={{
                      width: '32px',
                      height: '32px',
                      background: 'linear-gradient(135deg, #f59e0b, #f97316)',
                      borderRadius: '8px',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center'
                    }}>
                      <Sparkles size={16} color="white" />
                    </div>
                    <h3 className="text-lg font-bold">AI Optimization Insights</h3>
                  </div>
                  
                  {/* Suggestions */}
                  <div style={{
                    background: 'linear-gradient(135deg, rgba(245, 158, 11, 0.2), rgba(249, 115, 22, 0.2))',
                    border: '1px solid rgba(245, 158, 11, 0.3)',
                    borderRadius: '15px',
                    padding: '20px',
                    marginBottom: '16px'
                  }}>
                    <h4 style={{ color: '#fbbf24', marginBottom: '12px', fontWeight: 'bold' }}>💡 Suggestions:</h4>
                    <div className="space-y-4">
                      {optimizationSuggestions.map((suggestion, index) => (
                        <div key={index} style={{ display: 'flex', alignItems: 'flex-start', gap: '12px' }}>
                          <div style={{
                            width: '24px',
                            height: '24px',
                            background: '#f59e0b',
                            borderRadius: '50%',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            flexShrink: 0,
                            marginTop: '2px'
                          }}>
                            <Zap size={12} color="#92400e" />
                          </div>
                          <span style={{ fontSize: '14px', lineHeight: '1.6', color: '#fef3c7' }}>{suggestion}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                  
                  {/* Optimized Code */}
                  {optimizedCode && optimizedCode.trim() && optimizedCode !== code && (
                    <div style={{
                      background: 'linear-gradient(135deg, rgba(34, 197, 94, 0.2), rgba(59, 130, 246, 0.2))',
                      border: '1px solid rgba(34, 197, 94, 0.3)',
                      borderRadius: '15px',
                      padding: '20px'
                    }}>
                      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
                        <h4 style={{ color: '#4ade80', fontWeight: 'bold' }}>🚀 Optimized Code:</h4>
                        <button
                          onClick={() => setCode(optimizedCode)}
                          style={{
                            background: 'linear-gradient(135deg, #22c55e, #3b82f6)',
                            color: 'white',
                            border: 'none',
                            borderRadius: '8px',
                            padding: '6px 12px',
                            fontSize: '12px',
                            cursor: 'pointer'
                          }}
                        >
                          Apply Code
                        </button>
                      </div>
                      <pre style={{
                        background: 'rgba(0,0,0,0.3)',
                        padding: '16px',
                        borderRadius: '8px',
                        fontSize: '13px',
                        color: '#dcfce7',
                        overflow: 'auto',
                        maxHeight: '300px'
                      }}>
                        {optimizedCode}
                      </pre>
                    </div>
                  )}
                </div>
              )}

              {/* Debug Panel */}
              {activeTab === 'debug' && user && (
                <div className="mt-6">
                  <DebugPanel 
                    code={code} 
                    language={selectedLanguage}
                    onDebugResult={(result) => {
                      if (result.output) {
                        setOutput(result.output.split('\n').filter(line => line.trim()));
                      }
                      if (result.error) {
                        setOutput(prev => [...prev, `Debug Error: ${result.error}`]);
                      }
                    }}
                  />
                </div>
              )}

              {/* AI Chat */}
              {user && (
                <div className="mt-6 ai-chat-section">
                  <AIChat currentCode={code} />
                </div>
              )}

              {!user && (
                <div className="card text-center mt-6">
                  <div style={{
                    width: '80px',
                    height: '80px',
                    background: 'linear-gradient(135deg, #8b5cf6, #ec4899)',
                    borderRadius: '20px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    margin: '0 auto 24px'
                  }}>
                    <User size={32} color="white" />
                  </div>
                  <h3 className="text-2xl font-bold mb-4">Join NeuralCode</h3>
                  <p style={{ color: '#c084fc', marginBottom: '24px', lineHeight: '1.6' }}>
                    Unlock the full power of AI-driven development with advanced code execution, analysis, and optimization.
                  </p>
                  <button
                    onClick={() => setShowAuthModal(true)}
                    className="btn btn-primary w-full"
                    style={{ marginBottom: '16px' }}
                  >
                    Start Your Journey
                  </button>
                  <div className="flex items-center justify-center gap-4" style={{ fontSize: '12px', color: '#c084fc' }}>
                    <span>✨ Free Forever</span>
                    <span>🚀 Instant Setup</span>
                    <span>🧠 AI-Powered</span>
                  </div>
                </div>
              )}
            </div>
          </div>


        </div>
      </div>

      <AuthModal
        isOpen={showAuthModal}
        onClose={() => setShowAuthModal(false)}
        onLogin={handleLogin}
      />
    </div>
  );
}

export default App;