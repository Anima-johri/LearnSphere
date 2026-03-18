import React, { useState } from 'react';
import { contentAPI } from '../../services/api';

const Summarizer = ({ content, onClose }) => {
    const [length, setLength] = useState(content.summary_length || 'medium');
    const [summary, setSummary] = useState(content.summary || '');
    const [loading, setLoading] = useState(false);

    const handleGenerate = async () => {
        setLoading(true);
        try {
            const response = await contentAPI.summarize(content.id, length);
            setSummary(response.data.summary);
        } catch (err) {
            console.error('Failed to generate summary:', err);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="summarizer-container">
            <div className="summarizer-header">
                <h2>{content.title}</h2>
                <button onClick={onClose} className="btn-close">✕</button>
            </div>

            <div className="summarizer-controls">
                <div className="length-selector">
                    <label>Summary Length:</label>
                    <select value={length} onChange={(e) => setLength(e.target.value)}>
                        <option value="short">Short (Quick overview)</option>
                        <option value="medium">Medium (Balanced)</option>
                        <option value="detailed">Detailed (Comprehensive)</option>
                    </select>
                </div>
                <button
                    onClick={handleGenerate}
                    disabled={loading}
                    className="btn-primary"
                >
                    {loading ? 'Generating...' : summary ? 'Regenerate' : 'Generate Summary'}
                </button>
            </div>

            {summary ? (
                <div className="summary-content">
                    <h3>Summary</h3>
                    <div className="summary-text">{summary}</div>
                </div>
            ) : (
                <div className="summary-placeholder">
                    <p>No summary generated yet. Click "Generate Summary" to create one.</p>
                </div>
            )}
        </div>
    );
};

export default Summarizer;