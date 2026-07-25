import React, { useState } from 'react';
import './DateRangeFilter.css';

const PRESETS = [
    { label: 'All Time', start: '1987-05-20', end: '2022-09-30' },
    { label: '2000–2010', start: '2000-01-01', end: '2010-12-31' },
    { label: '2008 GFC', start: '2007-01-01', end: '2010-12-31' },
    { label: '2014–2016', start: '2013-01-01', end: '2017-01-01' },
    { label: 'COVID Era', start: '2019-01-01', end: '2022-09-30' },
];

export default function DateRangeFilter({ dateRange, onChange }) {
    const [local, setLocal] = useState(dateRange);

    const apply = () => onChange(local);

    return (
        <div className="date-filter">
            <span className="filter-label">Date Range:</span>

            <div className="date-inputs">
                <input
                    type="date"
                    value={local.start}
                    min="1987-05-20"
                    max="2022-09-30"
                    onChange={e => setLocal(p => ({ ...p, start: e.target.value }))}
                />
                <span className="range-sep">→</span>
                <input
                    type="date"
                    value={local.end}
                    min="1987-05-20"
                    max="2022-09-30"
                    onChange={e => setLocal(p => ({ ...p, end: e.target.value }))}
                />
                <button className="apply-btn" onClick={apply}>Apply</button>
            </div>

            <div className="presets">
                {PRESETS.map(p => (
                    <button
                        key={p.label}
                        className={`preset-btn ${dateRange.start === p.start && dateRange.end === p.end ? 'active' : ''}`}
                        onClick={() => onChange({ start: p.start, end: p.end })}
                    >
                        {p.label}
                    </button>
                ))}
            </div>
        </div>
    );
}
