import React, { useState, useEffect } from 'react';
import { educatorAPI } from '../../services/api';
import ClassroomManager from './ClassroomManager';
import AggregateAnalytics from './AggregateAnalytics';

const AdminPanel = () => {
    const [classrooms, setClassrooms] = useState([]);
    const [selectedClassroom, setSelectedClassroom] = useState(null);
    const [view, setView] = useState('overview'); // overview, classroom, analytics
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        loadClassrooms();
    }, []);

    const loadClassrooms = async () => {
        try {
            const response = await educatorAPI.getClassrooms();
            setClassrooms(response.data.classrooms);
        } catch (err) {
            console.error('Failed to load classrooms:', err);
        } finally {
            setLoading(false);
        }
    };

    const handleCreateClassroom = () => {
        setView('create');
    };

    const handleViewClassroom = (classroom) => {
        setSelectedClassroom(classroom);
        setView('classroom');
    };

    const handleViewAnalytics = (classroom) => {
        setSelectedClassroom(classroom);
        setView('analytics');
    };

    if (view === 'classroom' && selectedClassroom) {
        return (
            <ClassroomManager
                classroom={selectedClassroom}
                onBack={() => {
                    setView('overview');
                    setSelectedClassroom(null);
                    loadClassrooms();
                }}
            />
        );
    }

    if (view === 'analytics' && selectedClassroom) {
        return (
            <AggregateAnalytics
                classroom={selectedClassroom}
                onBack={() => {
                    setView('overview');
                    setSelectedClassroom(null);
                }}
            />
        );
    }

    return (
        <div className="admin-panel">
            <div className="admin-header">
                <div>
                    <h2>Educator Dashboard</h2>
                    <p>Manage your classrooms and track student progress</p>
                </div>
                <button onClick={handleCreateClassroom} className="btn-primary">
                    + Create Classroom
                </button>
            </div>

            {view === 'create' && (
                <CreateClassroomForm
                    onSuccess={() => {
                        setView('overview');
                        loadClassrooms();
                    }}
                    onCancel={() => setView('overview')}
                />
            )}

            {view === 'overview' && (
                <>
                    {loading ? (
                        <div className="loading">Loading classrooms...</div>
                    ) : classrooms.length === 0 ? (
                        <div className="empty-state">
                            <div className="empty-icon">🎓</div>
                            <h3>No Classrooms Yet</h3>
                            <p>Create your first classroom to start managing students</p>
                        </div>
                    ) : (
                        <div className="classrooms-grid">
                            {classrooms.map(classroom => (
                                <div key={classroom.id} className="classroom-card">
                                    <div className="classroom-header">
                                        <h3>{classroom.name}</h3>
                                        <span className="student-count">
                                            {classroom.student_count} student{classroom.student_count !== 1 ? 's' : ''}
                                        </span>
                                    </div>
                                    
                                    {classroom.description && (
                                        <p className="classroom-description">{classroom.description}</p>
                                    )}

                                    <div className="classroom-code">
                                        <label>Invite Code:</label>
                                        <code>{classroom.invite_code}</code>
                                    </div>

                                    <div className="classroom-actions">
                                        <button
                                            onClick={() => handleViewClassroom(classroom)}
                                            className="btn-secondary btn-sm"
                                        >
                                            Manage
                                        </button>
                                        <button
                                            onClick={() => handleViewAnalytics(classroom)}
                                            className="btn-primary btn-sm"
                                        >
                                            Analytics
                                        </button>
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </>
            )}
        </div>
    );
};

const CreateClassroomForm = ({ onSuccess, onCancel }) => {
    const [name, setName] = useState('');
    const [description, setDescription] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');

        try {
            await educatorAPI.createClassroom(name, description);
            onSuccess();
        } catch (err) {
            setError(err.response?.data?.error || 'Failed to create classroom');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="create-classroom-form">
            <h3>Create New Classroom</h3>
            {error && <div className="error-message">{error}</div>}
            
            <form onSubmit={handleSubmit}>
                <div className="form-group">
                    <label htmlFor="name">Classroom Name *</label>
                    <input
                        id="name"
                        type="text"
                        value={name}
                        onChange={(e) => setName(e.target.value)}
                        placeholder="e.g., CS101 - Spring 2025"
                        required
                    />
                </div>

                <div className="form-group">
                    <label htmlFor="description">Description</label>
                    <textarea
                        id="description"
                        value={description}
                        onChange={(e) => setDescription(e.target.value)}
                        placeholder="Brief description of the course..."
                        rows="3"
                    />
                </div>

                <div className="form-actions">
                    <button type="button" onClick={onCancel} className="btn-secondary">
                        Cancel
                    </button>
                    <button type="submit" disabled={loading} className="btn-primary">
                        {loading ? 'Creating...' : 'Create Classroom'}
                    </button>
                </div>
            </form>
        </div>
    );
};

export default AdminPanel;