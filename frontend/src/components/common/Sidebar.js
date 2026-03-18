import React from 'react';
import { NavLink } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';

const Sidebar = () => {
    const { isEducator } = useAuth();

    return (
        <aside className="sidebar">
            <nav className="sidebar-nav">
                <NavLink to="/" className="nav-item" end>
                    <span className="nav-icon">🏠</span>
                    <span className="nav-label">Home</span>
                </NavLink>

                <NavLink to="/tutor" className="nav-item">
                    <span className="nav-icon">💬</span>
                    <span className="nav-label">AI Tutor</span>
                </NavLink>

                <NavLink to="/quiz" className="nav-item">
                    <span className="nav-icon">📝</span>
                    <span className="nav-label">Take Quiz</span>
                </NavLink>

                <NavLink to="/content" className="nav-item">
                    <span className="nav-icon">📚</span>
                    <span className="nav-label">Content Library</span>
                </NavLink>

                <NavLink to="/analytics" className="nav-item">
                    <span className="nav-icon">📊</span>
                    <span className="nav-label">Analytics</span>
                </NavLink>

                {isEducator && (
                    <>
                        <div className="nav-divider"></div>
                        <NavLink to="/educator" className="nav-item">
                            <span className="nav-icon">👨‍🏫</span>
                            <span className="nav-label">Educator Panel</span>
                        </NavLink>
                    </>
                )}

                <div className="nav-divider"></div>

                <NavLink to="/profile" className="nav-item">
                    <span className="nav-icon">⚙️</span>
                    <span className="nav-label">Profile</span>
                </NavLink>
            </nav>
        </aside>
    );
};

export default Sidebar;