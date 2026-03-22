// ========== src/components/quiz/QuizQuestion.js ==========
import React from 'react';

const QuizQuestion = ({ question, answer, onAnswer }) => {
    const handleChange = (value) => {
        onAnswer(question.id, value);
    };

    return (
        <div className="quiz-question">
            <div className="question-header">
                <h3>{question.question}</h3>
                <span className={`difficulty-badge difficulty-${question.difficulty}`}>
                    {question.difficulty}
                </span>
            </div>

            {question.type === 'multiple_choice' && (
                <div className="options-list">
                    {Array.isArray(question.options) && question.options.map((option, idx) => (
                        <label key={idx} className="option-item">
                            <input
                                type="radio"
                                name={`question-${question.id}`}
                                value={option}
                                checked={answer === option}
                                onChange={() => handleChange(option)}
                            />
                            <span className="option-text">{option}</span>
                        </label>
                    ))}
                </div>
            )}

            {question.type === 'true_false' && (
                <div className="options-list">
                    {question.options.map((option, idx) => (
                        <label key={idx} className="option-item">
                            <input
                                type="radio"
                                name={`question-${question.id}`}
                                value={option}
                                checked={answer === option}
                                onChange={() => handleChange(option)}
                            />
                            <span className="option-text">{option}</span>
                        </label>
                    ))}
                </div>
            )}

            {question.type === 'short_answer' && (
                <div className="short-answer">
                    <textarea
                        value={answer}
                        onChange={(e) => handleChange(e.target.value)}
                        placeholder="Type your answer here..."
                        rows="4"
                    />
                </div>
            )}
        </div>
    );
};

export default QuizQuestion;