import React, { useMemo } from 'react';
import {
    ComposedChart, Bar, Line, XAxis, YAxis, CartesianGrid,
    Tooltip, ResponsiveContainer, Legend
} from 'recharts';
import './VolatilityChart.css';

export default function VolatilityChart({ data }) {
    // Compute 30-day rolling std client-side for responsiveness
    const chartData = useMemo(() => {
        if (!data.length) return [];

        const window = 30;
        return data.map((d, i) => {
            if (i < window) return { ...d, volatility: null };
            const slice = data.slice(i - window, i).map(x => x.logReturn);
            const mean = slice.reduce((a, b) => a + b, 0) / window;
            const variance = slice.reduce((a, b) => a + (b - mean) ** 2, 0) / window;
            return {
                ...d,
                volatility: Math.sqrt(variance),
            };
        });
    }, [data]);

    return (
        <div className="volatility-container">
            <div className="chart-header">
                <h2>Log Returns & Rolling Volatility</h2>
                <p>Daily log returns with 30-day rolling standard deviation</p>
            </div>

            {/* Log Returns */}
            <div className="sub-chart-label">Daily Log Returns</div>
            <ResponsiveContainer width="100%" height={200}>
                <ComposedChart data={chartData} margin={{ top: 5, right: 30, left: 10, bottom: 5 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#2a2a4a" />
                    <XAxis dataKey="date" tick={{ fill: '#8892b0', fontSize: 10 }} tickLine={false} interval="preserveStartEnd" />
                    <YAxis tick={{ fill: '#8892b0', fontSize: 10 }} tickLine={false} axisLine={false} tickFormatter={v => v.toFixed(3)} />
                    <Tooltip
                        formatter={(v) => [v?.toFixed(5), 'Log Return']}
                        contentStyle={{ background: '#1a1a2e', border: '1px solid #2a2a4a', borderRadius: 8 }}
                        labelStyle={{ color: '#8892b0', fontSize: 11 }}
                    />
                    <Bar dataKey="logReturn" fill="#4facfe" opacity={0.6} name="Log Return" />
                    <Line type="monotone" dataKey="logReturn" stroke="#4facfe" strokeWidth={0} dot={false} />
                </ComposedChart>
            </ResponsiveContainer>

            {/* Rolling Volatility */}
            <div className="sub-chart-label" style={{ marginTop: 20 }}>30-Day Rolling Volatility</div>
            <ResponsiveContainer width="100%" height={180}>
                <ComposedChart data={chartData} margin={{ top: 5, right: 30, left: 10, bottom: 5 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#2a2a4a" />
                    <XAxis dataKey="date" tick={{ fill: '#8892b0', fontSize: 10 }} tickLine={false} interval="preserveStartEnd" />
                    <YAxis tick={{ fill: '#8892b0', fontSize: 10 }} tickLine={false} axisLine={false} tickFormatter={v => v.toFixed(3)} />
                    <Tooltip
                        formatter={(v) => [v?.toFixed(5), 'Volatility']}
                        contentStyle={{ background: '#1a1a2e', border: '1px solid #2a2a4a', borderRadius: 8 }}
                        labelStyle={{ color: '#8892b0', fontSize: 11 }}
                    />
                    <Line
                        type="monotone"
                        dataKey="volatility"
                        stroke="#f093fb"
                        strokeWidth={1.5}
                        dot={false}
                        name="30d Volatility"
                    />
                </ComposedChart>
            </ResponsiveContainer>

            <p className="vol-note">
                Volatility clustering is visible — periods of high turbulence (2008 GFC, 2014–2016 crash, 2020 COVID)
                show sustained elevated standard deviations, consistent with ARCH effects in commodity markets.
            </p>
        </div>
    );
}
