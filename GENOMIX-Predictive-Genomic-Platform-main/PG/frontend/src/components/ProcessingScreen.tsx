import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Dna, Activity, Search, ShieldCheck, Zap } from 'lucide-react';

const ProcessingScreen: React.FC = () => {
  const [step, setStep] = useState(0);
  const [dnaBases, setDnaBases] = useState<string[]>([]);
  
  const steps = [
    { text: "Unzipping DNA Helix...", icon: <Dna className="animate-pulse" /> },
    { text: "Targeting HBB Locus (chr11:5,227,002)...", icon: <Search /> },
    { text: "Transcription: DNA → mRNA (T → U Conversion)...", icon: <Activity /> },
    { text: "Identifying Codon 6 Variant (SNP)...", icon: <ShieldCheck /> },
    { text: "AI Synthesis: Generating Clinical Report...", icon: <Zap /> },
  ];

  useEffect(() => {
    // Generate a random DNA sequence for animation
    const bases = ['A', 'T', 'G', 'C'];
    const newBases = Array.from({ length: 10 }, () => bases[Math.floor(Math.random() * bases.length)]);
    setDnaBases(newBases);

    const interval = setInterval(() => {
      setStep((prev) => (prev + 1) % steps.length);
    }, 2500);

    return () => clearInterval(interval);
  }, []);

  return (
    <motion.div 
      className="processing-overlay"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      style={{
        position: 'fixed',
        top: 0,
        left: 0,
        width: '100%',
        height: '100%',
        background: 'rgba(5, 5, 7, 0.95)',
        backdropFilter: 'blur(20px)',
        zIndex: 9999,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        color: 'white',
      }}
    >
      <div className="animation-container" style={{ marginBottom: '2rem', display: 'flex', gap: '2rem', alignItems: 'center' }}>
        {/* DNA Strand */}
        <div className="strand" style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          <p className="metric-label" style={{ textAlign: 'center', marginBottom: '10px' }}>Ref: DNA (Sense)</p>
          {dnaBases.map((base, i) => (
            <motion.div
              key={`dna-${i}`}
              animate={{ 
                opacity: [0.3, 1, 0.3],
                y: [0, 5, 0]
              }}
              transition={{ repeat: Infinity, duration: 2, delay: i * 0.1 }}
              style={{
                width: '32px',
                height: '32px',
                background: base === 'T' ? 'rgba(255, 77, 77, 0.2)' : 'rgba(0, 209, 255, 0.2)',
                border: `1px solid ${base === 'T' ? 'var(--accent-red)' : 'var(--accent-cyan)'}`,
                borderRadius: '6px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontWeight: 'bold',
                fontFamily: 'monospace'
              }}
            >
              {base}
            </motion.div>
          ))}
        </div>

        {/* Arrow Animation */}
        <motion.div 
          style={{ display: 'flex', alignItems: 'center', justifyContent: 'center' }}
          animate={{ scale: [1, 1.2, 1] }}
          transition={{ repeat: Infinity, duration: 1.5 }}
        >
          <div style={{ height: '2px', width: '60px', background: 'linear-gradient(90deg, var(--accent-cyan), var(--accent-mint))' }}></div>
        </motion.div>

        {/* mRNA Strand */}
        <div className="strand" style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          <p className="metric-label" style={{ textAlign: 'center', marginBottom: '10px', color: 'var(--accent-mint)' }}>det: mRNA (Transcript)</p>
          {dnaBases.map((base, i) => {
            const mRNA = base === 'T' ? 'U' : base;
            return (
              <motion.div
                key={`mrna-${i}`}
                initial={{ x: -20, opacity: 0 }}
                animate={{ x: 0, opacity: 1 }}
                transition={{ delay: i * 0.2 }}
                style={{
                  width: '32px',
                  height: '32px',
                  background: mRNA === 'U' ? 'rgba(0, 255, 157, 0.3)' : 'rgba(0, 255, 157, 0.1)',
                  border: `1px solid ${mRNA === 'U' ? 'var(--accent-mint)' : 'rgba(0, 255, 157, 0.4)'}`,
                  borderRadius: '6px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontWeight: 'bold',
                  fontFamily: 'monospace',
                  color: mRNA === 'U' ? 'var(--accent-mint)' : 'rgba(255, 255, 255, 0.8)',
                  boxShadow: mRNA === 'U' ? '0 0 15px rgba(0, 255, 157, 0.4)' : 'none'
                }}
              >
                {mRNA}
              </motion.div>
            );
          })}
        </div>
      </div>

      <div className="status-container" style={{ textAlign: 'center', maxWidth: '400px' }}>
        <AnimatePresence mode="wait">
          <motion.div
            key={step}
            initial={{ y: 20, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            exit={{ y: -20, opacity: 0 }}
            style={{ display: 'flex', alignItems: 'center', gap: '15px', color: 'var(--accent-cyan)' }}
          >
            <div style={{ padding: '12px', background: 'rgba(0, 209, 255, 0.1)', borderRadius: '12px' }}>
              {steps[step].icon}
            </div>
            <p style={{ fontSize: '1.2rem', fontWeight: 600, letterSpacing: '-0.02em' }}>{steps[step].text}</p>
          </motion.div>
        </AnimatePresence>
        
        <div style={{ marginTop: '2rem', width: '100%', height: '4px', background: 'rgba(255, 255, 255, 0.05)', borderRadius: '2px', overflow: 'hidden' }}>
          <motion.div 
            animate={{ width: ['0%', '100%'] }}
            transition={{ duration: 12.5, ease: "linear" }}
            style={{ height: '100%', background: 'var(--accent-cyan)', boxShadow: '0 0 10px var(--accent-cyan)' }}
          />
        </div>
        <p className="metric-label" style={{ marginTop: '10px', fontSize: '0.7rem' }}>Genomic Evidence Synthesis in Progress</p>
      </div>
    </motion.div>
  );
};

export default ProcessingScreen;
