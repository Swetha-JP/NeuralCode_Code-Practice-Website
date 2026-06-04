import React from 'react';
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend, ArcElement } from 'chart.js';
import { Bar, Doughnut } from 'react-chartjs-2';

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend, ArcElement);

interface ComplexityVisualizationProps {
  complexity: {
    time_complexity: string;
    space_complexity: string;
    optimization_score: number;
    is_optimized: boolean;
    explanation: string[];
  };
}

const ComplexityVisualization: React.FC<ComplexityVisualizationProps> = ({ complexity }) => {
  const complexityScores = {
    'O(1)': 100,
    'O(log n)': 85,
    'O(n)': 70,
    'O(n log n)': 55,
    'O(n^2)': 30,
    'O(2^n)': 10,
  };

  const timeScore = complexityScores[complexity.time_complexity as keyof typeof complexityScores] || 50;
  const spaceScore = complexityScores[complexity.space_complexity as keyof typeof complexityScores] || 50;

  const barData = {
    labels: ['Time Complexity', 'Space Complexity', 'Overall Score'],
    datasets: [
      {
        label: 'Performance Score',
        data: [timeScore, spaceScore, complexity.optimization_score],
        backgroundColor: [
          timeScore >= 70 ? '#10B981' : timeScore >= 40 ? '#F59E0B' : '#EF4444',
          spaceScore >= 70 ? '#10B981' : spaceScore >= 40 ? '#F59E0B' : '#EF4444',
          complexity.optimization_score >= 80 ? '#10B981' : complexity.optimization_score >= 60 ? '#F59E0B' : '#EF4444',
        ],
        borderColor: [
          '#059669',
          '#D97706',
          '#DC2626',
        ],
        borderWidth: 1,
      },
    ],
  };

  const doughnutData = {
    labels: ['Optimized', 'Needs Improvement'],
    datasets: [
      {
        data: [complexity.optimization_score, 100 - complexity.optimization_score],
        backgroundColor: ['#10B981', '#E5E7EB'],
        borderColor: ['#059669', '#D1D5DB'],
        borderWidth: 2,
      },
    ],
  };

  const barOptions = {
    responsive: true,
    plugins: {
      legend: {
        display: false,
      },
      title: {
        display: true,
        text: 'Performance',
        color: '#e2e8f0',
        font: { size: 12 }
      },
    },
    scales: {
      y: {
        beginAtZero: true,
        max: 100,
        ticks: { color: '#94a3b8', font: { size: 10 } },
        grid: { color: 'rgba(148, 163, 184, 0.2)' }
      },
      x: {
        ticks: { color: '#94a3b8', font: { size: 10 } },
        grid: { color: 'rgba(148, 163, 184, 0.2)' }
      }
    },
  };

  const doughnutOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'bottom' as const,
        labels: { color: '#e2e8f0', font: { size: 10 } }
      },
      title: {
        display: true,
        text: 'Score',
        color: '#e2e8f0',
        font: { size: 12 }
      },
    },
  };

  return (
    <div style={{
      background: 'rgba(255,255,255,0.1)',
      backdropFilter: 'blur(10px)',
      border: '1px solid rgba(255,255,255,0.2)',
      borderRadius: '15px',
      padding: '20px',
      color: 'white'
    }}>
      <h3 style={{ fontSize: '18px', fontWeight: 'bold', marginBottom: '16px', color: '#e2e8f0' }}>📊 Complexity Analysis</h3>
      
      <div style={{ marginBottom: '16px' }}>
        <div style={{ height: '150px', marginBottom: '12px' }}>
          <Bar data={barData} options={{...barOptions, maintainAspectRatio: false}} />
        </div>
        <div style={{ height: '120px', display: 'flex', justifyContent: 'center' }}>
          <div style={{ width: '120px' }}>
            <Doughnut data={doughnutData} options={{...doughnutOptions, maintainAspectRatio: false}} />
          </div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginBottom: '16px' }}>
        <div style={{
          background: 'rgba(59, 130, 246, 0.2)',
          border: '1px solid rgba(59, 130, 246, 0.3)',
          padding: '12px',
          borderRadius: '8px'
        }}>
          <h4 style={{ fontSize: '14px', fontWeight: '600', color: '#93c5fd', marginBottom: '4px' }}>Time Complexity</h4>
          <p style={{ fontSize: '20px', fontWeight: 'bold', color: '#60a5fa' }}>{complexity.time_complexity}</p>
        </div>
        <div style={{
          background: 'rgba(139, 92, 246, 0.2)',
          border: '1px solid rgba(139, 92, 246, 0.3)',
          padding: '12px',
          borderRadius: '8px'
        }}>
          <h4 style={{ fontSize: '14px', fontWeight: '600', color: '#c4b5fd', marginBottom: '4px' }}>Space Complexity</h4>
          <p style={{ fontSize: '20px', fontWeight: 'bold', color: '#a78bfa' }}>{complexity.space_complexity}</p>
        </div>
      </div>

      <div style={{
        background: 'rgba(0,0,0,0.2)',
        padding: '12px',
        borderRadius: '8px',
        marginBottom: '12px'
      }}>
        <h4 style={{ fontSize: '14px', fontWeight: '600', color: '#e2e8f0', marginBottom: '8px' }}>Analysis Details</h4>
        <ul style={{ margin: 0, padding: 0, listStyle: 'none' }}>
          {complexity.explanation.slice(0, 3).map((item, index) => (
            <li key={index} style={{ fontSize: '12px', color: '#cbd5e1', marginBottom: '4px', display: 'flex', alignItems: 'flex-start' }}>
              <span style={{ color: '#60a5fa', marginRight: '8px' }}>•</span>
              {item}
            </li>
          ))}
        </ul>
      </div>

      <div style={{
        padding: '10px',
        borderRadius: '8px',
        background: complexity.is_optimized ? 'rgba(34, 197, 94, 0.2)' : 'rgba(245, 158, 11, 0.2)',
        border: `1px solid ${complexity.is_optimized ? 'rgba(34, 197, 94, 0.3)' : 'rgba(245, 158, 11, 0.3)'}`
      }}>
        <p style={{ fontSize: '14px', fontWeight: '600', marginBottom: '4px', color: complexity.is_optimized ? '#4ade80' : '#fbbf24' }}>
          {complexity.is_optimized ? '✅ Code is well optimized!' : '⚠️ Code can be optimized further'}
        </p>
        <p style={{ fontSize: '12px', color: '#e2e8f0' }}>Optimization Score: {complexity.optimization_score}/100</p>
      </div>
    </div>
  );
};

export default ComplexityVisualization;