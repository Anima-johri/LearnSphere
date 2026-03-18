import React, { useState, useEffect } from 'react';
import { educatorAPI } from '../../services/api';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const AggregateAnalytics = ({ classroom, onBack }) => {
    const [analytics, setAnalytics] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        loadAnalytics();
    }, []);

    const loadAnalytics = async () => {
        try {
            const response = await educatorAPI.getAnalytics(classroom.id);
            setAnalytics(response.data);
        } catch (err) {
            setError('Failed to load analytics');
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    if (loading) {
        return (
            <div className="analytics-loading">
                <button onClick={onBack} className="btn-back">← Back</button>
                <div className="loading">Loading analytics...</div>
            </div>
        );
    }

    if (error) {
        return (
            <div className="analytics-error">
                <button onClick={onBack} className="btn-back">← Back</button>
                <p>{error}</p>
            </div>
        );
    }

    if (!analytics.overall || analytics.overall.total_quizzes === 0) {
        return (
            <div className="analytics-empty">
                <button onClick={onBack} className="btn-back">← Back</button>
                <div className="empty-state">
                    <h3>No Data Yet</h3>
                    <p>Students haven't taken any quizzes yet</p>
                </div>
            </div>
        );
    }

    return (
        <div className="aggregate-analytics">
            <div className="analytics-header">
                <button onClick={onBack} className="btn-back">← Back</button>
                <div>
                    <h2>{classroom.name} - Analytics</h2>
                    <p>{analytics.classroom.student_count} students</p>
                </div>
            </div>

            <div className="stats-grid">
                <div className="stat-card">
                    <div className="stat-icon">📊</div>
                    <div className="stat-content">
                        <div className="stat-value">{analytics.overall.total_quizzes}</div>
                        <div className="stat-label">Total Quiz Attempts</div>
                    </div>
                </div>

                <div className="stat-card">
                    <div className="stat-icon">🎯</div>
                    <div className="stat-content">
                        <div className="stat-value">{analytics.overall.average_score.toFixed(1)}%</div>
                        <div className="stat-label">Class Average</div>
                    </div>
                </div>
            </div>

            <div className="chart-card">
                <h3>Performance by Topic</h3>
                {analytics.topic_analytics.length > 0 ? (
                    <ResponsiveContainer width="100%" height={400}>
                        <BarChart data={analytics.topic_analytics}>
                            <CartesianGrid strokeDasharray="3 3" />
                            <XAxis dataKey="topic" angle={-45} textAnchor="end" height={100} />
                            <YAxis domain={[0, 100]} />
                            <Tooltip />
                            <Bar dataKey="average_score" fill="#4f46e5" name="Average Score (%)" />
                        </BarChart>
                    </ResponsiveContainer>
                ) : (
                    <p>No topic data available</p>
                )}
            </div>

            {analytics.struggling_topics && analytics.struggling_topics.length > 0 && (
                <div className="struggling-topics">
                    <h3>⚠️ Topics Students Are Struggling With</h3>
                    <p className="section-subtitle">Topics with class average below 60%</p>
                    <div className="struggling-list">
                        {analytics.struggling_topics.map((topic, idx) => (
                            <div key={idx} className="struggling-item">
                                <div className="struggling-info">
                                    <div className="topic-name">{topic.topic}</div>
                                    <div className="topic-meta">
                                        {topic.student_count} student{topic.student_count !== 1 ? 's' : ''}, 
                                        {' '}{topic.total_attempts} attempt{topic.total_attempts !== 1 ? 's' : ''}
                                    </div>
                                </div>
                                <div className="struggling-score">
                                    {topic.average_score.toFixed(1)}%
                                </div>
                            </div>
                        ))}
                    </div>
                    <p className="recommendation">
                        💡 Consider reviewing these topics in class or assigning additional practice materials
                    </p>
                </div>
            )}

            <div className="topic-details">
                <h3>Detailed Topic Breakdown</h3>
                <div className="topic-table">
                    <table>
                        <thead>
                            <tr>
                                <th>Topic</th>
                                <th>Avg Score</th>
                                <th>Students</th>
                                <th>Attempts</th>
                                <th>Range</th>
                            </tr>
                        </thead>
                        <tbody>
                            {analytics.topic_analytics.map((topic, idx) => (
                                <tr key={idx}>
                                    <td>{topic.topic}</td>
                                    <td className={topic.average_score < 60 ? 'score-low' : topic.average_score >= 80 ? 'score-high' : ''}>
                                        {topic.average_score.toFixed(1)}%
                                    </td>
                                    <td>{topic.student_count}</td>
                                    <td>{topic.total_attempts}</td>
                                    <td>{topic.min_score.toFixed(0)}% - {topic.max_score.toFixed(0)}%</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
};

export default AggregateAnalytics;