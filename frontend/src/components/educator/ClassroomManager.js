import React, { useState, useEffect } from 'react';
import { educatorAPI, contentAPI } from '../../services/api';
import StudentInvite from './StudentInvite';

const ClassroomManager = ({ classroom, onBack }) => {
    const [students, setStudents] = useState([]);
    const [contents, setContents] = useState([]);
    const [showInviteForm, setShowInviteForm] = useState(false);
    const [showAssignContent, setShowAssignContent] = useState(false);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        loadData();
    }, []);

    const loadData = async () => {
        try {
            const [studentsRes, contentsRes] = await Promise.all([
                educatorAPI.getStudents(classroom.id),
                contentAPI.getLibrary()
            ]);
            setStudents(studentsRes.data.students);
            setContents(contentsRes.data.contents);
        } catch (err) {
            console.error('Failed to load data:', err);
        } finally {
            setLoading(false);
        }
    };

    const handleAssignContent = async (contentId) => {
        try {
            await educatorAPI.assignContent(classroom.id, contentId);
            alert('Content assigned successfully!');
            setShowAssignContent(false);
        } catch (err) {
            alert(err.response?.data?.error || 'Failed to assign content');
        }
    };

    return (
        <div className="classroom-manager">
            <div className="manager-header">
                <button onClick={onBack} className="btn-back">← Back</button>
                <div>
                    <h2>{classroom.name}</h2>
                    <p className="classroom-code">
                        Invite Code: <code>{classroom.invite_code}</code>
                    </p>
                </div>
            </div>

            <div className="manager-tabs">
                <div className="tab-buttons">
                    <button className="tab-btn active">Students</button>
                    <button className="tab-btn">Assignments</button>
                </div>
            </div>

            <div className="manager-content">
                <div className="section-header">
                    <h3>Students ({students.length})</h3>
                    <button
                        onClick={() => setShowInviteForm(!showInviteForm)}
                        className="btn-primary"
                    >
                        + Invite Student
                    </button>
                </div>

                {showInviteForm && (
                    <StudentInvite
                        classroomId={classroom.id}
                        onSuccess={() => {
                            setShowInviteForm(false);
                            loadData();
                        }}
                        onCancel={() => setShowInviteForm(false)}
                    />
                )}

                {loading ? (
                    <div className="loading">Loading students...</div>
                ) : students.length === 0 ? (
                    <div className="empty-state-small">
                        <p>No students yet. Invite students to get started.</p>
                    </div>
                ) : (
                    <div className="students-list">
                        {students.map(student => (
                            <div key={student.id} className="student-item">
                                <div className="student-info">
                                    <div className="student-avatar">
                                        {student.name.charAt(0).toUpperCase()}
                                    </div>
                                    <div>
                                        <div className="student-name">{student.name}</div>
                                        <div className="student-email">{student.email}</div>
                                    </div>
                                </div>
                                <div className="student-meta">
                                    Joined {new Date(student.joined_at).toLocaleDateString()}
                                </div>
                            </div>
                        ))}
                    </div>
                )}

                <div className="section-header" style={{ marginTop: '2rem' }}>
                    <h3>Assign Content</h3>
                    <button
                        onClick={() => setShowAssignContent(!showAssignContent)}
                        className="btn-secondary"
                    >
                        {showAssignContent ? 'Hide' : 'Show Content'}
                    </button>
                </div>

                {showAssignContent && (
                    <div className="content-assignment">
                        {contents.length === 0 ? (
                            <p>No content available. Upload content first.</p>
                        ) : (
                            <div className="content-list">
                                {contents.map(content => (
                                    <div key={content.id} className="content-assign-item">
                                        <div>
                                            <div className="content-title">{content.title}</div>
                                            <div className="content-type">{content.content_type}</div>
                                        </div>
                                        <button
                                            onClick={() => handleAssignContent(content.id)}
                                            className="btn-primary btn-sm"
                                        >
                                            Assign
                                        </button>
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>
                )}
            </div>
        </div>
    );
};

export default ClassroomManager;