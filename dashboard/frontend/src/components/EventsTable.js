import React, { useState } from 'react';
import './EventsTable.css';

const CATEGORY_COLORS = {
    'Geopolitical Conflict': '#e74c3c',
    'OPEC Policy': '#2ecc71',
    'Economic Shock': '#9b59b6',
    'Sanctions/Policy': '#f39c12',
    'Natural Disaster': '#1abc9c',
    'Market Event': '#e67e22',
    'Economic/Demand': '#3498db',
};

const IMPACT_COLORS = {
    'positive': '#2ecc71',
    'negative': '#e74c3c',
    'neutral': '#8892b0',
};

export default function EventsTable({ events }) {
    const [search, setSearch] = useState('');
    const [categoryFilter, setCategoryFilter] = useState('All');
    const [sort, setSort] = useState({ field: 'date', dir: 'asc' });

    const categories = ['All', ...new Set(events.map(e => e.category))];

    const filtered = events
        .filter(e => {
            const matchSearch = e.event.toLowerCase().includes(search.toLowerCase()) ||
                e.description?.toLowerCase().includes(search.toLowerCase());
            const matchCat = categoryFilter === 'All' || e.category === categoryFilter;
            return matchSearch && matchCat;
        })
        .sort((a, b) => {
            let va = a[sort.field], vb = b[sort.field];
            if (sort.dir === 'desc') [va, vb] = [vb, va];
            return va < vb ? -1 : va > vb ? 1 : 0;
        });

    const toggleSort = (field) => {
        setSort(s => s.field === field ? { field, dir: s.dir === 'asc' ? 'desc' : 'asc' } : { field, dir: 'asc' });
    };

    return (
        <div className="events-container">
            <div className="chart-header">
                <h2>Key Events Dataset</h2>
                <p>{events.length} events compiled | 1990–2022</p>
            </div>

            {/* Controls */}
            <div className="events-controls">
                <input
                    type="text"
                    className="event-search"
                    placeholder="Search events..."
                    value={search}
                    onChange={e => setSearch(e.target.value)}
                />
                <div className="cat-filter-group">
                    {categories.map(cat => (
                        <button
                            key={cat}
                            className={`cat-btn ${categoryFilter === cat ? 'active' : ''}`}
                            style={categoryFilter === cat && cat !== 'All' ? {
                                borderColor: CATEGORY_COLORS[cat], color: CATEGORY_COLORS[cat]
                            } : {}}
                            onClick={() => setCategoryFilter(cat)}
                        >
                            {cat}
                        </button>
                    ))}
                </div>
            </div>

            {/* Table */}
            <div className="events-table-wrapper">
                <table className="events-table">
                    <thead>
                        <tr>
                            {[['date', 'Date'], ['event', 'Event'], ['category', 'Category'], ['expected_price_impact', 'Impact']].map(([f, l]) => (
                                <th key={f} onClick={() => toggleSort(f)} className="sortable-th">
                                    {l} {sort.field === f ? (sort.dir === 'asc' ? '↑' : '↓') : ''}
                                </th>
                            ))}
                            <th>Description</th>
                        </tr>
                    </thead>
                    <tbody>
                        {filtered.map((evt, i) => (
                            <tr key={i}>
                                <td className="mono date-cell">{evt.date}</td>
                                <td className="event-name">{evt.event}</td>
                                <td>
                                    <span
                                        className="category-badge"
                                        style={{ borderColor: CATEGORY_COLORS[evt.category] || '#7f8c8d', color: CATEGORY_COLORS[evt.category] || '#7f8c8d' }}
                                    >
                                        {evt.category}
                                    </span>
                                </td>
                                <td>
                                    <span
                                        className="impact-badge"
                                        style={{ color: IMPACT_COLORS[evt.expected_price_impact] || '#8892b0' }}
                                    >
                                        {evt.expected_price_impact === 'positive' ? '▲ Positive' :
                                            evt.expected_price_impact === 'negative' ? '▼ Negative' : '— Neutral'}
                                    </span>
                                </td>
                                <td className="desc-cell">{evt.description}</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
                {filtered.length === 0 && (
                    <div className="no-results">No events match the current filters.</div>
                )}
            </div>

            <p className="table-footer">{filtered.length} of {events.length} events shown</p>
        </div>
    );
}
