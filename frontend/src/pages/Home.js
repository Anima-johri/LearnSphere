import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const Home = () => {
    const { user, isEducator } = useAuth();
    const navigate = useNavigate();

    return (
        <div className="home-container">
            <div className="welcome-section">
                <h1>Welcome back, {user.name}! 👋</h1>
                <p className="welcome-subtitle">
                    Ready to continue your learning journey?
                </p>
            </div>

            <div className="quick-actions">
                <h2>Quick Actions</h2>
                <div className="actions-grid">
                    <div className="action-card" onClick={() => navigate('/tutor')}>
                        <div className="action-icon">💬</div>
                        <h3>Ask AI Tutor</h3>
                        <p>Get instant help with any topic</p>
                    </div>

                    <div className="action-card" onClick={() => navigate('/quiz')}>
                        <div className="action-icon">📝</div>
                        <h3>Take a Quiz</h3>
                        <p>Test your knowledge with adaptive quizzes</p>
                    </div>

                    <div className="action-card" onClick={() => navigate('/content/upload')}>
                        <div className="action-icon">📁</div>
                        <h3>Upload Content</h3>
                        <p>Add study materials for summarization</p>
                    </div>

                    <div className="action-card" onClick={() => navigate('/analytics')}>
                        <div className="action-icon">📊</div>
                        <h3>View Progress</h3>
                        <p>Track your performance and insights</p>
                    </div>

                    {isEducator && (
                        <div className="action-card" onClick={() => navigate('/educator')}>
                            <div className="action-icon">👨‍🏫</div>
                            <h3>Manage Classrooms</h3>
                            <p>View student progress and analytics</p>
                        </div>
                    )}
                </div>
            </div>

            <div className="learning-workflow">
                <h2>Your Learning Workflow</h2>
                <div className="workflow-steps">
                    <div className="workflow-step">
                        <div className="step-number">1</div>
                        <h3>Upload or Select Content</h3>
                        <p>Start with your study materials</p>
                    </div>
                    <div className="workflow-arrow">→</div>
                    <div className="workflow-step">
                        <div className="step-number">2</div>
                        <h3>Study with AI Tutor</h3>
                        <p>Get personalized explanations</p>
                    </div>
                    <div className="workflow-arrow">→</div>
                    <div className="workflow-step">
                        <div className="step-number">3</div>
                        <h3>Take Adaptive Quiz</h3>
                        <p>Test your understanding</p>
                    </div>
                    <div className="workflow-arrow">→</div>
                    <div className="workflow-step">
                        <div className="step-number">4</div>
                        <h3>Review Analytics</h3>
                        <p>Identify areas to improve</p>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Home;