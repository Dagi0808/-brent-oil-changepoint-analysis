import React, { useState, useEffect } from 'react';
import axios from 'axios';
import PriceChart from './components/PriceChart';
import VolatilityChart from './components/VolatilityChart';
import ChangepointPanel from './components/ChangepointPanel';
import EventsTable from './components/EventsTable';
import StatsCards from './components/StatsCards';
import DateRangeFilter from './components/DateRangeFilter';
import './App.css';

const API = '/api';

export default function App() {
    const [prices, setPrices] = useState([]);
    const [returns, setReturns] = useState([]);
    const [events, setEvents] = useState([]);
    const [changepoints, setChangepoints] = useState(null);
    const [stats, setStats] = useState(null);
    const [dateRange, setDateRange] = useState({ start: '2000-01-01', end: '2022-09-30' });
    const [showEvents, setShowEvents] = useState(true);
    const [loading, setLoading] = useState(true);
    const [activeTab, setActiveTab] = useState('price');

    // Fetch all data when date range changes
    useEffect(() => {
        const { start, end } = dateRange;
        setLoading(true);

        Promise.all([
            axios.get(`${API}/prices?start=${start}&end=${end}&resample=W`),
            axios.get(`${API}/returns?start=${start}&end=${end}`),
            axios.get(`${API}/events?start=${start}&end=${end}`),
            axios.get(`${API}/changepoints`),
            axios.get(`${API}/stats?start=${start}&end=${end}`),
        ])
            .then(([p, r, e, cp, s]) => {
                setPrices(p.data);
                setReturns(r.data);
                setEvents(e.data);
                setChangepoints(cp.data);
                setStats(s.data);
                setLoading(false);
            })
            .catch(err => {
                console.error('API error:', err);
                setLoading(false);
            });
    }, [dateRange]);

    return (
        <div className="app">
            {/* Header */}
            <header className="app-header">
                <div className="header-left">
                    <div className="logo">⚡</div>
                    <div>
                        <h1>Brent Oil Price Analysis</h1>
                        <p>Bayesian Change Point Detection | Birhan Energies</p>
                    </div>
                </div>
                <div className="header-right">
                    <label className="toggle-label">
                        <input
                            type="checkbox"
                            checked={showEvents}
                            onChange={e => setShowEvents(e.target.checked)}
                        />
                        Show Events
                    </label>
                </div>
            </header>

            {/* Date range filter */}
            <div className="filter-bar">
                <DateRangeFilter dateRange={dateRange} onChange={setDateRange} />
            </div>

            {loading ? (
                <div className="loading">
                    <div className="spinner" />
                    <p>Loading analysis data...</p>
                </div>
            ) : (
                <main className="app-main">
                    {/* Stats cards */}
                    {stats && <StatsCards stats={stats} />}

                    {/* Tab navigation */}
                    <div className="tab-nav">
                        {['price', 'volatility', 'changepoints', 'events'].map(tab => (
                            <button
                                key={tab}
                                className={`tab-btn ${activeTab === tab ? 'active' : ''}`}
                                onClick={() => setActiveTab(tab)}
                            >
                                {tab.charAt(0).toUpperCase() + tab.slice(1)}
                            </button>
                        ))}
                    </div>

                    {/* Tab content */}
                    <div className="tab-content">
                        {activeTab === 'price' && (
                            <PriceChart
                                data={prices}
                                events={showEvents ? events : []}
                                changepoints={changepoints}
                            />
                        )}
                        {activeTab === 'volatility' && (
                            <VolatilityChart data={returns} />
                        )}
                        {activeTab === 'changepoints' && (
                            <ChangepointPanel changepoints={changepoints} />
                        )}
                        {activeTab === 'events' && (
                            <EventsTable events={events} />
                        )}
                    </div>
                </main>
            )}

            <footer className="app-footer">
                <p>Birhan Energies © 2026 | Data: Brent Oil Prices 1987–2022</p>
            </footer>
        </div>
    );
}
