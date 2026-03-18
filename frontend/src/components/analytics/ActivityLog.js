import React from 'react';

const ActivityLog = ({ activities }) => {
    if (!activities || activities.length === 0) {
        return <p className="activity-empty">No recent activity</p>;
    }

    const getActivityIcon = (type) => {
        switch (type) {
            case 'quiz_completed': return '📝';
            case 'content_uploaded': return '📁';
            case 'tutor_session': return '💬';
            default: return '📌';
        }
    };

    const formatTime = (timestamp) => {
        const date = new Date(timestamp);
        const now = new Date();
        const diffMs = now - date;
        const diffMins = Math.floor(diffMs / 60000);
        const diffHours = Math.floor(diffMs / 3600000);
        const diffDays = Math.floor(diffMs / 86400000);

        if (diffMins < 1) return 'Just now';
        if (diffMins < 60) return `${diffMins} min${diffMins > 1 ? 's' : ''} ago`;
        if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? 's' : ''} ago`;
        if (diffDays < 7) return `${diffDays} day${diffDays > 1 ? 's' : ''} ago`;
        return date.toLocaleDateString();
    };

    return (
        <div className="activity-log">
            {activities.map((activity, idx) => (
                <div key={idx} className="activity-item">
                    <div className="activity-icon">
                        {getActivityIcon(activity.type)}
                    </div>
                    <div className="activity-content">
                        <div className="activity-description">{activity.description}</div>
                        <div className="activity-time">{formatTime(activity.created_at)}</div>
                    </div>
                </div>
            ))}
        </div>
    );
};

export default ActivityLog;