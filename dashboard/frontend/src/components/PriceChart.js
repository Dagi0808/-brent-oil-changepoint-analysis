import React, { useState } from 'react';
import {
    ComposedChart, Line, XAxis, YAxis, CartesianGrid,
    Tooltip, ResponsiveContainer, ReferenceLine, Legend
} from 'recharts';
import './PriceChart.css';

const CATEGORY_COLORS = {
    'Geopolitical Conflict': '#e74c3c',
    'OPEC Policy': '#2ecc71',
    'Economic Shock': '#9b59b6',
    'Sanctions/Policy': '#f39c12',
    'Natural Disaster': '#1abc9c',
    'Market Event': '#e67e22',
    'Economic/Demand': '#3498db',
};

const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
        return (
            <div className="custom-tooltip">
                <p className="tooltip-date">{label}</p>
                <p className="tooltip-price">${payload[0]?.value?.toFixed(2)} <span>USD/bbl</span></p>
            </div>
        );
    }
    return null;
};

export default function PriceChart({ data, events, changepoints }) {
    const [highlightedCategory, setHighlightedCategory] = useState(null);

    const categories = [...new Set(events.map(e => e.category))];

    const filteredEvents = highlightedCategory
        ? events.filter(e => e.category === highlightedCategory)
        : events;

    const cpDate = changepoints?.full_series_changepoint?.date;

    return (
        <div className="price-chart-container">
            <div className="chart-header">
                <h2>Brent Crude Oil Price</h2>
                <p>Weekly average price (USD/barrel) with event overlays</p>
            </div>

            {/* Category filter toggles */}
            {events.length > 0 && (
                <div className="category-filters">
                    <span className="filter-label">Filter events:</span>
                    <button
                        className={`cat-btn ${!highlightedCategory ? 'active' : ''}`}
                        onClick={() => setHighlightedCategory(null)}
                    >
                        All
                    </button>
                    {categories.map(cat => (
                        <button
                            key={cat}
                            className={`cat-btn ${highlightedCategory === cat ? 'active' : ''}`}
                            style={highlightedCategory === cat ? { borderColor: CATEGORY_COLORS[cat], color: CATEGORY_COLORS[cat] } : {}}
                            onClick={() => setHighlightedCategory(highlightedCategory === cat ? null : cat)}
                        >
                            {cat}
                        </button>
                    ))}
                </div>
            )}

            <ResponsiveContainer width="100%" height={380}>
                <ComposedChart data={data} margin={{ top: 10, right: 30, left: 10, bottom: 10 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#2a2a4a" />
                    <XAxis
                        dataKey="date"
                        tick={{ fill: '#8892b0', fontSize: 11 }}
                        tickLine={false}
                        interval="preserveStartEnd"
                    />
                    <YAxis
                        tick={{ fill: '#8892b0', fontSize: 11 }}
                        tickLine={false}
                        axisLine={false}
                        tickFormatter={v => `$${v}`}
                    />
                    <Tooltip content={<CustomTooltip />} />

                    {/* Event reference lines */}
                    {filteredEvents.map((evt, i) => (
                        <ReferenceLine
                            key={i}
                            x={evt.date}
                            stroke={CATEGORY_COLORS[evt.category] || '#7f8c8d'}
                            strokeDasharray="4 2"
                            strokeWidth={1.5}
                            label={{
                                value: '',
                                position: 'top',
                            }}
                        />
                    ))}

                    {/* Bayesian change point */}
                    {cpDate && (
                        <ReferenceLine
                            x={cpDate}
                            stroke="#ff6b6b"
                            strokeWidth={2.5}
                            label={{
                                value: `CP: ${cpDate}`,
                                position: 'insideTopRight',
                                fill: '#ff6b6b',
                                fontSize: 11,
                            }}
                        />
                    )}

                    <Line
                        type="monotone"
                        dataKey="price"
                        stroke="#4facfe"
                        strokeWidth={1.5}
                        dot={false}
                        name="Brent Price"
                    />
                </ComposedChart>
            </ResponsiveContainer>

            {/* Event legend */}
            {filteredEvents.length > 0 && (
                <div className="event-legend">
                    <p className="legend-title">Highlighted Events ({filteredEvents.length})</p>
                    <div className="legend-items">
                        {filteredEvents.slice(0, 6).map((evt, i) => (
                            <div className="legend-item" key={i}>
                                <span
                                    className="legend-dot"
                                    style={{ background: CATEGORY_COLORS[evt.category] || '#7f8c8d' }}
                                />
                                <span className="legend-date">{evt.date}</span>
                                <span className="legend-text">{evt.event}</span>
                            </div>
                        ))}
                        {filteredEvents.length > 6 && (
                            <p className="legend-more">+{filteredEvents.length - 6} more events</p>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
}
