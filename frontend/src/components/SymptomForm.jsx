import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Activity, Upload, Loader } from 'lucide-react';
import axios from 'axios';

const API_URL = 'http://localhost:8000';

export default function SymptomForm({ onResult }) {
  const [formData, setFormData] = useState({
    symptoms: '',
    duration: 'Less than 24 hours',
    severity_level: '5',
    location: '',
    notes: ''
  });
  const [file, setFile] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!formData.symptoms) return;
    
    setIsSubmitting(true);
    
    const submitData = new FormData();
    submitData.append('symptoms', formData.symptoms);
    submitData.append('duration', formData.duration);
    submitData.append('severity_level', formData.severity_level);
    submitData.append('location', formData.location || 'Not specified');
    submitData.append('notes', formData.notes || 'None');
    if (file) {
      submitData.append('image', file);
    }
    
    try {
      const response = await axios.post(`${API_URL}/api/symptoms`, submitData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      onResult(response.data);
    } catch (error) {
      console.error(error);
      onResult({
        response: 'Error connecting to medical backend. Please try again.',
        agent: 'error',
        severity: 'unknown'
      });
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="content-area">
      <motion.div 
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.5 }}
        className="form-container"
      >
        <div className="form-header">
          <h2>Symptom Analysis</h2>
          <p>Describe your symptoms for a preliminary multi-agent assessment.</p>
        </div>
        
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Describe your symptoms</label>
            <textarea
              className="form-textarea"
              placeholder="E.g., I have been having severe headaches, nausea, and blurry vision..."
              value={formData.symptoms}
              onChange={(e) => setFormData({...formData, symptoms: e.target.value})}
              required
            />
          </div>
          
          <div className="form-row">
            <div className="form-group">
              <label>Duration</label>
              <select 
                className="form-select"
                value={formData.duration}
                onChange={(e) => setFormData({...formData, duration: e.target.value})}
              >
                <option>Less than 24 hours</option>
                <option>1-3 days</option>
                <option>4-7 days</option>
                <option>1-2 weeks</option>
                <option>2-4 weeks</option>
                <option>More than a month</option>
              </select>
            </div>
            
            <div className="form-group">
              <label>Pain Severity (1-10)</label>
              <div style={{ display: 'flex', alignItems: 'center', gap: '15px' }}>
                <input 
                  type="range" 
                  min="1" max="10" 
                  style={{ flex: 1, accentColor: '#00D4AA' }}
                  value={formData.severity_level}
                  onChange={(e) => setFormData({...formData, severity_level: e.target.value})}
                />
                <span style={{ fontWeight: 'bold', color: '#00D4AA', width: '20px' }}>
                  {formData.severity_level}
                </span>
              </div>
            </div>
          </div>
          
          <div className="form-row">
            <div className="form-group">
              <label>Body Location (optional)</label>
              <input 
                type="text" 
                className="form-input" 
                placeholder="E.g., Lower back, head, throat"
                value={formData.location}
                onChange={(e) => setFormData({...formData, location: e.target.value})}
              />
            </div>
            
            <div className="form-group">
              <label>Additional Notes (optional)</label>
              <input 
                type="text" 
                className="form-input" 
                placeholder="E.g., Worse at night, after eating"
                value={formData.notes}
                onChange={(e) => setFormData({...formData, notes: e.target.value})}
              />
            </div>
          </div>
          
          <div className="form-group" style={{ 
            border: '2px dashed rgba(0, 212, 170, 0.3)', 
            padding: '1.5rem', 
            borderRadius: '8px',
            textAlign: 'center',
            background: 'rgba(0, 212, 170, 0.02)'
          }}>
            <label style={{ cursor: 'pointer', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '10px' }}>
              <Upload size={30} color="#00D4AA" />
              <span>{file ? file.name : 'Upload Image (Optional for skin conditions, etc)'}</span>
              <input 
                type="file" 
                style={{ display: 'none' }} 
                accept="image/*"
                onChange={(e) => setFile(e.target.files[0])}
              />
            </label>
          </div>
          
          <button type="submit" className="submit-btn" disabled={isSubmitting || !formData.symptoms}>
            {isSubmitting ? (
              <><Loader className="spin" size={20} /> Analyzing with Gemini...</>
            ) : (
              <><Activity size={20} /> Analyze Symptoms</>
            )}
          </button>
        </form>
      </motion.div>
    </div>
  );
}
