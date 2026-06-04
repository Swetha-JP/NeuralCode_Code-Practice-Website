import React, { useEffect, useRef } from 'react';
import * as d3 from 'd3';

interface VisualizationProps {
  complexity: any;
  executionData?: any[];
}

const AdvancedVisualization: React.FC<VisualizationProps> = ({ complexity, executionData }) => {
  const svgRef = useRef<SVGSVGElement>(null);

  useEffect(() => {
    if (!complexity || !svgRef.current) return;

    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();

    const width = 400;
    const height = 200;
    const margin = { top: 20, right: 20, bottom: 40, left: 40 };

    // Create complexity visualization
    const complexityData = [
      { name: 'Current', value: getComplexityScore(complexity.time_complexity) },
      { name: 'Optimal', value: 1 }
    ];

    const xScale = d3.scaleBand()
      .domain(complexityData.map(d => d.name))
      .range([margin.left, width - margin.right])
      .padding(0.1);

    const yScale = d3.scaleLinear()
      .domain([0, d3.max(complexityData, d => d.value) || 1])
      .range([height - margin.bottom, margin.top]);

    // Add bars
    svg.selectAll('.bar')
      .data(complexityData)
      .enter()
      .append('rect')
      .attr('class', 'bar')
      .attr('x', d => xScale(d.name) || 0)
      .attr('y', d => yScale(d.value))
      .attr('width', xScale.bandwidth())
      .attr('height', d => height - margin.bottom - yScale(d.value))
      .attr('fill', (d, i) => i === 0 ? '#f59e0b' : '#22c55e')
      .attr('rx', 4);

    // Add labels
    svg.selectAll('.label')
      .data(complexityData)
      .enter()
      .append('text')
      .attr('class', 'label')
      .attr('x', d => (xScale(d.name) || 0) + xScale.bandwidth() / 2)
      .attr('y', height - margin.bottom + 15)
      .attr('text-anchor', 'middle')
      .attr('fill', '#e2e8f0')
      .attr('font-size', '12px')
      .text(d => d.name);

  }, [complexity]);

  const getComplexityScore = (timeComplexity: string): number => {
    const complexityMap: { [key: string]: number } = {
      'O(1)': 1,
      'O(log n)': 2,
      'O(n)': 3,
      'O(n log n)': 4,
      'O(n^2)': 5,
      'O(2^n)': 6
    };
    return complexityMap[timeComplexity] || 3;
  };

  return (
    <div style={{
      background: 'linear-gradient(135deg, rgba(59, 130, 246, 0.2), rgba(139, 92, 246, 0.2))',
      border: '1px solid rgba(59, 130, 246, 0.3)',
      borderRadius: '15px',
      padding: '20px'
    }}>
      <h3 style={{ color: '#60a5fa', marginBottom: '16px', fontWeight: 'bold' }}>
        📊 Performance Visualization
      </h3>
      
      <svg
        ref={svgRef}
        width="400"
        height="200"
        style={{ background: 'rgba(0,0,0,0.2)', borderRadius: '8px' }}
      />
      
      <div style={{ marginTop: '16px', fontSize: '14px', color: '#dbeafe' }}>
        <div>⚡ Time: {complexity?.time_complexity || 'Unknown'}</div>
        <div>💾 Space: {complexity?.space_complexity || 'Unknown'}</div>
        <div>🎯 Score: {complexity?.optimization_score || 'N/A'}/100</div>
      </div>
    </div>
  );
};

export default AdvancedVisualization;