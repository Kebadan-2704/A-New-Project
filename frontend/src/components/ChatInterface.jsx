import React, { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Send, User, Bot, AlertTriangle, ChevronDown, ChevronUp } from 'lucide-react';
import axios from 'axios';

const API_URL = 'http://localhost:8000';

export default function ChatInterface() {
  const [messages, setMessages] = useState([
    {
      id: 'welcome',
      role: 'assistant',
      content: 'Hello! I am MedAssist AI. Provide your symptoms, ask a medical question, or check drug interactions.',
      agent: 'greeting'
    }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMsg = input.trim();
    setInput('');
    setMessages(prev => [...prev, { id: Date.now().toString(), role: 'user', content: userMsg }]);
    setIsLoading(true);

    try {
      const response = await axios.post(`${API_URL}/api/chat`, { query: userMsg });
      const data = response.data;
      
      setMessages(prev => [...prev, {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: data.response,
        agent: data.agent,
        isEmergency: data.is_emergency,
        severity: data.severity,
        citations: data.citations
      }]);
    } catch (error) {
      setMessages(prev => [...prev, {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: 'I encountered an error connecting to the medical core. Please try again.',
        agent: 'error'
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  const getAgentLabel = (agent) => {
    const labels = {
      qa: 'Medical Q&A Agent',
      symptom: 'Symptom Analyzer',
      drug: 'Drug Interaction Agent',
      triage: 'Emergency Triage',
      greeting: 'Greeting'
    };
    return labels[agent] || 'AI Agent';
  };

  return (
    <>
      <div className="content-area">
        <div className="messages-container">
          <AnimatePresence initial={false}>
            {messages.map((msg) => (
              <motion.div
                key={msg.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.4 }}
                className={`message ${msg.role}`}
              >
                <div className={`avatar ${msg.role}`}>
                  {msg.role === 'user' ? <User size={20} /> : <Bot size={20} />}
                </div>
                
                <div style={{ flex: 1 }}>
                  {msg.isEmergency && (
                    <motion.div 
                      initial={{ scale: 0.9, opacity: 0 }}
                      animate={{ scale: 1, opacity: 1 }}
                      className="emergency-banner"
                    >
                      <AlertTriangle className="emergency-icon" size={24} />
                      <div>
                        <h3 style={{ margin: 0, color: '#FCA5A5' }}>EMERGENCY DETECTED</h3>
                        <p style={{ margin: 0, fontSize: '0.9rem', color: '#FECACA' }}>
                          Please call emergency services immediately.
                        </p>
                      </div>
                    </motion.div>
                  )}
                  
                  <div className="message-content">
                    {msg.role === 'assistant' && msg.agent && (
                      <div className="badge-container">
                        <span className={`agent-badge agent-${msg.agent}`}>
                          {getAgentLabel(msg.agent)}
                        </span>
                        {msg.severity && msg.severity !== 'unknown' && msg.severity !== 'low' && (
                          <span className={`severity-badge severity-${msg.severity}`}>
                            {msg.severity} SEVERITY
                          </span>
                        )}
                      </div>
                    )}
                    
                    <div dangerouslySetInnerHTML={{ __html: msg.content.replace(/\n/g, '<br/>') }} />
                    
                    {msg.citations && msg.citations.length > 0 && (
                      <CitationBlock citations={msg.citations} />
                    )}
                  </div>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>
          
          {isLoading && (
            <div className="message assistant">
              <div className="avatar assistant"><Bot size={20} /></div>
              <div className="message-content" style={{ padding: '0.8rem 1.2rem' }}>
                <div className="typing-indicator">
                  <div className="type-dot"></div>
                  <div className="type-dot"></div>
                  <div className="type-dot"></div>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
      </div>
      
      <div className="input-area">
        <form onSubmit={handleSubmit} className="chat-input-wrapper">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask a medical question, describe symptoms, or check drugs..."
            className="chat-input"
            disabled={isLoading}
          />
          <button type="submit" className="send-btn" disabled={!input.trim() || isLoading}>
            <Send size={18} />
          </button>
        </form>
      </div>
    </>
  );
}

function CitationBlock({ citations }) {
  const [isOpen, setIsOpen] = useState(false);
  
  return (
    <div className="citations-wrapper">
      <button onClick={() => setIsOpen(!isOpen)} className="citations-toggle">
        {isOpen ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
        Sources & Citations
      </button>
      
      <AnimatePresence>
        {isOpen && (
          <motion.ul 
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="citations-list"
          >
            {citations.map((c, i) => <li key={i}>{c}</li>)}
          </motion.ul>
        )}
      </AnimatePresence>
    </div>
  );
}
