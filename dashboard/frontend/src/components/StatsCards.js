import React from 'react';
import './StatsCards.css';

export default function StatsCards({ stats }) {
    const cards = [
        { label: 'Avg Price', value: `$${stats.mean_price}`, sub: 'USD/barrel', color: '#4facfe' },
        { label: 'Max Price', value: `$${stats.max_price}`, sub: 'All-time high', color: '#f093fb' },
        { label: 'Min Price', value: `$${stats.min_price}`, sub: 'All-time low', color: '#43e97b' },
        { label: 'Observations', value: stats.n_observations?.toLocaleString(), sub: 'Trading days', color: '#fa709a' },
    ];

    return (
        <div className="stats-grid">
            {cards.map(c => (
                <div className="stat-card" key={c.label}>
                    <div className="stat-value" style={{ color: c.color }}>{c.value}</div>
                    <div className="stat-label">{c.label}</div>
                    <div className="stat-sub">{c.sub}</div>
                </div>
            ))}
        </div>
    );
}
