import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Pill, Plus, X, ShieldAlert, Loader } from 'lucide-react';
import axios from 'axios';

const API_URL = 'http://localhost:8000';

export default function DrugChecker({ onResult }) {
  const [drugs, setDrugs] = useState(['', '']);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const addDrug = () => {
    if (drugs.length < 5) {
      setDrugs([...drugs, '']);
    }
  };

  const removeDrug = (index) => {
    if (drugs.length > 2) {
      const newDrugs = [...drugs];
      newDrugs.splice(index, 1);
      setDrugs(newDrugs);
    }
  };

  const updateDrug = (index, value) => {
    const newDrugs = [...drugs];
    newDrugs[index] = value;
    setDrugs(newDrugs);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const validDrugs = drugs.filter(d => d.trim().length > 0);
    if (validDrugs.length < 2) return;
    
    setIsSubmitting(true);
    
    try {
      const response = await axios.post(`${API_URL}/api/drugs`, { drugs: validDrugs });
      onResult(response.data);
    } catch (error) {
      onResult({
        response: 'Error connecting to medical backend. Please try again.',
        agent: 'error',
        severity: 'unknown'
      });
    } finally {
      setIsSubmitting(false);
    }
  };

  const hasEnoughDrugs = drugs.filter(d => d.trim().length > 0).length >= 2;

  return (
    <div className="content-area">
      <motion.div 
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.5 }}
        className="form-container"
        style={{ maxWidth: '600px' }}
      >
        <div className="form-header">
          <h2>Drug Interaction Checker</h2>
          <p>Check for potential interactions between multiple medications.</p>
        </div>
        
        <form onSubmit={handleSubmit}>
          {drugs.map((drug, index) => (
            <motion.div 
              key={index} 
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              className="form-group" 
              style={{ display: 'flex', gap: '10px' }}
            >
              <div style={{ flex: 1, position: 'relative' }}>
                <span style={{ position: 'absolute', left: '12px', top: '12px', color: '#64748B' }}>
                  <Pill size={18} />
                </span>
                <input 
                  type="text" 
                  className="form-input" 
                  placeholder={`Medication ${index + 1} (e.g., Aspirin)`}
                  style={{ paddingLeft: '2.5rem' }}
                  value={drug}
                  onChange={(e) => updateDrug(index, e.target.value)}
                  required={index < 2}
                />
              </div>
              {drugs.length > 2 && (
                <button 
                  type="button" 
                  onClick={() => removeDrug(index)}
                  style={{ background: 'rgba(239, 68, 68, 0.2)', border: 'none', borderRadius: '8px', width: '45px', color: '#EF4444', cursor: 'pointer' }}
                >
                  <X size={20} style={{ margin: '0 auto' }} />
                </button>
              )}
            </motion.div>
          ))}
          
          {drugs.length < 5 && (
            <button 
              type="button"
              onClick={addDrug}
              style={{ 
                background: 'transparent', 
                border: '1px dashed #64748B', 
                color: '#94A3B8',
                padding: '0.8rem',
                width: '100%',
                borderRadius: '8px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '8px',
                cursor: 'pointer',
                marginBottom: '1.5rem'
              }}
            >
              <Plus size={16} /> Add another medication
            </button>
          )}
          
          <button type="submit" className="submit-btn" disabled={isSubmitting || !hasEnoughDrugs}>
            {isSubmitting ? (
              <><Loader className="spin" size={20} /> Checking Database...</>
            ) : (
              <><ShieldAlert size={20} /> Check Interactions</>
            )}
          </button>
        </form>
      </motion.div>
    </div>
  );
}
