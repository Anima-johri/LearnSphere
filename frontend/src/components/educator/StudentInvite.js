import React, { useState } from 'react';
import { educatorAPI } from '../../services/api';

const StudentInvite = ({ classroomId, onSuccess, onCancel }) => {
    const [email, setEmail] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');

        try {
            await educatorAPI.inviteStudent(classroomId, email);
            setEmail('');
            onSuccess();
        } catch (err) {
            setError(err.response?.data?.error || 'Failed to invite student');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="invite-form">
            <h4>Invite Student</h4>
            {error && <div className="error-message">{error}</div>}
            
            <form onSubmit={handleSubmit}>
                <div className="form-group">
                    <label htmlFor="email">Student Email</label>
                    <input
                        id="email"
                        type="email"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        placeholder="student@example.com"
                        required
                    />
                    <p className="form-hint">Student must have a registered account</p>
                </div>

                <div className="form-actions">
                    <button type="button" onClick={onCancel} className="btn-secondary">
                        Cancel
                    </button>
                    <button type="submit" disabled={loading} className="btn-primary">
                        {loading ? 'Inviting...' : 'Invite'}
                    </button>
                </div>
            </form>
        </div>
    );
};

export default StudentInvite;