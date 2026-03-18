import React from 'react';
import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const AccuracyPieChart = ({ data }) => {
    if (!data) {
        return <p className="chart-empty">No accuracy data available</p>;
    }

    const chartData = [
        { name: 'Correct', value: data.correct },
        { name: 'Incorrect', value: data.incorrect }
    ];

    const COLORS = ['#10b981', '#ef4444'];

    return (
        <div className="accuracy-chart">
            <div className="accuracy-percentage">
                <div className="percentage-value">{data.percentage.toFixed(1)}%</div>
                <div className="percentage-label">Overall Accuracy</div>
            </div>
            <ResponsiveContainer width="100%" height={250}>
                <PieChart>
                    <Pie
                        data={chartData}
                        cx="50%"
                        cy="50%"
                        labelLine={false}
                        label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                        outerRadius={80}
                        fill="#8884d8"
                        dataKey="value"
                    >
                        {chartData.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                        ))}
                    </Pie>
                    <Tooltip />
                    <Legend />
                </PieChart>
            </ResponsiveContainer>
        </div>
    );
};

export default AccuracyPieChart;