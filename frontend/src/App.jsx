import React, { useState, useEffect } from 'react';
import { MessageSquare, Activity, ShieldAlert, HeartPulse, BrainCircuit, ActivitySquare } from 'lucide-react';
import ChatInterface from './components/ChatInterface';
import SymptomForm from './components/SymptomForm';
import DrugChecker from './components/DrugChecker';
import axios from 'axios';

const API_URL = 'http://localhost:8000';

function App() {
  const [activeMode, setActiveMode] = useState('chat');
  const [docCount, setDocCount] = useState(0);
  
  // Custom states for form results pushing to chat
  const [chatKey, setChatKey] = useState(0); 

  useEffect(() => {
    // Fetch metrics from backend
    axios.get(`${API_URL}/`)
      .then(res => setDocCount(res.data.documents || 0))
      .catch(err => console.error("Could not fetch documents", err));
  }, []);

  const handleFormResult = (result) => {
    // When a form submits, we could switch to chat and push the result
    // For now, in a simple implementation, it could just alert or handle locally.
    // We will simulate it by showing an alert for now, or just keeping the result in the form.
    alert(result.response);
  };

  return (
    <div className="app-container">
      {/* Premium Sidebar */}
      <aside className="sidebar">
        <div className="brand">
          <HeartPulse size={32} className="brand-icon" />
          <div className="brand-text">
            <h1>MedAssist AI</h1>
            <p>Clinical-Grade Intelligence</p>
          </div>
        </div>
        
        <nav className="nav-menu">
          <div 
            className={`nav-item ${activeMode === 'chat' ? 'active' : ''}`}
            onClick={() => setActiveMode('chat')}
          >
            <MessageSquare size={20} />
            <span>Medical Chat</span>
          </div>
          
          <div 
            className={`nav-item ${activeMode === 'symptom' ? 'active' : ''}`}
            onClick={() => setActiveMode('symptom')}
          >
            <Activity size={20} />
            <span>Symptom Analysis</span>
          </div>
          
          <div 
            className={`nav-item ${activeMode === 'drug' ? 'active' : ''}`}
            onClick={() => setActiveMode('drug')}
          >
            <ShieldAlert size={20} />
            <span>Drug Interactions</span>
          </div>
        </nav>
        
        <div style={{ marginTop: 'auto', paddingTop: '2rem', borderTop: '1px solid rgba(148, 163, 184, 0.1)' }}>
          <div style={{ fontSize: '0.75rem', color: '#64748B', textAlign: 'center' }}>
            <p>Multi-Agent Architecture</p>
            <p>Gemini 2.5 Flash</p>
            <p style={{ marginTop: '5px' }}>v2.0 (React Build)</p>
          </div>
        </div>
      </aside>

      {/* Main Area */}
      <main className="main-content">
        {/* Top Dashboard Metrics */}
        <header className="top-bar">
          <div style={{ color: '#E2E8F0', fontWeight: '600' }}>
            {activeMode === 'chat' && '💬 AI Medical Chat'}
            {activeMode === 'symptom' && '🔬 Symptom Analyzer'}
            {activeMode === 'drug' && '💊 Drug Interaction Checker'}
          </div>
          
          <div className="metrics-container">
            <div className="metric-pill">
              <ActivitySquare size={16} color="#00D4AA" />
              <span className="metric-val">{docCount}</span>
              <span className="metric-label">Documents</span>
            </div>
            <div className="metric-pill">
              <BrainCircuit size={16} color="#8B5CF6" />
              <span className="metric-val">4</span>
              <span className="metric-label">Agents</span>
            </div>
          </div>
        </header>

        {/* Dynamic Content */}
        {activeMode === 'chat' && <ChatInterface key={chatKey} />}
        {activeMode === 'symptom' && <SymptomForm onResult={handleFormResult} />}
        {activeMode === 'drug' && <DrugChecker onResult={handleFormResult} />}
      </main>
    </div>
  );
}

export default App;
