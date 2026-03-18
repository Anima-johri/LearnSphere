import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const TopicMasteryBar = ({ data }) => {
    if (!data || data.length === 0) {
        return <p className="chart-empty">No topic data available</p>;
    }

    // Limit to top 8 topics for readability
    const topTopics = data.slice(0, 8);

    return (
        <ResponsiveContainer width="100%" height={300}>
            <BarChart data={topTopics} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis type="number" domain={[0, 100]} />
                <YAxis 
                    type="category" 
                    dataKey="topic" 
                    width={150}
                    tick={{ fontSize: 12 }}
                />
                <Tooltip />
                <Legend />
                <Bar 
                    dataKey="average_score" 
                    fill="#10b981" 
                    name="Mastery (%)"
                    radius={[0, 4, 4, 0]}
                />
            </BarChart>
        </ResponsiveContainer>
    );
};

export default TopicMasteryBar;