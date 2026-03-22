import React, { useState, useEffect } from 'react';
import { contentAPI } from '../../services/api';
import './Summarizer.css';

const Summarizer = ({ content, onClose }) => {
    const [summary, setSummary] = useState(content?.summary || '');
    const [loading, setLoading] = useState(false);
    const [depth, setDepth] = useState('medium');
    const [progress, setProgress] = useState(0);

    // Effect to handle the progress bar animation when loading starts
    useEffect(() => {
        let interval;
        if (loading) {
            setProgress(0);
            interval = setInterval(() => {
                setProgress((prev) => {
                    if (prev >= 95) return prev; // Cap at 95% until done
                    return prev + 5;
                });
            }, 1000); // Moves every second to show life
        } else {
            setProgress(0);
        }
        return () => clearInterval(interval);
    }, [loading]);

    const handleGenerate = async () => {
        if (!content?.id) return;
        
        setLoading(true);
        setSummary('');
        
        try {
            // FIXED: Using 'summarize' to match your api.js 
            // FIXED: Sending 'depth' as 'length' to match your api.js
            const response = await contentAPI.summarize(content.id, depth);
            
            setProgress(100);
            setTimeout(() => {
                setSummary(response.data.summary);
                setLoading(false);
            }, 600);
            
        } catch (err) {
            console.error('Failed to generate summary:', err);
            setLoading(false);
            setSummary("Error: Connection failed. Please check if the backend is running.");
        }
    };

    return (
        <div className="summarizer-container">
            <div className="summarizer-header">
                <h2>{content?.title || 'Document Insights'}</h2>
                <button onClick={onClose} className="btn-close">✕</button>
            </div>

            <div className="summarizer-controls">
                <div className="depth-group">
                    {['simple', 'medium', 'detailed'].map((d) => (
                        <button 
                            key={d}
                            className={`depth-btn ${depth === d ? 'active' : ''}`}
                            onClick={() => setDepth(d)}
                            disabled={loading}
                        >
                            {d.charAt(0).toUpperCase() + d.slice(1)}
                        </button>
                    ))}
                </div>
                <button onClick={handleGenerate} disabled={loading} className="action-btn">
                    {loading ? 'Scanning...' : 'Generate Insights'}
                </button>
            </div>

            {/* MANDATORY PROGRESS BAR - Always renders when loading is true */}
            <div className={`progress-section ${loading ? 'visible' : 'hidden'}`}>
                <div className="progress-bar-bg">
                    <div 
                        className="progress-bar-fill" 
                        style={{ width: `${progress}%` }}
                    ></div>
                </div>
                <span className="progress-status">
                    {progress < 100 ? `Analyzing 300+ Pages: ${progress}%` : 'Analysis Complete!'}
                </span>
            </div>

            <div className={`summary-content ${loading ? 'content-loading' : ''}`}>
                {summary || (!loading && "Analyze this document to see detailed insights.")}
            </div>
        </div>
    );
};

export default Summarizer;