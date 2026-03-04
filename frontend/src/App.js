import React, { useState, useEffect, useCallback } from 'react';
import Dashboard from './components/Dashboard';
import Chatbot from './components/Chatbot';
import { fetchTraces, fetchAnalytics } from './utils/api';
import './App.css';

export default function App() {
  const [view, setView] = useState('dashboard');
  const [traces, setTraces] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [filterCategory, setFilterCategory] = useState(null);

  const loadData = useCallback(async () => {
    try {
      const [t, a] = await Promise.all([
        fetchTraces(filterCategory),
        fetchAnalytics(),
      ]);
      setTraces(t);
      setAnalytics(a);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  }, [filterCategory]);

  useEffect(() => { loadData(); }, [loadData]);

  return (
    <div className="app">
      <header className="app-header">
        <div className="app-header-inner">
          <div className="app-logo">
            <span className="logo-icon">◈</span>
            <span className="logo-text">SupportLens</span>
            <span className="logo-tag">OBSERVABILITY</span>
          </div>
          <nav className="app-nav">
            <button
              className={`nav-btn ${view === 'dashboard' ? 'active' : ''}`}
              onClick={() => setView('dashboard')}
            >
              Dashboard
            </button>
            <button
              className={`nav-btn ${view === 'chat' ? 'active' : ''}`}
              onClick={() => setView('chat')}
            >
              Support Chat
            </button>
            {view === 'dashboard' && (
              <button className="nav-refresh" onClick={loadData} title="Refresh">
                ↻
              </button>
            )}
          </nav>
        </div>
      </header>

      <main className="app-main">
        {view === 'dashboard' ? (
          <Dashboard
            traces={traces}
            analytics={analytics}
            loading={loading}
            filterCategory={filterCategory}
            setFilterCategory={setFilterCategory}
            onRefresh={loadData}
          />
        ) : (
          <Chatbot onNewTrace={loadData} />
        )}
      </main>
    </div>
  );
}
