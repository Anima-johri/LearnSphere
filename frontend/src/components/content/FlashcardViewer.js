import React, { useState } from 'react';
import { contentAPI } from '../../services/api';
import './FlashcardViewer.css';

const FlashcardViewer = ({ content, onClose }) => {
    // Keep your original state and data source 
    const [flashcards, setFlashcards] = useState(content?.flashcards || []);
    const [activeIndex, setActiveIndex] = useState(null);
    const [modalFlipped, setModalFlipped] = useState(false);
    const [loading, setLoading] = useState(false);

    // Keep your original generation logic 
    const handleGenerate = async () => {
        setLoading(true);
        try {
            const response = await contentAPI.generateFlashcards(content.id, 10);
            setFlashcards(response.data.flashcards);
            setActiveIndex(null);
            setModalFlipped(false);
        } catch (err) {
            console.error('Failed to generate flashcards:', err);
        } finally {
            setLoading(false);
        }
    };

    const nextCard = (e) => {
        e.stopPropagation();
        setModalFlipped(false);
        setActiveIndex((prev) => (prev + 1) % flashcards.length);
    };

    const prevCard = (e) => {
        e.stopPropagation();
        setModalFlipped(false);
        setActiveIndex((prev) => (prev - 1 + flashcards.length) % flashcards.length);
    };

    // UI for when no cards exist 
    if (!flashcards || flashcards.length === 0) {
        return (
            <div className="flashcards-page">
                <div className="flashcard-header">
                    <h2>{content?.title || 'Flashcards'}</h2>
                    <button onClick={onClose} className="btn-close">✕</button>
                </div>
                <div className="tutor-empty" style={{ textAlign: 'center', marginTop: '100px' }}>
                    <p>No flashcards generated yet.</p>
                    <button onClick={handleGenerate} disabled={loading} className="btn-primary">
                        {loading ? 'Generating...' : 'Generate Flashcards'}
                    </button>
                </div>
            </div>
        );
    }

    return (
        <div className="flashcards-page">
            <div className="flashcard-header">
                <h2>{content?.title || 'Flashcards'}</h2>
                <button onClick={onClose} className="btn-close">✕</button>
            </div>

            <div className="flashcards-grid">
                {flashcards.map((card, index) => (
                    <div 
                        key={index} 
                        className="flashcard-container"
                        onClick={() => setActiveIndex(index)}
                    >
                        <div className="flashcard-inner">
                            <div className="card-front">
                                {/* Use your data property 'term'  */}
                                <div className="card-text">{card.term || card.front}</div>
                            </div>
                            <div className="card-back">
                                {/* Use your data property 'definition'  */}
                                <div className="card-text">{card.definition || card.back}</div>
                            </div>
                        </div>
                    </div>
                ))}
            </div>

            {/* Enlarged Modal View */}
            {activeIndex !== null && (
                <div className="flashcard-overlay" onClick={() => setActiveIndex(null)}>
                    <button className="close-btn" onClick={() => setActiveIndex(null)}>×</button>
                    
                    <div className="overlay-content" onClick={(e) => e.stopPropagation()}>
                        <button className="nav-btn" onClick={prevCard} disabled={flashcards.length <= 1}>←</button>

                        <div className="enlarged-card" onClick={() => setModalFlipped(!modalFlipped)}>
                            <span className="card-label">
                                {modalFlipped ? 'Definition' : 'Term'}
                            </span>
                            <div className="card-text-main">
                                {modalFlipped 
                                    ? (flashcards[activeIndex].definition || flashcards[activeIndex].back) 
                                    : (flashcards[activeIndex].term || flashcards[activeIndex].front)}
                            </div>
                            <p className="card-hint-text">Click card to flip • {activeIndex + 1}/{flashcards.length}</p>
                        </div>

                        <button className="nav-btn" onClick={nextCard} disabled={flashcards.length <= 1}>→</button>
                    </div>
                </div>
            )}
        </div>
    );
};

export default FlashcardViewer;