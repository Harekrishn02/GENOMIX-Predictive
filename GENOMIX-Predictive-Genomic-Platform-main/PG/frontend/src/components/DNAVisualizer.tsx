import React from 'react';

interface DNAVisualizerProps {
  sequence: string;
  positions: Array<{
    index: number;
    original: string;
    detected: string;
    status: string;
  }>;
}

const DNAVisualizer: React.FC<DNAVisualizerProps> = ({ sequence, positions }) => {
  if (!sequence) return null;

  // For visualization, we show a portion of the sequence around the mutations
  // or the whole sequence if it's short.
  
  const renderSequence = () => {
    let lastIndex = 0;
    const elements = [];
    
    // Sort positions by index
    const sortedPositions = [...positions].sort((a, b) => a.index - b.index);
    
    sortedPositions.forEach((pos, i) => {
      // Add text before mutation
      elements.push(sequence.substring(lastIndex, pos.index - 3));
      
      // Add highlighted mutation (Codon 6 is 3 bases)
      const codon = sequence.substring(pos.index - 3, pos.index);
      const isMutation = pos.status === "Mutation Found";
      
      elements.push(
        <span 
          key={i} 
          className={isMutation ? "highlight-mutation" : "highlight-normal"}
          title={`${pos.status}: ${pos.original} -> ${pos.detected}`}
        >
          {codon}
        </span>
      );
      
      lastIndex = pos.index;
    });
    
    // Add remaining text
    elements.push(sequence.substring(lastIndex));
    
    return elements;
  };

  return (
    <div className="card animate-fade-in">
      <h3 className="section-title">
        <span style={{color: 'var(--accent-cyan)'}}>🧬</span> Interactive Sequence Visualization
      </h3>
      <p className="metric-label" style={{marginBottom: '10px'}}>HBB Gene Region (Codon 6 Highlighted)</p>
      <div className="dna-sequence">
        {renderSequence()}
      </div>
      <div style={{display: 'flex', gap: '20px', marginTop: '15px'}}>
        <div style={{display: 'flex', alignItems: 'center', gap: '8px'}}>
          <div style={{width: '12px', height: '12px', background: 'var(--accent-mint)', borderRadius: '2px'}}></div>
          <span className="metric-label" style={{fontSize: '0.7rem'}}>Normal (GAG)</span>
        </div>
        <div style={{display: 'flex', alignItems: 'center', gap: '8px'}}>
          <div style={{width: '12px', height: '12px', background: 'var(--accent-red)', borderRadius: '2px'}}></div>
          <span className="metric-label" style={{fontSize: '0.7rem'}}>Mutation (GTG)</span>
        </div>
      </div>
    </div>
  );
};

export default DNAVisualizer;
