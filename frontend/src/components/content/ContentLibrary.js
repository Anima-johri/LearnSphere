import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { contentAPI } from '../../services/api';
import Summarizer from './Summarizer';
import FlashcardViewer from './FlashcardViewer';

const ContentLibrary = () => {
    const [contents, setContents] = useState([]);
    const [loading, setLoading] = useState(true);
    const [selectedContent, setSelectedContent] = useState(null);
    const [viewMode, setViewMode] = useState(null); // 'summary', 'flashcards', 'full'
    const navigate = useNavigate();

    useEffect(() => {
        loadLibrary();
    }, []);

    const loadLibrary = async () => {
        try {
            const response = await contentAPI.getLibrary();
            setContents(response.data.contents);
        } catch (err) {
            console.error('Failed to load library:', err);
        } finally {
            setLoading(false);
        }
    };

    const handleViewContent = async (content) => {
        try {
            const response = await contentAPI.getContent(content.id);
            setSelectedContent(response.data);
            setViewMode('full');
        } catch (err) {
            console.error('Failed to load content:', err);
        }
    };

    const handleViewSummary = async (content) => {
        try {
            const response = await contentAPI.getContent(content.id);
            setSelectedContent(response.data);
            setViewMode('summary');
        } catch (err) {
            console.error('Failed to load content:', err);
        }
    };

    const handleViewFlashcards = async (content) => {
        try {
            const response = await contentAPI.getContent(content.id);
            setSelectedContent(response.data);
            setViewMode('flashcards');
        } catch (err) {
            console.error('Failed to load content:', err);
        }
    };

    const closeViewer = () => {
        setSelectedContent(null);
        setViewMode(null);
        loadLibrary(); // Reload to get updated data
    };

    if (selectedContent && viewMode === 'summary') {
        return <Summarizer content={selectedContent} onClose={closeViewer} />;
    }

    if (selectedContent && viewMode === 'flashcards') {
        return <FlashcardViewer content={selectedContent} onClose={closeViewer} />;
    }

    if (selectedContent && viewMode === 'full') {
        return (
            <div className="content-viewer">
                <div className="viewer-header">
                    <h2>{selectedContent.title}</h2>
                    <button onClick={closeViewer} className="btn-close">✕</button>
                </div>
                <div className="viewer-content">
                    <pre>{selectedContent.original_text}</pre>
                </div>
            </div>
        );
    }

    return (
        <div className="content-library">
            <div className="library-header">
                <div>
                    <h2>Content Library</h2>
                    <p>Manage your uploaded learning materials</p>
                </div>
                <button
                    onClick={() => navigate('/content/upload')}
                    className="btn-primary"
                >
                    + Upload Content
                </button>
            </div>

            {loading ? (
                <div className="loading">Loading your library...</div>
            ) : contents.length === 0 ? (
                <div className="empty-state">
                    <div className="empty-icon">📚</div>
                    <h3>No content yet</h3>
                    <p>Upload your first document to get started</p>
                    <button
                        onClick={() => navigate('/content/upload')}
                        className="btn-primary"
                    >
                        Upload Content
                    </button>
                </div>
            ) : (
                <div className="content-grid">
                    {contents.map(content => (
                        <div key={content.id} className="content-card">
                            <div className="content-card-header">
                                <span className="content-type-badge">
                                    {content.content_type.toUpperCase()}
                                </span>
                                <span className="content-date">
                                    {new Date(content.created_at).toLocaleDateString()}
                                </span>
                            </div>

                            <h3 className="content-title">{content.title}</h3>

                            <div className="content-stats">
                                {content.has_summary && (
                                    <span className="stat-badge">✓ Summarized</span>
                                )}
                                {content.has_flashcards && (
                                    <span className="stat-badge">
                                        {content.flashcard_count} Flashcards
                                    </span>
                                )}
                            </div>

                            <div className="content-actions">
                                <button
                                    onClick={() => handleViewContent(content)}
                                    className="btn-secondary btn-sm"
                                >
                                    View Full Text
                                </button>

                                {content.has_summary ? (
                                    <button
                                        onClick={() => handleViewSummary(content)}
                                        className="btn-secondary btn-sm"
                                    >
                                        View Summary
                                    </button>
                                ) : (
                                    <button
                                        onClick={() => handleViewSummary(content)}
                                        className="btn-secondary btn-sm"
                                    >
                                        Generate Summary
                                    </button>
                                )}

                                {content.has_flashcards ? (
                                    <button
                                        onClick={() => handleViewFlashcards(content)}
                                        className="btn-primary btn-sm"
                                    >
                                        Study Flashcards
                                    </button>
                                ) : (
                                    <button
                                        onClick={() => handleViewFlashcards(content)}
                                        className="btn-primary btn-sm"
                                    >
                                        Generate Flashcards
                                    </button>
                                )}
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
};

export default ContentLibrary;