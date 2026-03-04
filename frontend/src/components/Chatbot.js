import React, { useState, useRef, useEffect } from 'react';
import { sendChat, createTrace } from '../utils/api';
import { CATEGORY_COLORS, formatMs } from '../utils/format';
import './Chatbot.css';

const SUGGESTIONS = [
  "Why was I charged $49 this month?",
  "I want to cancel my subscription.",
  "I can't log in to my account.",
  "Can I get a refund for my last payment?",
  "What's included in the Pro plan?",
];

export default function Chatbot({ onNewTrace }) {
  const [messages, setMessages] = useState([
    { role: 'bot', text: "Hi! I'm CloudBill Support. How can I help you today?", ts: Date.now() }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [lastTrace, setLastTrace] = useState(null);
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  async function handleSend(text) {
    const msg = (text || input).trim();
    if (!msg || loading) return;
    setInput('');
    setLastTrace(null);

    setMessages(prev => [...prev, { role: 'user', text: msg, ts: Date.now() }]);
    setLoading(true);

    try {
      // 1. Get chatbot response
      const chatRes = await sendChat(msg);

      setMessages(prev => [...prev, {
        role: 'bot',
        text: chatRes.response,
        ts: Date.now(),
        responseTimeMs: chatRes.response_time_ms,
      }]);

      // 2. Log trace & classify
      const trace = await createTrace({
        user_message: msg,
        bot_response: chatRes.response,
        response_time_ms: chatRes.response_time_ms,
      });

      setLastTrace(trace);
      onNewTrace(); // refresh dashboard data
    } catch (e) {
      setMessages(prev => [...prev, {
        role: 'bot',
        text: 'Sorry, something went wrong. Please try again.',
        ts: Date.now(),
        error: true,
      }]);
    } finally {
      setLoading(false);
    }
  }

  function handleKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  }

  return (
    <div className="chat-page">
      <div className="chat-container">
        <div className="chat-header">
          <div className="chat-header-info">
            <div className="chat-avatar">CB</div>
            <div>
              <div className="chat-name">CloudBill Support</div>
              <div className="chat-status"><span className="status-dot" /> Online</div>
            </div>
          </div>
          {lastTrace && (
            <div
              className="trace-pill"
              style={{
                '--pill-color': CATEGORY_COLORS[lastTrace.category]?.text,
                '--pill-bg': CATEGORY_COLORS[lastTrace.category]?.bg,
                '--pill-border': CATEGORY_COLORS[lastTrace.category]?.border,
              }}
            >
              <span className="pill-label">Classified as</span>
              <span className="pill-cat">{lastTrace.category}</span>
              <span className="pill-rt">{formatMs(lastTrace.response_time_ms)}</span>
            </div>
          )}
        </div>

        <div className="chat-messages">
          {messages.map((m, i) => (
            <div key={i} className={`chat-msg chat-msg--${m.role} ${m.error ? 'error' : ''}`}>
              <div className="msg-bubble">
                {m.text}
                {m.responseTimeMs && (
                  <span className="msg-meta">{formatMs(m.responseTimeMs)}</span>
                )}
              </div>
            </div>
          ))}
          {loading && (
            <div className="chat-msg chat-msg--bot">
              <div className="msg-bubble typing">
                <span /><span /><span />
              </div>
            </div>
          )}
          <div ref={endRef} />
        </div>

        {messages.length <= 2 && (
          <div className="suggestions">
            {SUGGESTIONS.map((s, i) => (
              <button key={i} className="suggestion-btn" onClick={() => handleSend(s)}>
                {s}
              </button>
            ))}
          </div>
        )}

        <div className="chat-input-row">
          <textarea
            className="chat-input"
            placeholder="Type a message..."
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            rows={1}
            disabled={loading}
          />
          <button
            className={`send-btn ${loading ? 'loading' : ''}`}
            onClick={() => handleSend()}
            disabled={loading || !input.trim()}
          >
            {loading ? '…' : '↑'}
          </button>
        </div>
      </div>
    </div>
  );
}
