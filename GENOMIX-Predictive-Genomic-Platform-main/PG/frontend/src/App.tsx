import React, { useState, useEffect } from 'react';
import { 
  Dna, 
  FileText, 
  Lightbulb, 
  Upload, 
  Download, 
  ChevronRight, 
  AlertCircle, 
  Activity, 
  ShieldCheck, 
  Stethoscope 
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import type { AnalysisResponse, PatientInfo } from './types';
import DNAVisualizer from './components/DNAVisualizer';
import ProcessingScreen from './components/ProcessingScreen';
import { jsPDF } from 'jspdf';
import html2canvas from 'html2canvas';
import { useRef } from 'react';

const API_URL = "http://localhost:8001";

function App() {
  const [activeTab, setActiveTab] = useState<'analysis' | 'report' | 'insights'>('analysis');
  const [patient, setPatient] = useState<PatientInfo>({ name: '', age: 30, gender: 'Male' });
  const [dnaInput, setDnaInput] = useState('');
  const [dnaFile, setDnaFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [data, setData] = useState<AnalysisResponse | null>(null);
  const [generatingPDF, setGeneratingPDF] = useState(false);
  const reportRef = useRef<HTMLDivElement>(null);

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setDnaFile(e.target.files[0]);
    }
  };

  const runAnalysis = async () => {
    setLoading(true);
    setError(null);
    const minDelay = new Promise(resolve => setTimeout(resolve, 2500));
    
    try {
      const formData = new FormData();
      formData.append('name', patient.name || "Anonymous Patient");
      formData.append('age', patient.age.toString());
      formData.append('gender', patient.gender);

      if (dnaFile) {
        formData.append('file', dnaFile);
      } else if (dnaInput) {
        const blob = new Blob([dnaInput], { type: 'text/plain' });
        formData.append('file', blob, 'manual_input.txt');
      } else {
        throw new Error("Please upload a file or enter a DNA sequence.");
      }

      const response = await fetch(`${API_URL}/analyze-scd`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.detail || "Analysis failed");
      }

      const result: AnalysisResponse = await response.json();
      
      // Wait for minimum animation time before showing results
      await minDelay;
      
      setData(result);
      setActiveTab('report');
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const exportPDF = async () => {
    if (!reportRef.current || !data) return;
    
    setGeneratingPDF(true);
    try {
      const element = reportRef.current;
      const canvas = await html2canvas(element, {
        scale: 2,
        useCORS: true,
        backgroundColor: '#050507', // Match the dashboard background
        logging: false,
      });
      
      const imgData = canvas.toDataURL('image/png');
      const pdf = new jsPDF('p', 'mm', 'a4');
      const pdfWidth = pdf.internal.pageSize.getWidth();
      const pdfHeight = (canvas.height * pdfWidth) / canvas.width;
      
      pdf.addImage(imgData, 'PNG', 0, 0, pdfWidth, pdfHeight);
      
      const filename = `SCD_Report_${data.patient.name.replace(/\s+/g, '_')}_${new Date().getTime()}.pdf`;
      pdf.save(filename);
    } catch (err) {
      console.error("PDF Generation Error:", err);
      alert("Failed to generate PDF. Please try again.");
    } finally {
      setGeneratingPDF(false);
    }
  };

  return (
    <>
      <AnimatePresence>
        {loading && <ProcessingScreen />}
      </AnimatePresence>
      <div className="dashboard-container">
      <header>
        <div className="logo">
          <Dna size={32} color="var(--accent-cyan)" />
          GENOMYX <span>AI</span>
        </div>
        <div className="status-indicator" style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-secondary)', fontSize: '0.8rem' }}>
          <Activity size={16} color="var(--accent-mint)" />
          Engine: Online
        </div>
      </header>

      <div className="tabs-container">
        <button 
          className={`tab-button ${activeTab === 'analysis' ? 'active' : ''}`}
          onClick={() => setActiveTab('analysis')}
        >
          <Dna size={18} style={{marginRight: '8px', verticalAlign: 'middle'}} />
          DNA Analysis
        </button>
        <button 
          className={`tab-button ${activeTab === 'report' ? 'active' : ''}`}
          disabled={!data}
          onClick={() => setActiveTab('report')}
        >
          <FileText size={18} style={{marginRight: '8px', verticalAlign: 'middle'}} />
          Clinical Report
        </button>
        <button 
          className={`tab-button ${activeTab === 'insights' ? 'active' : ''}`}
          disabled={!data}
          onClick={() => setActiveTab('insights')}
        >
          <Lightbulb size={18} style={{marginRight: '8px', verticalAlign: 'middle'}} />
          AI Insights
        </button>
      </div>

      <main>
        <AnimatePresence mode="wait">
          {activeTab === 'analysis' && (
            <motion.div 
              key="analysis"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: 20 }}
              className="grid-2"
            >
              <div className="card">
                <h3 className="section-title">Patient Registry</h3>
                <div className="grid-2">
                  <div>
                    <label className="metric-label">Full Name</label>
                    <input 
                      type="text" 
                      placeholder="e.g. John Doe"
                      value={patient.name}
                      onChange={e => setPatient({...patient, name: e.target.value})}
                    />
                  </div>
                  <div>
                    <label className="metric-label">Age</label>
                    <input 
                      type="number" 
                      value={patient.age}
                      onChange={e => setPatient({...patient, age: parseInt(e.target.value)})}
                    />
                  </div>
                </div>
                <label className="metric-label">Gender</label>
                <select 
                  value={patient.gender}
                  onChange={e => setPatient({...patient, gender: e.target.value})}
                >
                  <option>Male</option>
                  <option>Female</option>
                  <option>Other</option>
                </select>
                <div style={{marginTop: '1rem'}}>
                   <h3 className="section-title">DNA Source</h3>
                   <div style={{display: 'flex', gap: '10px', marginBottom: '10px'}}>
                      <button className="btn-primary" style={{flex: 1, background: dnaFile ? 'var(--accent-mint)' : 'rgba(255,255,255,0.05)', color: dnaFile ? 'var(--bg-color)' : 'white'}} onClick={() => document.getElementById('file-upload')?.click()}>
                        <Upload size={18} /> {dnaFile ? dnaFile.name : "Upload File"}
                      </button>
                      <input id="file-upload" type="file" style={{display: 'none'}} onChange={handleFileUpload} accept=".fasta,.txt" />
                   </div>
                   <textarea 
                    placeholder="Alternatively, paste raw DNA sequence here (ATCG)..." 
                    rows={6}
                    value={dnaInput}
                    onChange={e => {setDnaInput(e.target.value); if(e.target.value) setDnaFile(null);}}
                   ></textarea>
                   <button 
                    className="btn-primary" 
                    style={{width: '100%', marginTop: '10px'}}
                    onClick={runAnalysis}
                    disabled={loading}
                   >
                    {loading ? "Processing..." : "Generate Clinical Analysis"}
                    <ChevronRight size={18} />
                   </button>
                   {error && (
                     <div style={{color: 'var(--accent-red)', marginTop: '10px', display: 'flex', alignItems: 'center', gap: '8px', fontSize: '0.85rem'}}>
                       <AlertCircle size={16} /> {error}
                     </div>
                   )}
                </div>
              </div>

              <div>
                <div className="card" style={{height: '100%'}}>
                  <h3 className="section-title">Platform Scope</h3>
                  <div style={{display: 'flex', flexDirection: 'column', gap: '1rem'}}>
                    <div style={{display: 'flex', gap: '15px'}}>
                      <div className="status-pill status-normal" style={{padding: '12px'}}><Stethoscope size={24}/></div>
                      <div>
                        <h4 style={{fontSize: '0.9rem', marginBottom: '4px'}}>Clinical Grade SCD Detection</h4>
                        <p style={{color: 'var(--text-secondary)', fontSize: '0.8rem'}}>Our transformer-based engine specifically targets the HBB gene locus to identify Glu6Val mutations with high precision.</p>
                      </div>
                    </div>
                    <div style={{display: 'flex', gap: '15px'}}>
                        <div className="status-pill status-carrier" style={{padding: '12px'}}><ShieldCheck size={24}/></div>
                        <div>
                          <h4 style={{fontSize: '0.9rem', marginBottom: '4px'}}>Probabilistic Analysis</h4>
                          <p style={{color: 'var(--text-secondary)', fontSize: '0.8rem'}}>Results are never deterministic. We provide statistical confidence scores based on BERT-Genomics alignment.</p>
                        </div>
                    </div>
                  </div>
                </div>
              </div>
            </motion.div>
          )}

          {activeTab === 'report' && data && (
            <motion.div 
               key="report"
               initial={{ opacity: 0, y: 20 }}
               animate={{ opacity: 1, y: 0 }}
               exit={{ opacity: 0, y: -20 }}
            >
              <div ref={reportRef} className="card animate-fade-in" style={{position: 'relative'}}>
                <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '2rem'}}>
                  <div>
                    <h2 style={{fontSize: '1.75rem', fontWeight: 800}}>SCD Clinical Genomic Report</h2>
                    <p className="metric-label" style={{marginTop: '4px'}}>Report ID: SCD-{Math.random().toString(36).substr(2, 9).toUpperCase()}</p>
                  </div>
                  <button className="btn-primary" onClick={exportPDF} disabled={generatingPDF}>
                    {generatingPDF ? <Activity className="animate-spin" size={18} /> : <Download size={18} />}
                    {generatingPDF ? "Processing..." : "Export PDF"}
                  </button>
                </div>

                <div className="grid-3">
                  <div className="card metric-card">
                    <div className="metric-label">BP Length</div>
                    <div className="metric-value">{data.metrics.length}</div>
                  </div>
                  <div className="card metric-card">
                    <div className="metric-label">GC Content</div>
                    <div className="metric-value">{data.metrics.gc_content}%</div>
                  </div>
                  <div className="card metric-card">
                    <div className="metric-label">Analysis Confidence</div>
                    <div className="metric-value">{data.model_prediction.confidence}%</div>
                  </div>
                </div>

                <div className="card" style={{marginTop: '1rem', border: `1px solid ${data.analysis.classification.includes('SCD') ? 'var(--accent-red)' : data.analysis.classification.includes('Carrier') ? 'var(--accent-yellow)' : 'var(--accent-mint)'}`}}>
                   <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
                     <div>
                       <h3 className="section-title">Case Classification</h3>
                       <p style={{color: 'var(--text-secondary)'}}>Detected condition based on genomic evidence</p>
                     </div>
                     <div className={`status-pill ${data.analysis.classification.includes('SCD') ? 'status-scd' : data.analysis.classification.includes('Carrier') ? 'status-carrier' : 'status-normal'}`} style={{fontSize: '1.2rem', padding: '10px 20px'}}>
                        {data.analysis.classification}
                     </div>
                   </div>
                </div>

                <DNAVisualizer sequence={dnaInput || "Sequence data processed from file."} positions={data.analysis.positions} />

                <div className="grid-2">
                   <div className="card">
                     <h3 className="section-title">Clinical Interpretation</h3>
                     <p style={{fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: '1.5'}}>
                        {data.report.clinical_interpretation.biological_impact}
                        <br /><br />
                        {data.report.clinical_interpretation.hemoglobin_impact}
                     </p>
                   </div>
                   <div className="card">
                     <h3 className="section-title">Mutation Detail</h3>
                     <table>
                       <thead>
                         <tr>
                            <th>Position</th>
                            <th>Normal</th>
                            <th>Detected</th>
                            <th>Status</th>
                         </tr>
                       </thead>
                       <tbody>
                          {data.report.mutation_analysis.map((m, i) => (
                            <tr key={i}>
                              <td>{m.position}</td>
                              <td>{m.normal}</td>
                              <td>{m.detected}</td>
                              <td><span className={m.status.includes('Found') ? 'status-pill status-scd' : 'status-pill status-normal'}>{m.status}</span></td>
                            </tr>
                          ))}
                       </tbody>
                     </table>
                   </div>
                </div>

                <div className="card" style={{background: 'rgba(255, 77, 77, 0.05)', borderColor: 'rgba(255, 77, 77, 0.2)'}}>
                  <p className="metric-label" style={{color: 'var(--accent-red)', marginBottom: '5px'}}>Clinical Disclaimer</p>
                  <p style={{fontSize: '0.8rem', color: 'var(--text-secondary)'}}>{data.report.mandatory_disclaimer}</p>
                </div>
              </div>
            </motion.div>
          )}

          {activeTab === 'insights' && data && (
            <motion.div 
               key="insights"
               initial={{ opacity: 0, scale: 0.98 }}
               animate={{ opacity: 1, scale: 1 }}
               exit={{ opacity: 0, scale: 0.98 }}
            >
              <div className="grid-2">
                <div className="card">
                   <h3 className="section-title">AI Knowledge Mapping</h3>
                   <div style={{display: 'flex', flexDirection: 'column', gap: '1rem'}}>
                      {data.report.future_risk.map((risk, i) => (
                        <div key={i} className="card" style={{marginBottom: 0, background: 'rgba(255,255,255,0.02)'}}>
                          <div style={{display: 'flex', justifyContent: 'space-between', marginBottom: '10px'}}>
                            <span style={{fontWeight: 600}}>{risk.factor}</span>
                            <span style={{color: 'var(--accent-cyan)'}}>{risk.probability}%</span>
                          </div>
                          <div style={{width: '100%', height: '4px', background: 'rgba(255,255,255,0.1)', borderRadius: '2px'}}>
                            <div style={{width: `${risk.probability}%`, height: '100%', background: 'var(--accent-cyan)', borderRadius: '2px'}}></div>
                          </div>
                          <p style={{fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '10px'}}>{risk.notes}</p>
                        </div>
                      ))}
                   </div>
                </div>

                <div className="card">
                  <h3 className="section-title">Wellness & Lifestyle Strategy</h3>
                  <div className="grid-2" style={{gap: '10px'}}>
                    {data.report.lifestyle_diet.map((item, i) => (
                      <div key={i} className="card" style={{marginBottom: 0, background: 'rgba(0, 209, 255, 0.03)', border: '1px solid rgba(0, 209, 255, 0.1)'}}>
                        <div style={{fontWeight: 700, fontSize: '0.8rem', color: 'var(--accent-cyan)', textTransform: 'uppercase', marginBottom: '8px'}}>{item.category}</div>
                        <p style={{fontWeight: 600, fontSize: '0.9rem', marginBottom: '4px'}}>{item.recommendation}</p>
                        <p style={{fontSize: '0.75rem', color: 'var(--text-secondary)'}}>{item.reason}</p>
                      </div>
                    ))}
                  </div>
                  <div className="card" style={{marginTop: '1.5rem', background: 'rgba(0, 255, 157, 0.03)', border: '1px solid rgba(0, 255, 157, 0.1)'}}>
                     <h3 className="section-title" style={{color: 'var(--accent-mint)', fontSize: '1rem'}}>Recommended Interventions</h3>
                     <ul style={{listStyle: 'none'}}>
                        {data.report.clinical_recommendations.map((rec, i) => (
                          <li key={i} style={{padding: '8px 0', borderBottom: '1px solid rgba(255,255,255,0.05)', display: 'flex', justifyContent: 'space-between', fontSize: '0.85rem'}}>
                            <span>{rec.action}</span>
                            <span className={`status-pill ${rec.priority === 'High' ? 'status-scd' : 'status-normal'}`}>{rec.priority}</span>
                          </li>
                        ))}
                     </ul>
                  </div>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </main>
    </div>
    </>
  );
}

export default App;
