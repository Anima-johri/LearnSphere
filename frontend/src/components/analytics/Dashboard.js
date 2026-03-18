import React, { useState, useEffect } from 'react';
import { analyticsAPI } from '../../services/api';
import ScoreLineChart from './ScoreLineChart';
import TopicMasteryBar from './TopicMasteryBar';
import AccuracyPieChart from './AccuracyPieChart';
import ActivityLog from './ActivityLog';

const Dashboard = () => {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        loadDashboard();
    }, []);

    const loadDashboard = async () => {
        try {
            const response = await analyticsAPI.getDashboard();
            setData(response.data);
        } catch (err) {
            setError('Failed to load dashboard data');
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    if (loading) {
        return (
            <div className="dashboard-loading">
                <div className="spinner"></div>
                <p>Loading your analytics...</p>
            </div>
        );
    }

    if (error) {
        return (
            <div className="dashboard-error">
                <p>{error}</p>
                <button onClick={loadDashboard} className="btn-primary">
                    Retry
                </button>
            </div>
        );
    }

    if (!data || data.overview.total_quizzes === 0) {
        return (
            <div className="dashboard-empty">
                <div className="empty-icon">📊</div>
                <h3>No Data Yet</h3>
                <p>Take your first quiz to see your analytics!</p>
            </div>
        );
    }

    return (
        <div className="dashboard-container">
            <div className="dashboard-header">
                <h2>Performance Dashboard</h2>
                <p>Track your learning progress and identify areas for improvement</p>
            </div>

            {/* Overview Stats */}
            <div className="stats-grid">
                <div className="stat-card">
                    <div className="stat-icon">📝</div>
                    <div className="stat-content">
                        <div className="stat-value">{data.overview.total_quizzes}</div>
                        <div className="stat-label">Total Quizzes</div>
                    </div>
                </div>

                <div className="stat-card">
                    <div className="stat-icon">🎯</div>
                    <div className="stat-content">
                        <div className="stat-value">{data.overview.average_score.toFixed(1)}%</div>
                        <div className="stat-label">Average Score</div>
                    </div>
                </div>

                <div className="stat-card">
                    <div className="stat-icon">✅</div>
                    <div className="stat-content">
                        <div className="stat-value">{data.overview.total_correct}</div>
                        <div className="stat-label">Correct Answers</div>
                    </div>
                </div>

                <div className="stat-card">
                    <div className="stat-icon">❓</div>
                    <div className="stat-content">
                        <div className="stat-value">{data.overview.total_questions}</div>
                        <div className="stat-label">Total Questions</div>
                    </div>
                </div>
            </div>

            {/* Charts Section */}
            <div className="charts-container">
                <div className="chart-card chart-wide">
                    <h3>Score Trends Over Time</h3>
                    <ScoreLineChart data={data.charts.scores_over_time} />
                </div>

                <div className="chart-card">
                    <h3>Topic Mastery</h3>
                    <TopicMasteryBar data={data.charts.topic_mastery} />
                </div>

                <div className="chart-card">
                    <h3>Overall Accuracy</h3>
                    <AccuracyPieChart data={data.charts.accuracy} />
                </div>
            </div>

            {/* Strengths and Weaknesses */}
            <div className="insights-container">
                <div className="insight-card strengths-card">
                    <h3>💪 Your Strengths</h3>
                    {data.strengths.length > 0 ? (
                        <div className="insight-list">
                            {data.strengths.map((topic, idx) => (
                                <div key={idx} className="insight-item">
                                    <div className="insight-topic">{topic.topic}</div>
                                    <div className="insight-score">{topic.average_score.toFixed(1)}%</div>
                                    <div className="insight-meta">
                                        {topic.quiz_count} quiz{topic.quiz_count > 1 ? 'zes' : ''}
                                    </div>
                                </div>
                            ))}
                        </div>
                    ) : (
                        <p className="insight-empty">Take more quizzes to identify your strengths</p>
                    )}
                </div>

                <div className="insight-card weaknesses-card">
                    <h3>📚 Areas to Improve</h3>
                    {data.weaknesses.length > 0 ? (
                        <div className="insight-list">
                            {data.weaknesses.map((topic, idx) => (
                                <div key={idx} className="insight-item">
                                    <div className="insight-topic">{topic.topic}</div>
                                    <div className="insight-score weak">{topic.average_score.toFixed(1)}%</div>
                                    <div className="insight-meta">
                                        {topic.quiz_count} quiz{topic.quiz_count > 1 ? 'zes' : ''}
                                    </div>
                                </div>
                            ))}
                        </div>
                    ) : (
                        <p className="insight-empty">Great job! No weak areas identified yet.</p>
                    )}
                </div>
            </div>

            {/* Activity Log */}
            <div className="activity-card">
                <h3>Recent Activity</h3>
                <ActivityLog activities={data.recent_activity} />
            </div>
        </div>
    );
};

export default Dashboard;