import React, { useState, useEffect } from 'react';
import { Play, Pause, StepForward, Square, Bug, Eye, BarChart3, Zap, Target, Clock, Activity, Search, Filter, ChevronDown, ChevronRight, AlertTriangle, CheckCircle } from 'lucide-react';

interface DebugPanelProps {
  code: string;
  language: string;
  onDebugResult: (result: any) => void;
}

interface BreakPoint {
  line: number;
  enabled: boolean;
}

interface Variable {
  name: string;
  value: string;
  type: string;
  line: number;
}

interface TraceEntry {
  line: number;
  variables: Record<string, string>;
  timestamp: number;
}

const DebugPanel: React.FC<DebugPanelProps> = ({ code, language, onDebugResult }) => {
  const [isDebugging, setIsDebugging] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [breakpoints, setBreakpoints] = useState<BreakPoint[]>([]);
  const [currentLine, setCurrentLine] = useState<number>(0);
  const [variables, setVariables] = useState<Variable[]>([]);
  const [executionTrace, setExecutionTrace] = useState<TraceEntry[]>([]);
  const [debugOutput, setDebugOutput] = useState<string>('');
  const [selectedVariable, setSelectedVariable] = useState<string>('');
  const [fixedCode, setFixedCode] = useState<string>('');
  const [debugResult, setDebugResult] = useState<any>(null);

  const API_BASE = 'http://localhost:8000/api';

  const getAuthHeaders = () => {
    const token = localStorage.getItem('token');
    return {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    };
  };

  const startDebugging = async () => {
    try {
      const response = await fetch(`${API_BASE}/debug/execute`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({
          code,
          language,
          session_id: sessionId
        })
      });

      const result = await response.json();
      
      setDebugResult(result);
      
      if (result.success) {
        // Code works fine
        setDebugOutput('✅ Your code works perfectly!');
        setSelectedVariable('');
        setFixedCode(code);
      } else {
        // Code has errors
        setDebugOutput('🚨 Found an error!');
        setSelectedVariable(result.simple_explanation || 'Error found in your code');
        setFixedCode(result.fixed_code || code);
      }
      
      setSessionId(result.session_id);
      onDebugResult(result);
      
    } catch (error) {
      console.error('Debug request failed:', error);
      setDebugOutput('🚨 Something went wrong while checking your code');
    }
  };

  const stopDebugging = () => {
    setIsDebugging(false);
    setSessionId(null);
    setCurrentLine(0);
    setVariables([]);
    setExecutionTrace([]);
    setDebugOutput('');
  };

  const stepExecution = async (stepType: string = 'over') => {
    if (!sessionId) return;

    try {
      const response = await fetch(`${API_BASE}/debug/step`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({
          code,
          session_id: sessionId,
          step_type: stepType
        })
      });

      const result = await response.json();
      
      if (result.status === 'step_completed') {
        setCurrentLine(result.current_line);
        
        // Update variables from step result
        if (result.variables) {
          const vars = Object.entries(result.variables).map(([name, varInfo]: [string, any]) => ({
            name,
            value: varInfo.value || String(varInfo),
            type: varInfo.type || typeof varInfo,
            line: result.current_line || 0
          }));
          setVariables(vars);
        }
        
        setDebugOutput(prev => prev + result.output);
      } else if (result.status === 'completed') {
        setIsDebugging(false);
      }
    } catch (error) {
      console.error('Step execution failed:', error);
    }
  };

  const toggleBreakpoint = async (lineNumber: number) => {
    if (!sessionId) return;

    const existingBp = breakpoints.find(bp => bp.line === lineNumber);
    const action = existingBp ? 'remove' : 'set';

    try {
      const response = await fetch(`${API_BASE}/debug/breakpoint`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({
          session_id: sessionId,
          line_number: lineNumber,
          action
        })
      });

      const result = await response.json();
      
      if (result.status === 'success') {
        if (action === 'set') {
          setBreakpoints(prev => [...prev, { line: lineNumber, enabled: true }]);
        } else {
          setBreakpoints(prev => prev.filter(bp => bp.line !== lineNumber));
        }
      }
    } catch (error) {
      console.error('Breakpoint toggle failed:', error);
    }
  };

  const inspectVariable = async (variableName: string, lineNumber?: number) => {
    if (!sessionId) return;

    try {
      const response = await fetch(`${API_BASE}/debug/variable`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({
          session_id: sessionId,
          variable_name: variableName,
          line_number: lineNumber
        })
      });

      const result = await response.json();
      
      if (result.value !== undefined) {
        setSelectedVariable(`${variableName} = ${result.value} (line ${result.line})`);
      } else {
        setSelectedVariable(`Variable '${variableName}' not found`);
      }
    } catch (error) {
      console.error('Variable inspection failed:', error);
    }
  };

  const analyzePerformance = async () => {
    try {
      const response = await fetch(`${API_BASE}/debug/performance`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({ code })
      });

      const result = await response.json();
      
      if (result.success) {
        setDebugOutput(prev => prev + '\n\n=== PERFORMANCE ANALYSIS ===\n' + result.profile_output);
      }
    } catch (error) {
      console.error('Performance analysis failed:', error);
    }
  };

  const analyzeMemory = async () => {
    try {
      const response = await fetch(`${API_BASE}/debug/memory`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({ code })
      });

      const result = await response.json();
      
      if (result.success) {
        setDebugOutput(prev => prev + 
          `\n\n=== MEMORY ANALYSIS ===\n` +
          `Current Memory: ${result.current_memory} bytes\n` +
          `Peak Memory: ${result.peak_memory} bytes\n` +
          `Peak Memory: ${result.memory_mb.toFixed(2)} MB\n`
        );
      }
    } catch (error) {
      console.error('Memory analysis failed:', error);
    }
  };

  const [activeTab, setActiveTab] = useState('variables');
  const [variableFilter, setVariableFilter] = useState('');
  const [expandedVariables, setExpandedVariables] = useState<Set<string>>(new Set());
  const [executionSpeed, setExecutionSpeed] = useState(1000);
  const [autoStep, setAutoStep] = useState(false);
  const [debugStats, setDebugStats] = useState({ steps: 0, time: 0, memory: 0 });

  const getVariableIcon = (type: string) => {
    switch (type) {
      case 'string': return '""';
      case 'number': return '#';
      case 'boolean': return 'T/F';
      case 'object': return '{}';
      case 'array': return '[]';
      default: return '?';
    }
  };

  const filteredVariables = variables.filter(v => 
    v.name.toLowerCase().includes(variableFilter.toLowerCase())
  );

  const toggleVariableExpansion = (varName: string) => {
    const newExpanded = new Set(expandedVariables);
    if (newExpanded.has(varName)) {
      newExpanded.delete(varName);
    } else {
      newExpanded.add(varName);
    }
    setExpandedVariables(newExpanded);
  };

  return (
    <div className="relative overflow-hidden bg-gradient-to-br from-indigo-900 via-purple-900 to-pink-900 text-white p-6 rounded-2xl shadow-2xl border border-purple-500/30 backdrop-blur-xl">
      {/* Animated Background */}
      <div className="absolute inset-0 opacity-20">
        <div className="absolute top-0 left-0 w-32 h-32 bg-blue-500 rounded-full mix-blend-multiply filter blur-xl animate-pulse"></div>
        <div className="absolute top-0 right-0 w-32 h-32 bg-purple-500 rounded-full mix-blend-multiply filter blur-xl animate-pulse animation-delay-2000"></div>
        <div className="absolute bottom-0 left-0 w-32 h-32 bg-pink-500 rounded-full mix-blend-multiply filter blur-xl animate-pulse animation-delay-4000"></div>
      </div>
      
      {/* Unique Header */}
      <div className="relative z-10 text-center mb-8">
        <div className="relative inline-block">
          <div className="text-6xl mb-3 animate-bounce">🤖</div>
          <div className="absolute -top-2 -right-2 w-4 h-4 bg-green-400 rounded-full animate-ping"></div>
        </div>
        <h3 className="text-3xl font-bold bg-gradient-to-r from-cyan-400 via-purple-400 to-pink-400 bg-clip-text text-transparent mb-2">
          AI Code Doctor
        </h3>
        <p className="text-sm text-purple-200 font-medium">Diagnose & heal your code instantly! ✨</p>
      </div>

      {/* Unique Controls */}
      <div className="relative z-10 text-center mb-8">
        <div className="bg-gradient-to-br from-purple-500/20 via-pink-500/15 to-blue-500/20 backdrop-blur-md p-6 rounded-2xl border border-purple-400/30 shadow-2xl hover:shadow-purple-500/25 transition-all duration-300">
          <div className="relative">
            <div className="text-4xl mb-3 filter drop-shadow-lg">🔮</div>
            <div className="absolute top-0 left-1/2 transform -translate-x-1/2 w-16 h-16 bg-gradient-to-r from-purple-400 to-pink-400 rounded-full opacity-30 animate-ping"></div>
          </div>
          <h4 className="font-bold text-xl text-white mb-3 drop-shadow-lg">Scan Your Code</h4>
          <p className="text-sm text-purple-100 mb-6 leading-relaxed">Let me analyze your code with AI precision! 🧠✨</p>
          <button
            onClick={startDebugging}
            style={{ backgroundColor: '#fce7f3', color: '#1f2937', borderColor: '#f9a8d4' }}
            className="group relative overflow-hidden hover:bg-pink-300 text-gray-800 border-2 hover:border-pink-400 px-8 py-4 rounded-xl font-bold text-lg transition-all duration-300 transform hover:scale-105 hover:shadow-2xl hover:shadow-pink-500/50 disabled:opacity-50 disabled:cursor-not-allowed shadow-lg"
            disabled={!code.trim()}
          >
            <span className="relative z-10 flex items-center gap-2 font-bold text-gray-800 drop-shadow-sm">
              🔍 Start Diagnosis
            </span>
            <div className="absolute inset-0 bg-gradient-to-r from-pink-300/30 to-rose-300/30 opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
          </button>
        </div>
      </div>



      {/* Unique Debug Results */}
      <div className="relative z-10 min-h-[300px]">
        {debugOutput && (
          <div className="space-y-6">
            {/* Success Message */}
            {debugOutput.includes('✅') && (
              <div className="relative overflow-hidden bg-gradient-to-br from-green-500/20 to-emerald-500/20 backdrop-blur-md border border-green-400/30 p-6 rounded-2xl text-center shadow-2xl">
                <div className="absolute inset-0 bg-gradient-to-r from-green-400/10 to-emerald-400/10 animate-pulse"></div>
                <div className="relative z-10">
                  <div className="text-6xl mb-4 animate-bounce">✨</div>
                  <div className="inline-flex items-center gap-2 bg-green-500/20 px-4 py-2 rounded-full mb-4">
                    <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
                    <span className="text-green-300 font-medium text-sm">DIAGNOSIS COMPLETE</span>
                  </div>
                  <h4 className="text-2xl font-bold text-green-300 mb-3 drop-shadow-lg">Perfect Health! 🎉</h4>
                  <p className="text-green-100 leading-relaxed">Your code is running smoothly with no issues detected!</p>
                </div>
              </div>
            )}
            
            {/* Error Message */}
            {debugOutput.includes('🚨') && (
              <div className="space-y-6">
                <div className="relative overflow-hidden bg-gradient-to-br from-red-500/20 to-orange-500/20 backdrop-blur-md border border-red-400/30 p-6 rounded-2xl shadow-2xl">
                  <div className="absolute inset-0 bg-gradient-to-r from-red-400/10 to-orange-400/10 animate-pulse"></div>
                  <div className="relative z-10">
                    <div className="text-center mb-6">
                      <div className="relative inline-block">
                        <div className="text-6xl mb-3 animate-pulse">🚫</div>
                        <div className="absolute -top-1 -right-1 w-6 h-6 bg-red-500 rounded-full animate-bounce"></div>
                      </div>
                      <div className="inline-flex items-center gap-2 bg-red-500/20 px-4 py-2 rounded-full mb-4">
                        <div className="w-2 h-2 bg-red-400 rounded-full animate-pulse"></div>
                        <span className="text-red-300 font-medium text-sm">ISSUE DETECTED</span>
                      </div>
                      <h4 className="text-2xl font-bold text-red-300 mb-3 drop-shadow-lg">Code Needs Healing! 🩹</h4>
                    </div>
                    
                    <div className="grid gap-4">
                      <div className="bg-gradient-to-r from-red-500/15 to-orange-500/10 backdrop-blur-sm p-4 rounded-xl border border-red-300/20">
                        <div className="flex items-center gap-3 mb-2">
                          <div className="w-8 h-8 bg-red-500/20 rounded-full flex items-center justify-center">
                            <span className="text-red-300">🔍</span>
                          </div>
                          <h5 className="font-bold text-red-200">Diagnosis:</h5>
                        </div>
                        <p className="text-red-100 leading-relaxed pl-11">{selectedVariable}</p>
                      </div>
                      
                      {debugResult?.solution && (
                        <div className="bg-gradient-to-r from-blue-500/15 to-cyan-500/10 backdrop-blur-sm p-4 rounded-xl border border-blue-300/20">
                          <div className="flex items-center gap-3 mb-2">
                            <div className="w-8 h-8 bg-blue-500/20 rounded-full flex items-center justify-center">
                              <span className="text-blue-300">💡</span>
                            </div>
                            <h5 className="font-bold text-blue-200">Treatment:</h5>
                          </div>
                          <p className="text-blue-100 leading-relaxed pl-11">{debugResult.solution}</p>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
                
                {/* Fixed Code */}
                <div className="relative overflow-hidden bg-gradient-to-br from-green-500/20 to-cyan-500/20 backdrop-blur-md border border-green-400/30 p-6 rounded-2xl shadow-2xl">
                  <div className="absolute inset-0 bg-gradient-to-r from-green-400/5 to-cyan-400/5 animate-pulse"></div>
                  <div className="relative z-10">
                    <div className="text-center mb-6">
                      <div className="relative inline-block">
                        <div className="text-5xl mb-3 animate-bounce">🎆</div>
                        <div className="absolute -top-2 -right-2 w-4 h-4 bg-green-400 rounded-full animate-ping"></div>
                      </div>
                      <div className="inline-flex items-center gap-2 bg-green-500/20 px-4 py-2 rounded-full mb-4">
                        <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
                        <span className="text-green-300 font-medium text-sm">HEALING COMPLETE</span>
                      </div>
                      <h4 className="text-2xl font-bold text-green-300 mb-3 drop-shadow-lg">Code Restored! ✨</h4>
                      <p className="text-green-100 leading-relaxed">Your code has been magically healed and is ready to run!</p>
                    </div>
                    
                    <div className="bg-black/30 backdrop-blur-sm p-4 rounded-xl border border-green-400/20 mb-4">
                      <div className="flex items-center gap-2 mb-3">
                        <div className="flex gap-1">
                          <div className="w-3 h-3 bg-red-500 rounded-full"></div>
                          <div className="w-3 h-3 bg-yellow-500 rounded-full"></div>
                          <div className="w-3 h-3 bg-green-500 rounded-full"></div>
                        </div>
                        <span className="text-green-300 text-sm font-medium">Healed Code</span>
                      </div>
                      <pre className="text-sm text-green-300 whitespace-pre-wrap font-mono leading-relaxed">
                        {fixedCode}
                      </pre>
                    </div>
                    
                    <div className="text-center">
                      <button 
                        onClick={() => navigator.clipboard.writeText(fixedCode)}
                        style={{ backgroundColor: '#fce7f3', color: '#1f2937', borderColor: '#f9a8d4' }}
                        className="group relative overflow-hidden hover:bg-pink-300 text-gray-800 border-2 hover:border-pink-400 px-6 py-3 rounded-xl font-bold transition-all duration-300 transform hover:scale-105 hover:shadow-xl hover:shadow-pink-500/50 shadow-lg"
                      >
                        <span className="relative z-10 flex items-center gap-2 font-bold text-gray-800 drop-shadow-sm">
                          📋 Copy Healed Code
                        </span>
                        <div className="absolute inset-0 bg-gradient-to-r from-pink-300/30 to-rose-300/30 opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
        
        {!debugOutput && (
          <div className="relative overflow-hidden bg-gradient-to-br from-indigo-500/10 via-purple-500/5 to-pink-500/10 backdrop-blur-md p-8 rounded-2xl text-center border border-purple-400/20">
            <div className="absolute inset-0 bg-gradient-to-r from-purple-500/5 to-pink-500/5 animate-pulse"></div>
            <div className="relative z-10">
              <div className="text-6xl mb-4 opacity-50 animate-pulse">🔮</div>
              <p className="text-purple-200 text-lg font-medium">Ready to scan your code...</p>
              <p className="text-purple-300/70 text-sm mt-2">Click the button above to start the magic! ✨</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default DebugPanel;