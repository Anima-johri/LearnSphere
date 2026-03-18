import React, { useState } from 'react';
import { contentAPI } from '../../services/api';

const FlashcardViewer = ({ content, onClose }) => {
    const [flashcards, setFlashcards] = useState(content.flashcards || []);
    const [currentIndex, setCurrentIndex] = useState(0);
    const [isFlipped, setIsFlipped] = useState(false);
    const [loading, setLoading] = useState(false);

    const handleGenerate = async () => {
        setLoading(true);
        try {
            const response = await contentAPI.generateFlashcards(content.id, 10);
            setFlashcards(response.data.flashcards);
            setCurrentIndex(0);
            setIsFlipped(false);
        } catch (err) {
            console.error('Failed to generate flashcards:', err);
        } finally {
            setLoading(false);
        }
    };

    const handleNext = () => {
        if (currentIndex < flashcards.length - 1) {
            setCurrentIndex(currentIndex + 1);
            setIsFlipped(false);
        }
    };

    const handlePrevious = () => {
        if (currentIndex > 0) {
            setCurrentIndex(currentIndex - 1);
            setIsFlipped(false);
        }
    };

    const handleFlip = () => {
        setIsFlipped(!isFlipped);
    };

    if (flashcards.length === 0) {
        return (
            <div className="flashcard-container">
                <div className="flashcard-header">
                    <h2>{content.title}</h2>
                    <button onClick={onClose} className="btn-close">✕</button>
                </div>
                <div className="flashcard-empty">
                    <p>No flashcards generated yet.</p>
                    <button
                        onClick={handleGenerate}
                        disabled={loading}
                        className="btn-primary"
                    >
                        {loading ? 'Generating...' : 'Generate Flashcards'}
                    </button>
                </div>
            </div>
        );
    }

    const currentCard = flashcards[currentIndex];

    return (
        <div className="flashcard-container">
            <div className="flashcard-header">
                <h2>{content.title}</h2>
                <button onClick={onClose} className="btn-close">✕</button>
            </div>

            <div className="flashcard-progress">
                <span>{currentIndex + 1} / {flashcards.length}</span>
            </div>

            <div
                className={`flashcard ${isFlipped ? 'flipped' : ''}`}
                onClick={handleFlip}
            >
                <div className="flashcard-inner">
                    <div className="flashcard-front">
                        <div className="card-label">Term</div>
                        <div className="card-content">{currentCard.term}</div>
                        <div className="card-hint">Click to flip</div>
                    </div>
                    <div className="flashcard-back">
                        <div className="card-label">Definition</div>
                        <div className="card-content">{currentCard.definition}</div>
                        <div className="card-hint">Click to flip back</div>
                    </div>
                </div>
            </div>

            <div className="flashcard-navigation">
                <button
                    onClick={handlePrevious}
                    disabled={currentIndex === 0}
                    className="btn-secondary"
                >
                    ← Previous
                </button>
                <button
                    onClick={handleGenerate}
                    disabled={loading}
                    className="btn-secondary"
                >
                    {loading ? 'Regenerating...' : 'Regenerate All'}
                </button>
                <button
                    onClick={handleNext}
                    disabled={currentIndex === flashcards.length - 1}
                    className="btn-secondary"
                >
                    Next →
                </button>
            </div>
        </div>
    );
};

export default FlashcardViewer;