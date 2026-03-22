import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import './Profile.css';

const Profile = () => {
    const { user } = useAuth();

    return (
        <div className="profile-wrapper">
            <div className="profile-bento-grid">
                
                {/* 1. Identity Card */}
                <div className="bento-card profile-main">
                    <div className="profile-avatar">
                        {user?.name ? user.name[0].toUpperCase() : 'S'}
                    </div>
                    <div className="profile-info">
                        <h2>{user?.name || 'Student Name'}</h2>
                        <p>{user?.email || 'student@learnsphere.ai'}</p>
                    </div>
                </div>

                {/* 2. Dynamic Stat (CGPA) */}
                <div className="bento-card profile-stat">
                    <div className="stat-num">3.10</div>
                    <div className="stat-label">Current CGPA</div>
                </div>

                {/* 3. Discovery Fields */}
                <div className="bento-card profile-details">
                    <div className="detail-group">
                        <label>Academic Field</label>
                        <input type="text" placeholder="e.g. Industrial Engineering" />
                    </div>
                    
                    <div className="detail-group">
                        <label>Primary Learning Goal</label>
                        <select>
                            <option>Masters in Germany Prep</option>
                            <option>System Engineer Interview</option>
                            <option>Standard Coursework</option>
                        </select>
                    </div>

                    <div className="detail-group">
                        <label>Technical Focus</label>
                        <input type="text" placeholder="e.g. Python, SQL, SBERT" />
                    </div>

                    <div className="detail-group">
                        <label>AI Response Language</label>
                        <select>
                            <option>English</option>
                            <option>Hindi</option>
                            <option>Hinglish (Mixed)</option>
                        </select>
                    </div>

                    <button className="save-profile-btn">
                        Update Learning DNA
                    </button>
                </div>

            </div>
        </div>
    );
};

export default Profile;