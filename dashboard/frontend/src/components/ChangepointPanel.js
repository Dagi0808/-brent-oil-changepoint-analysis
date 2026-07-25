import React from 'react';
import './ChangepointPanel.css';

export default function ChangepointPanel({ changepoints }) {
    if (!changepoints) {
        return <div className="cp-empty">No change point results available. Run the Bayesian model first.</div>;
    }

    const full = changepoints.full_series_changepoint;
    const subs = changepoints.sub_period_changepoints || [];

    const formatChange = (val) => {
        const num = parseFloat(val);
        const cls = num < 0 ? 'negative' : 'positive';
        const sign = num < 0 ? '' : '+';
        return <span className={`change-badge ${cls}`}>{sign}{num.toFixed(1)}%</span>;
    };

    return (
        <div className="cp-panel">
            <div className="chart-header">
                <h2>Bayesian Change Point Results</h2>
                <p>Detected structural breaks in Brent oil price log returns</p>
            </div>

            {/* Full series result */}
            <div className="cp-section">
                <h3 className="cp-section-title">Full Series Change Point</h3>
                <div className="cp-main-card">
                    <div className="cp-date-block">
                        <div className="cp-date">{full?.date}</div>
                        <div className="cp-date-label">MAP Estimate</div>
                    </div>
                    <div className="cp-details">
                        <div className="cp-detail-row">
                            <span className="cp-detail-key">94% HDI</span>
                            <span className="cp-detail-val">{full?.hdi_low} → {full?.hdi_high}</span>
                        </div>
                        <div className="cp-detail-row">
                            <span className="cp-detail-key">Price before (30d avg)</span>
                            <span className="cp-detail-val">${full?.price_before}</span>
                        </div>
                        <div className="cp-detail-row">
                            <span className="cp-detail-key">Price after (30d avg)</span>
                            <span className="cp-detail-val">${full?.price_after}</span>
                        </div>
                        <div className="cp-detail-row">
                            <span className="cp-detail-key">Price impact</span>
                            <span className="cp-detail-val">{formatChange(full?.pct_change)}</span>
                        </div>
                        <div className="cp-detail-row">
                            <span className="cp-detail-key">μ₁ (before, log ret)</span>
                            <span className="cp-detail-val mono">{full?.mu1}</span>
                        </div>
                        <div className="cp-detail-row">
                            <span className="cp-detail-key">μ₂ (after, log ret)</span>
                            <span className="cp-detail-val mono">{full?.mu2}</span>
                        </div>
                    </div>
                </div>
            </div>

            {/* Sub-period results */}
            {subs.length > 0 && (
                <div className="cp-section">
                    <h3 className="cp-section-title">Sub-Period Analysis</h3>
                    <div className="cp-table-wrapper">
                        <table className="cp-table">
                            <thead>
                                <tr>
                                    <th>Period</th>
                                    <th>Change Point</th>
                                    <th>Price Before</th>
                                    <th>Price After</th>
                                    <th>Impact</th>
                                </tr>
                            </thead>
                            <tbody>
                                {subs.map((row, i) => (
                                    <tr key={i}>
                                        <td>{row['Period']}</td>
                                        <td className="mono">{row['Change Point Date']}</td>
                                        <td>${row['Price Before ($)']}</td>
                                        <td>${row['Price After ($)']}</td>
                                        <td>{formatChange(row['Change (%)'])}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>
            )}

            <div className="cp-note">
                <strong>Interpretation note:</strong> These change points represent statistically detected structural
                breaks in the mean log return series. The association with named events is a domain-knowledge
                hypothesis — not a proven causal relationship. A narrow 94% HDI indicates high certainty about the timing.
            </div>
        </div>
    );
}
