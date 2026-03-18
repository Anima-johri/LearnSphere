import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { contentAPI } from '../../services/api';

const ContentUpload = () => {
    const [file, setFile] = useState(null);
    const [title, setTitle] = useState('');
    const [uploading, setUploading] = useState(false);
    const [uploadProgress, setUploadProgress] = useState(0);
    const [error, setError] = useState('');
    const [success, setSuccess] = useState('');
    const navigate = useNavigate();

    const handleFileChange = (e) => {
        const selectedFile = e.target.files[0];
        if (selectedFile) {
            // Validate file type
            const validTypes = ['application/pdf', 'text/plain'];
            if (!validTypes.includes(selectedFile.type)) {
                setError('Only PDF and TXT files are allowed');
                setFile(null);
                return;
            }

            // Validate file size (10MB max)
            if (selectedFile.size > 10 * 1024 * 1024) {
                setError('File size must be less than 10MB');
                setFile(null);
                return;
            }

            setFile(selectedFile);
            if (!title) {
                setTitle(selectedFile.name.replace(/\.[^/.]+$/, ''));
            }
            setError('');
        }
    };

    const handleDrop = (e) => {
        e.preventDefault();
        const droppedFile = e.dataTransfer.files[0];
        if (droppedFile) {
            const fakeEvent = { target: { files: [droppedFile] } };
            handleFileChange(fakeEvent);
        }
    };

    const handleDragOver = (e) => {
        e.preventDefault();
    };

    const handleUpload = async () => {
        if (!file) {
            setError('Please select a file');
            return;
        }

        setUploading(true);
        setError('');
        setSuccess('');
        setUploadProgress(0);

        const formData = new FormData();
        formData.append('file', file);
        formData.append('title', title);

        try {
            // Simulate progress (actual progress tracking would need onUploadProgress)
            const progressInterval = setInterval(() => {
                setUploadProgress(prev => Math.min(prev + 10, 90));
            }, 200);

            const response = await contentAPI.upload(formData);
            
            clearInterval(progressInterval);
            setUploadProgress(100);
            setSuccess('File uploaded successfully!');
            
            setTimeout(() => {
                navigate('/content');
            }, 1500);
        } catch (err) {
            setError(err.response?.data?.error || 'Upload failed');
            setUploadProgress(0);
        } finally {
            setUploading(false);
        }
    };

    return (
        <div className="content-upload-container">
            <div className="upload-card">
                <h2>Upload Learning Material</h2>
                <p className="subtitle">Upload PDFs or text files to summarize and create flashcards</p>

                {error && <div className="error-message">{error}</div>}
                {success && <div className="success-message">{success}</div>}

                <div className="form-group">
                    <label htmlFor="title">Title</label>
                    <input
                        id="title"
                        type="text"
                        value={title}
                        onChange={(e) => setTitle(e.target.value)}
                        placeholder="e.g., Chapter 5 - Linear Algebra"
                    />
                </div>

                <div
                    className={`upload-dropzone ${file ? 'has-file' : ''}`}
                    onDrop={handleDrop}
                    onDragOver={handleDragOver}
                >
                    <input
                        type="file"
                        id="file-input"
                        onChange={handleFileChange}
                        accept=".pdf,.txt"
                        style={{ display: 'none' }}
                    />
                    
                    {!file ? (
                        <label htmlFor="file-input" className="upload-label">
                            <div className="upload-icon">📁</div>
                            <p>Drag and drop your file here</p>
                            <p className="upload-hint">or click to browse</p>
                            <p className="upload-formats">Supported: PDF, TXT (Max 10MB)</p>
                        </label>
                    ) : (
                        <div className="file-info">
                            <div className="file-icon">
                                {file.type === 'application/pdf' ? '📄' : '📝'}
                            </div>
                            <div className="file-details">
                                <p className="file-name">{file.name}</p>
                                <p className="file-size">
                                    {(file.size / 1024 / 1024).toFixed(2)} MB
                                </p>
                            </div>
                            <button
                                onClick={() => setFile(null)}
                                className="btn-remove"
                                type="button"
                            >
                                ✕
                            </button>
                        </div>
                    )}
                </div>

                {uploading && (
                    <div className="upload-progress">
                        <div className="progress-bar">
                            <div
                                className="progress-fill"
                                style={{ width: `${uploadProgress}%` }}
                            />
                        </div>
                        <p>{uploadProgress}% uploaded</p>
                    </div>
                )}

                <div className="upload-actions">
                    <button
                        onClick={() => navigate('/content')}
                        className="btn-secondary"
                        disabled={uploading}
                    >
                        Cancel
                    </button>
                    <button
                        onClick={handleUpload}
                        className="btn-primary"
                        disabled={!file || uploading}
                    >
                        {uploading ? 'Uploading...' : 'Upload'}
                    </button>
                </div>
            </div>
        </div>
    );
};

export default ContentUpload;