import React, { useState } from 'react';
import { CATEGORY_COLORS, truncate, formatTs, formatMs } from '../utils/format';
import './TraceTable.css';

export default function TraceTable({ traces, loading }) {
  const [expandedId, setExpandedId] = useState(null);

  if (loading) return (
    <div className="table-wrap">
      {[...Array(5)].map((_, i) => <div key={i} className="row-skeleton" style={{ animationDelay: `${i * 0.07}s` }} />)}
    </div>
  );

  if (!traces.length) return (
    <div className="table-empty">No traces found.</div>
  );

  return (
    <div className="table-wrap">
      <div className="trace-table">
        <div className="trace-thead">
          <div className="th th-ts">Timestamp</div>
          <div className="th th-msg">User Message</div>
          <div className="th th-resp">Bot Response</div>
          <div className="th th-cat">Category</div>
          <div className="th th-rt">Response Time</div>
        </div>
        <div className="trace-tbody">
          {traces.map(trace => {
            const colors = CATEGORY_COLORS[trace.category] || {};
            const isExpanded = expandedId === trace.id;
            return (
              <div key={trace.id} className={`trace-row ${isExpanded ? 'expanded' : ''}`}>
                <div
                  className="trace-row-main"
                  onClick={() => setExpandedId(isExpanded ? null : trace.id)}
                >
                  <div className="td td-ts">
                    <span className="font-mono">{formatTs(trace.timestamp)}</span>
                  </div>
                  <div className="td td-msg">
                    {isExpanded ? trace.user_message : truncate(trace.user_message, 90)}
                  </div>
                  <div className="td td-resp">
                    {isExpanded ? trace.bot_response : truncate(trace.bot_response, 90)}
                  </div>
                  <div className="td td-cat">
                    <span
                      className="cat-badge"
                      style={{ background: colors.bg, color: colors.text, borderColor: colors.border }}
                    >
                      {trace.category}
                    </span>
                  </div>
                  <div className="td td-rt">
                    <span className="font-mono rt-val">{formatMs(trace.response_time_ms)}</span>
                  </div>
                </div>
                {isExpanded && (
                  <div className="trace-detail">
                    <div className="detail-block">
                      <div className="detail-label">User Message</div>
                      <div className="detail-text">{trace.user_message}</div>
                    </div>
                    <div className="detail-block">
                      <div className="detail-label">Bot Response</div>
                      <div className="detail-text">{trace.bot_response}</div>
                    </div>
                    <div className="detail-meta">
                      <span className="font-mono">ID: {trace.id}</span>
                      <span className="font-mono">Logged: {new Date(trace.timestamp).toLocaleString()}</span>
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
