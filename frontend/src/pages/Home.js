import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Home.css'; // Change to Dashboard.css if that's your file name!

const Home = () => {
    const { user } = useAuth();
    const navigate = useNavigate();

    return (
        <div className="bento-page-wrapper">
            <div className="true-bento-grid">
                
                {/* 1. Top Left: Welcome Banner (Wide) */}
                <div className="bento-item bento-welcome">
                    <h1>Hi, {user?.name || 'Student'} ✨</h1>
                    <p>What are we learning today?</p>
                </div>

                {/* 2. Middle: AI Tutor (Tall Dark Card) */}
                <div className="bento-item bento-tutor" onClick={() => navigate('/tutor')}>
                    <div className="bento-icon">🤖</div>
                    <div>
                        <h3>AI Tutor</h3>
                        <p>Chat with your personal AI teacher to decode complex topics.</p>
                    </div>
                    <button className="bento-btn">→</button>
                </div>

                {/* 3. Top Right: Quiz */}
                <div className="bento-item bento-quiz" onClick={() => navigate('/quiz')}>
                    <div className="bento-icon">⚡</div>
                    <h3>Quizzes</h3>
                    <p>Test your knowledge.</p>
                </div>

                {/* 4. Bottom Left: Upload */}
                <div className="bento-item bento-upload" onClick={() => navigate('/content/upload')}>
                    <div className="bento-icon">📁</div>
                    <h3>Upload</h3>
                    <p>Add PDFs to learn.</p>
                </div>

                {/* 5. Bottom Middle: Progress (Now Clickable!) */}
                <div 
                    className="bento-item bento-stats" 
                    onClick={() => navigate('/analytics')} // Or whatever your route is named
                    style={{ cursor: 'pointer' }}
                >
                    <div className="bento-icon">📈</div>
                    <div>
                        <h3>Progress</h3>
                        <p>View your learning stats.</p>
                    </div>
                    <button className="bento-btn">→</button>
                </div>

                {/* 6. Bottom Right: Profile */}
                <div className="bento-item bento-profile" onClick={() => navigate('/profile')}>
                    <div className="bento-icon">👤</div>
                    <h3>Profile</h3>
                    <p>View your settings.</p>
                </div>

            </div>
        </div>
    );
};

export default Home;