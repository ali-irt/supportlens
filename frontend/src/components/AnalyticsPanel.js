import React from 'react';
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from 'recharts';
import { CATEGORY_COLORS, CHART_COLORS, formatMs } from '../utils/format';
import './AnalyticsPanel.css';

const ALL_CATS = ['Billing', 'Refund', 'Account Access', 'Cancellation', 'General Inquiry'];

export default function AnalyticsPanel({ analytics, loading }) {
  if (loading) return <div className="analytics-skeleton" />;
  if (!analytics) return null;

  const catMap = {};
  (analytics.category_breakdown || []).forEach(c => { catMap[c.category] = c; });

  const pieData = ALL_CATS
    .map(cat => ({ name: cat, value: catMap[cat]?.count || 0 }))
    .filter(d => d.value > 0);

  return (
    <div className="analytics-panel">
      {/* KPI Cards */}
      <div className="kpi-card kpi-total">
        <div className="kpi-label">Total Traces</div>
        <div className="kpi-value">{analytics.total_traces.toLocaleString()}</div>
      </div>
      <div className="kpi-card kpi-rt">
        <div className="kpi-label">Avg Response Time</div>
        <div className="kpi-value">{formatMs(Math.round(analytics.avg_response_time_ms))}</div>
      </div>

      {/* Category Breakdown Cards */}
      {ALL_CATS.map(cat => {
        const stat = catMap[cat];
        const colors = CATEGORY_COLORS[cat];
        return (
          <div
            key={cat}
            className="kpi-card kpi-cat"
            style={{ '--cat-color': colors.text, '--cat-bg': colors.bg, '--cat-border': colors.border }}
          >
            <div className="kpi-label">{cat}</div>
            <div className="kpi-value cat-value">{stat?.count ?? 0}</div>
            <div className="kpi-pct">{stat?.percentage ?? 0}%</div>
            <div className="kpi-bar">
              <div className="kpi-bar-fill" style={{ width: `${stat?.percentage ?? 0}%` }} />
            </div>
          </div>
        );
      })}

      {/* Mini Donut Chart */}
      {pieData.length > 0 && (
        <div className="kpi-card kpi-chart">
          <div className="kpi-label">Distribution</div>
          <ResponsiveContainer width="100%" height={120}>
            <PieChart>
              <Pie
                data={pieData}
                cx="50%"
                cy="50%"
                innerRadius={32}
                outerRadius={52}
                paddingAngle={2}
                dataKey="value"
              >
                {pieData.map((entry, i) => (
                  <Cell key={entry.name} fill={CATEGORY_COLORS[entry.name]?.text || CHART_COLORS[i % CHART_COLORS.length]} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{ background: 'var(--bg-raised)', border: '1px solid var(--border)', borderRadius: 6, fontSize: 12 }}
                labelStyle={{ color: 'var(--text-primary)' }}
                formatter={(v, name) => [`${v} traces`, name]}
              />
            </PieChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}
