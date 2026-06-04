import React, { useState, useEffect } from 'react';
import { Play, Eye, Users } from 'lucide-react';

interface LivePreviewProps {
  code: string;
  language: string;
  onExecute: () => void;
}

const LivePreview: React.FC<LivePreviewProps> = ({ code, language, onExecute }) => {
  const [isLive, setIsLive] = useState(false);
  const [collaborators, setCollaborators] = useState(0);

  return (
    <div style={{
      background: 'linear-gradient(135deg, rgba(59, 130, 246, 0.2), rgba(139, 92, 246, 0.2))',
      border: '1px solid rgba(59, 130, 246, 0.3)',
      borderRadius: '15px',
      padding: '20px',
      marginBottom: '20px'
    }}>
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div style={{
            width: '32px',
            height: '32px',
            background: 'linear-gradient(135deg, #3b82f6, #8b5cf6)',
            borderRadius: '8px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}>
            <Eye size={16} color="white" />
          </div>
          <h3 className="text-lg font-bold">Live Preview</h3>
        </div>
        
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2" style={{ color: '#60a5fa' }}>
            <Users size={16} />
            <span style={{ fontSize: '14px' }}>{collaborators} online</span>
          </div>
          
          <button
            onClick={() => setIsLive(!isLive)}
            style={{
              background: isLive ? 'linear-gradient(135deg, #22c55e, #16a34a)' : 'rgba(255,255,255,0.1)',
              color: isLive ? 'white' : '#94a3b8',
              border: '1px solid ' + (isLive ? 'rgba(34, 197, 94, 0.5)' : 'rgba(255,255,255,0.2)'),
              borderRadius: '8px',
              padding: '6px 12px',
              fontSize: '12px',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '6px'
            }}
          >
            <div style={{
              width: '8px',
              height: '8px',
              borderRadius: '50%',
              background: isLive ? '#22c55e' : '#6b7280'
            }} />
            {isLive ? 'Live' : 'Offline'}
          </button>
        </div>
      </div>
      
      <div style={{
        background: 'rgba(0,0,0,0.3)',
        borderRadius: '8px',
        padding: '16px',
        minHeight: '100px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        color: '#94a3b8'
      }}>
        {isLive ? (
          <div className="text-center">
            <Play size={24} style={{ margin: '0 auto 8px', color: '#22c55e' }} />
            <div>Live preview active</div>
            <div style={{ fontSize: '12px', marginTop: '4px' }}>Code changes will update automatically</div>
          </div>
        ) : (
          <div className="text-center">
            <Eye size={24} style={{ margin: '0 auto 8px', opacity: 0.5 }} />
            <div>Enable live preview to see real-time updates</div>
          </div>
        )}
      </div>
    </div>
  );
};

export default LivePreview;