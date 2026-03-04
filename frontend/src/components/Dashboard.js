import React, { useState } from 'react';
import AnalyticsPanel from './AnalyticsPanel';
import TraceTable from './TraceTable';
import './Dashboard.css';

const CATEGORIES = ['Billing', 'Refund', 'Account Access', 'Cancellation', 'General Inquiry'];

export default function Dashboard({ traces, analytics, loading, filterCategory, setFilterCategory, onRefresh }) {
  return (
    <div className="dashboard">
      <div className="dashboard-inner">
        <div className="dashboard-top">
          <div className="section-label">Overview</div>
          <AnalyticsPanel analytics={analytics} loading={loading} />
        </div>

        <div className="dashboard-bottom">
          <div className="trace-header">
            <div className="section-label">Trace Log</div>
            <div className="filter-group">
              <button
                className={`filter-btn ${!filterCategory ? 'active' : ''}`}
                onClick={() => setFilterCategory(null)}
              >All</button>
              {CATEGORIES.map(cat => (
                <button
                  key={cat}
                  className={`filter-btn ${filterCategory === cat ? 'active' : ''}`}
                  onClick={() => setFilterCategory(filterCategory === cat ? null : cat)}
                >
                  {cat}
                </button>
              ))}
            </div>
          </div>
          <TraceTable traces={traces} loading={loading} />
        </div>
      </div>
    </div>
  );
}
