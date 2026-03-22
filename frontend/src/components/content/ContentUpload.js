import React, { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { contentAPI } from '../../services/api';
import './ContentUpload.css';

const ContentUpload = () => {
    const [title, setTitle] = useState('');
    const [file, setFile] = useState(null);
    const [loading, setLoading] = useState(false);
    const [isDragging, setIsDragging] = useState(false); // New state for visual feedback
    const navigate = useNavigate();
    const fileInputRef = useRef(null);

    // 1. Handle the "Drop" event
    const handleDrop = (e) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDragging(false);

        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            setFile(e.dataTransfer.files[0]);
        }
    };

    // 2. Handle Drag Over (Must prevent default to allow drop)
    const handleDragOver = (e) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDragging(true);
    };

    const handleDragLeave = (e) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDragging(false);
    };

    const handleFileChange = (e) => {
        if (e.target.files[0]) {
            setFile(e.target.files[0]);
        }
    };

    const handleUpload = async () => {
        if (!file || !title) return;
        setLoading(true);
        const formData = new FormData();
        formData.append('file', file);
        formData.append('title', title);

        try {
            await contentAPI.upload(formData);
            navigate('/content'); 
        } catch (err) {
            console.error("Upload failed", err);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="upload-page-wrapper">
            <div className="upload-bento-card">
                <div className="upload-header">
                    <h1>Upload Learning Material</h1>
                    <p>Upload PDFs or text files to summarize and create flashcards</p>
                </div>

                <div className="upload-input-group">
                    <label className="input-label">Title</label>
                    <input 
                        className="bento-input-field"
                        type="text" 
                        placeholder="e.g., Chapter 5 - Linear Algebra"
                        value={title}
                        onChange={(e) => setTitle(e.target.value)}
                    />
                </div>

                <div className="upload-input-group">
                    {/* The Active Drop Zone */}
                    <div 
                        className={`bento-drop-box-container ${isDragging ? 'dragging' : ''} ${file ? 'has-file' : ''}`}
                        onDragOver={handleDragOver}
                        onDragLeave={handleDragLeave}
                        onDrop={handleDrop}
                        onClick={() => fileInputRef.current.click()}
                    >
                        <input 
                            type="file" 
                            hidden 
                            ref={fileInputRef}
                            onChange={handleFileChange} 
                            accept=".pdf,.txt" 
                        />
                        
                        <div className="folder-icon-bg">{file ? '✅' : '📂'}</div>
                        
                        <div className="drop-box-text">
                            <span className="main-instruction">
                                {file ? file.name : 'Drag and drop your file here'}
                            </span>
                            <span className="sub-instruction">
                                {file ? 'File attached successfully' : 'or click to browse'}
                            </span>
                            <p className="file-limit-info">Supported: PDF, TXT (Max 10MB)</p>
                        </div>
                    </div>
                </div>

                <div className="upload-footer-actions">
                    <button className="btn-cancel-ghost" onClick={() => navigate(-1)}>Cancel</button>
                    <button 
                        className="btn-bento-upload-action" 
                        onClick={handleUpload}
                        disabled={!file || !title || loading}
                    >
                        {loading ? 'Processing...' : 'Upload'}
                    </button>
                </div>
            </div>
        </div>
    );
};

export default ContentUpload;