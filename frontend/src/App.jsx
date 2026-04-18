import React, { useState, useEffect } from 'react';

const App = () => {
  const [targetName, setTargetName] = useState('');
  const [investigations, setInvestigations] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [logs, setLogs] = useState([]);

  // Mock API Base URL
  const API_BASE = 'http://localhost:8000';

  const startScan = async () => {
    if (!targetName) return;
    try {
      const res = await fetch(`${API_BASE}/investigate/${targetName}`, { method: 'POST' });
      const data = await res.json();
      setSelectedId(data.id);
      fetchInvestigations();
    } catch (e) {
      console.error("Failed to start scan", e);
    }
  };

  const fetchInvestigations = async () => {
    try {
      const res = await fetch(`${API_BASE}/investigations`);
      const data = await res.json();
      setInvestigations(data);
    } catch (e) {
      console.error("Failed to fetch", e);
    }
  };

  useEffect(() => {
    fetchInvestigations();
    const interval = setInterval(fetchInvestigations, 5000);
    return () => clearInterval(interval);
  }, []);

  const selected = investigations.find(i => i.id === selectedId) || investigations[0];

  return (
    <div className="dashboard-container">
      <div className="main-content">
        <header className="header">
          <div className="logo">BEAST-SCRAPER // INTELLIGENCE</div>
          <div className="search-bar">
            <input 
              type="text" 
              placeholder="Enter Target Name (Person or Entity)..." 
              value={targetName}
              onChange={(e) => setTargetName(e.target.value)}
            />
            <button className="btn-primary" onClick={startScan}>INITIALIZE BEAST SCAN</button>
          </div>
        </header>

        {selected ? (
          <div className="report-workspace">
            <div className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem' }}>
                <h2 style={{ margin: 0 }}>Investigation: {selected.target_name}</h2>
                <span className={`status-badge status-${selected.status}`}>
                  {selected.status.toUpperCase()}
                </span>
              </div>
              
              {selected.summary_report ? (
                <div className="report-content">
                  <div style={{ backgroundColor: '#064e3b22', padding: '1rem', borderRadius: '0.5rem', borderLeft: '4px solid #10b981', marginBottom: '1rem' }}>
                    <h3 style={{ marginTop: 0, color: '#10b981' }}>Intelligence Summary</h3>
                    <p>{selected.summary_report.profile}</p>
                  </div>
                  
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                    <div className="card" style={{ margin: 0 }}>
                      <h4>Key Findings</h4>
                      <ul>
                        {selected.summary_report.key_findings.map((f, i) => <li key={i}>{f}</li>)}
                      </ul>
                    </div>
                    <div className="card" style={{ margin: 0 }}>
                      <h4>Risk Assessment</h4>
                      <p style={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#10b981' }}>{selected.summary_report.risk_score}</p>
                    </div>
                  </div>
                </div>
              ) : (
                <div style={{ textAlign: 'center', padding: '3rem', color: '#64748b' }}>
                  <div className="spinner"></div>
                  <p>Aggregating fragmented records from public domains...</p>
                </div>
              )}
            </div>

            <div className="card">
              <h3>Signal Sources</h3>
              <div style={{ display: 'flex', gap: '1rem' }}>
                <div style={{ opacity: 0.5 }}>✓ OpenCorporates</div>
                <div style={{ opacity: 0.5 }}>✓ Sec. of State (CA)</div>
                <div style={{ opacity: 0.5 }}>✓ Public News Index</div>
              </div>
            </div>
          </div>
        ) : (
          <div style={{ textAlign: 'center', marginTop: '10rem' }}>
            <h1>Begin New Socioeconomic Study</h1>
            <p style={{ color: '#64748b' }}>Search for any individual or business entity across 15+ real-time public record sources.</p>
          </div>
        )}
      </div>

      <div className="side-panel">
        <h3>Live Processing Console</h3>
        <div className="terminal-box">
          {selected && selected.logs ? selected.logs.map((log, i) => (
            <div key={i} className="log-line">
              <span className="log-ts">[{new Date(log.timestamp).toLocaleTimeString()}]</span>
              <span>{log.message}</span>
            </div>
          )) : (
            <div className="log-line">Waiting for sequence trigger...</div>
          )}
        </div>

        <div className="card" style={{ margin: 0, padding: '1rem' }}>
          <h4>Active Pipelines</h4>
          {investigations.slice(0, 5).map(inv => (
            <div key={inv.id} style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', marginBottom: '0.5rem' }} onClick={() => setSelectedId(inv.id)}>
              <span>{inv.target_name}</span>
              <span className={`status-${inv.status}`}>{inv.status}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default App;
