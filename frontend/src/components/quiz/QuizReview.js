import React from 'react';
import { useNavigate } from 'react-router-dom';

const QuizReview = ({ result, onRetake }) => {
    const navigate = useNavigate();

    const getScoreColor = (score) => {
        if (score >= 80) return 'excellent';
        if (score >= 60) return 'good';
        if (score >= 40) return 'fair';
        return 'poor';
    };

    return (
        <div className="quiz-review">
            <div className="review-header">
                <h2>Quiz Complete!</h2>
                <div className={`score-display score-${getScoreColor(result.score)}`}>
                    <div className="score-number">{result.score.toFixed(1)}%</div>
                    <div className="score-label">
                        {result.correct_answers} / {result.total_questions} correct
                    </div>
                </div>
            </div>

            {result.difficulty_progression && result.difficulty_progression.length > 0 && (
                <div className="adaptive-info">
                    <h3>📊 Adaptive Difficulty</h3>
                    <p>The quiz adapted {result.difficulty_progression.length} times based on your performance:</p>
                    <div className="progression-list">
                        {result.difficulty_progression.map((prog, idx) => (
                            <div key={idx} className="progression-item">
                                After Q{prog.question + 1}: 
                                <span className={`diff-badge diff-${prog.old}`}>{prog.old}</span>
                                → 
                                <span className={`diff-badge diff-${prog.new}`}>{prog.new}</span>
                                (Score: {prog.score.toFixed(1)}%)
                            </div>
                        ))}
                    </div>
                </div>
            )}

            <div className="review-questions">
                <h3>Review Your Answers</h3>
                {result.results.map((item, idx) => (
                    <div key={idx} className={`review-item ${item.is_correct ? 'correct' : 'incorrect'}`}>
                        <div className="review-item-header">
                            <span className="question-number">Question {idx + 1}</span>
                            <span className={`result-badge ${item.is_correct ? 'correct' : 'incorrect'}`}>
                                {item.is_correct ? '✓ Correct' : '✗ Incorrect'}
                            </span>
                        </div>

                        <div className="review-question">
                            <p><strong>{item.question}</strong></p>
                        </div>

                        {item.options && (
                            <div className="review-options">
                                {item.options.map((opt, i) => (
                                    <div 
                                        key={i} 
                                        className={`review-option ${
                                            opt === item.correct_answer ? 'correct-answer' : ''
                                        } ${
                                            opt === item.user_answer && !item.is_correct ? 'wrong-answer' : ''
                                        }`}
                                    >
                                        {opt}
                                        {opt === item.correct_answer && ' ✓'}
                                    </div>
                                ))}
                            </div>
                        )}

                        {item.type === 'short_answer' && (
                            <div className="review-answers">
                                <p><strong>Your answer:</strong> {item.user_answer}</p>
                                <p><strong>Correct answer:</strong> {item.correct_answer}</p>
                            </div>
                        )}

                        {item.explanation && (
                            <div className="review-explanation">
                                <strong>Explanation:</strong> {item.explanation}
                            </div>
                        )}
                    </div>
                ))}
            </div>

            <div className="review-actions">
                <button onClick={onRetake} className="btn-secondary">
                    Take Another Quiz
                </button>
                <button onClick={() => navigate('/analytics')} className="btn-primary">
                    View Dashboard
                </button>
            </div>
        </div>
    );
};

export default QuizReview;