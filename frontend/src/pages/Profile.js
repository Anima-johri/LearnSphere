import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';

const Profile = () => {
    const { user, updateProfile } = useAuth();
    const [name, setName] = useState(user.name);
    const [editing, setEditing] = useState(false);
    const [loading, setLoading] = useState(false);
    const [success, setSuccess] = useState('');
    const [error, setError] = useState('');

    const handleSave = async () => {
        setLoading(true);
        setSuccess('');
        setError('');

        try {
            await updateProfile({ name });
            setSuccess('Profile updated successfully!');
            setEditing(false);
        } catch (err) {
            setError('Failed to update profile');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="profile-container">
            <h2>Profile</h2>
            
            {success && <div className="success-message">{success}</div>}
            {error && <div className="error-message">{error}</div>}

            <div className="profile-card">
                <div className="profile-avatar-large">
                    {user.name.charAt(0).toUpperCase()}
                </div>

                <div className="profile-info">
                    <div className="info-row">
                        <label>Name</label>
                        {editing ? (
                            <input
                                type="text"
                                value={name}
                                onChange={(e) => setName(e.target.value)}
                            />
                        ) : (
                            <span>{user.name}</span>
                        )}
                    </div>

                    <div className="info-row">
                        <label>Email</label>
                        <span>{user.email}</span>
                    </div>

                    <div className="info-row">
                        <label>Role</label>
                        <span className="role-badge">{user.role}</span>
                    </div>

                    <div className="profile-actions">
                        {editing ? (
                            <>
                                <button
                                    onClick={() => setEditing(false)}
                                    className="btn-secondary"
                                >
                                    Cancel
                                </button>
                                <button
                                    onClick={handleSave}
                                    disabled={loading}
                                    className="btn-primary"
                                >
                                    {loading ? 'Saving...' : 'Save'}
                                </button>
                            </>
                        ) : (
                            <button
                                onClick={() => setEditing(true)}
                                className="btn-primary"
                            >
                                Edit Profile
                            </button>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Profile;