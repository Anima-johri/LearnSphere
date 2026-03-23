import React, { useState, useEffect } from 'react';
import { quizAPI, contentAPI } from '../../services/api';
import QuizQuestion from './QuizQuestion';
import QuizReview from './QuizReview';

const QuizGenerator = () => {
    const [step, setStep] = useState('setup'); // setup, taking, review
    const [topic, setTopic] = useState('');
    const [difficulty, setDifficulty] = useState('medium');
    const [numQuestions, setNumQuestions] = useState(10);
    const [contentList, setContentList] = useState([]);
    const [selectedContent, setSelectedContent] = useState('');
    
    const [quiz, setQuiz] = useState(null);
    const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
    const [answers, setAnswers] = useState([]);
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    useEffect(() => {
        loadContent();
    }, []);

    const loadContent = async () => {
        try {
            const response = await contentAPI.getLibrary();
            setContentList(response.data.contents);
        } catch (err) {
            console.error('Failed to load content:', err);
        }
    };

    const handleGenerate = async () => {
        if (!topic.trim()) {
            setError('Please enter a topic');
            return;
        }

        setError('');
        setLoading(true);

        try {
            const response = await quizAPI.generate(
                topic,
                selectedContent || null,
                difficulty,
                numQuestions
            );

            if (!response.data.questions || !Array.isArray(response.data.questions)) {
               throw new Error("Invalid quiz format");
             }
setQuiz(response.data);
            setAnswers(new Array(response.data.questions.length).fill(null));
            setStep('taking');
        } catch (err) {
            setError(err.response?.data?.error || 'Failed to generate quiz');
        } finally {
            setLoading(false);
        }
    };

    const handleAnswer = (questionId, answer) => {
        const newAnswers = [...answers];
        newAnswers[currentQuestionIndex] = { question_id: questionId, answer };
        setAnswers(newAnswers);
    };

    const handleNext = () => {
        if (currentQuestionIndex < quiz.questions.length - 1) {
            setCurrentQuestionIndex(currentQuestionIndex + 1);
        }
    };

    const handlePrevious = () => {
        if (currentQuestionIndex > 0) {
            setCurrentQuestionIndex(currentQuestionIndex - 1);
        }
    };

    const handleSubmit = async () => {
        // Check if all questions answered
        const unanswered = answers.findIndex(a => a === null || a.answer === '');
        if (unanswered !== -1) {
            setError(`Please answer question ${unanswered + 1} before submitting`);
            return;
        }

        setLoading(true);
        setError('');

        try {
            const response = await quizAPI.submit(quiz.quiz_id, answers);
            setResult(response.data);
            setStep('review');
        } catch (err) {
            setError(err.response?.data?.error || 'Failed to submit quiz');
        } finally {
            setLoading(false);
        }
    };

    const handleRetake = () => {
        setStep('setup');
        setQuiz(null);
        setCurrentQuestionIndex(0);
        setAnswers([]);
        setResult(null);
        setError('');
    };

    if (step === 'setup') {
        return (
            <div className="quiz-container">
                <div className="quiz-setup">
                    <h2>Create Adaptive Quiz</h2>
                    <p className="subtitle">Generate a personalized quiz that adapts to your performance</p>

                    {error && <div className="error-message">{error}</div>}

                    <div className="form-group">
                        <label htmlFor="topic">Topic *</label>
                        <input
                            id="topic"
                            type="text"
                            value={topic}
                            onChange={(e) => setTopic(e.target.value)}
                            placeholder="e.g., Python Programming, World History"
                            required
                        />
                    </div>

                    <div className="form-group">
                        <label htmlFor="content">Base on Uploaded Content (Optional)</label>
                        <select
                            id="content"
                            value={selectedContent}
                            onChange={(e) => setSelectedContent(e.target.value)}
                        >
                            <option value="">None - Generate from topic</option>
                            {contentList.map(c => (
                                <option key={c.id} value={c.id}>
                                    {c.title}
                                </option>
                            ))}
                        </select>
                    </div>

                    <div className="form-group">
                        <label htmlFor="difficulty">Initial Difficulty</label>
                        <div className="difficulty-selector">
                            <input
                                id="difficulty"
                                type="range"
                                min="0"
                                max="2"
                                value={difficulty === 'easy' ? 0 : difficulty === 'medium' ? 1 : 2}
                                onChange={(e) => {
                                    const val = parseInt(e.target.value);
                                    setDifficulty(val === 0 ? 'easy' : val === 1 ? 'medium' : 'hard');
                                }}
                            />
                            <div className="difficulty-labels">
                                <span className={difficulty === 'easy' ? 'active' : ''}>Easy</span>
                                <span className={difficulty === 'medium' ? 'active' : ''}>Medium</span>
                                <span className={difficulty === 'hard' ? 'active' : ''}>Hard</span>
                            </div>
                        </div>
                        <p className="hint">Quiz will adapt based on your performance</p>
                    </div>

                    <div className="form-group">
                        <label htmlFor="numQuestions">Number of Questions</label>
                        <input
                            id="numQuestions"
                            type="number"
                            min="5"
                            max="20"
                            value={numQuestions}
                            onChange={(e) => {
    const val = parseInt(e.target.value);
    setNumQuestions(isNaN(val) ? 5 : val);
}}
                        />
                    </div>

                    <button
                        onClick={handleGenerate}
                        disabled={loading}
                        className="btn-primary"
                    >
                        {loading ? 'Generating Quiz...' : 'Generate Quiz'}
                    </button>
                </div>
            </div>
        );
    }

    if (step === 'taking') {
        const currentQuestion = quiz.questions[currentQuestionIndex];
        const progress = ((currentQuestionIndex + 1) / quiz.questions.length) * 100;

        return (
            <div className="quiz-container">
                <div className="quiz-header">
                    <h2>{quiz.topic}</h2>
                    <div className="quiz-progress">
                        <div className="progress-bar">
                            <div 
                                className="progress-fill" 
                                style={{ width: `${progress}%` }}
                            />
                        </div>
                        <span className="progress-text">
                            Question {currentQuestionIndex + 1} of {quiz.questions.length}
                        </span>
                    </div>
                </div>

                {error && <div className="error-message">{error}</div>}

                <QuizQuestion
                    question={currentQuestion}
                    answer={answers[currentQuestionIndex]?.answer || ''}
                    onAnswer={handleAnswer}
                />

                <div className="quiz-navigation">
                    <button
                        onClick={handlePrevious}
                        disabled={currentQuestionIndex === 0}
                        className="btn-secondary"
                    >
                        Previous
                    </button>

                    <div className="question-indicators">
                        {quiz.questions.map((_, idx) => (
                            <span
                                key={idx}
                                className={`indicator ${idx === currentQuestionIndex ? 'active' : ''} ${answers[idx] ? 'answered' : ''}`}
                                onClick={() => setCurrentQuestionIndex(idx)}
                            />
                        ))}
                    </div>

                    {currentQuestionIndex < quiz.questions.length - 1 ? (
                        <button
                            onClick={handleNext}
                            className="btn-primary"
                        >
                            Next
                        </button>
                    ) : (
                        <button
                            onClick={handleSubmit}
                            disabled={loading}
                            className="btn-primary"
                        >
                            {loading ? 'Submitting...' : 'Submit Quiz'}
                        </button>
                    )}
                </div>
            </div>
        );
    }

    if (step === 'review') {
        return <QuizReview result={result} onRetake={handleRetake} />;
    }

    return null;
};

export default QuizGenerator;


