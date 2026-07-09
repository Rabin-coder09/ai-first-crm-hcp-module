import { useState, useRef, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { sendChatMessage } from '../features/chat/chatSlice';
import { fetchInteractions } from '../features/interactions/interactionsSlice';
import { showToast } from '../features/ui/uiSlice';
import { renderInlineMarkdown } from '../utils/markdown';
import './AIChatPanel.css';

function AIChatPanel() {
  const dispatch = useDispatch();
  const { sessionId, messages, status, lastToolCalls } = useSelector((state) => state.chat);
  const [input, setInput] = useState('');
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || status === 'loading') return;
    const message = input.trim();
    setInput('');
    const result = await dispatch(sendChatMessage({ session_id: sessionId, message }));
    dispatch(fetchInteractions());
    if (result.payload?.tool_calls?.length) {
      dispatch(showToast({ message: `AI used: ${result.payload.tool_calls.join(', ')}`, tone: 'success' }));
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="ai-chat-panel">
      <div className="ai-chat-header">
        <span className="ai-dot" />
        <div>
          <div className="ai-title">AI Assistant</div>
          <div className="ai-subtitle">Log interaction via chat</div>
        </div>
      </div>

      <div className="ai-chat-messages">
        {messages.length === 0 && (
          <div className="ai-empty-state">
            Log interaction details here (e.g., "Met Dr. Smith, discussed Product X efficacy,
            positive sentiment, shared brochure") or ask for help.
          </div>
        )}

        {messages.map((m, i) => (
          <div
            key={i}
            className={`chat-bubble chat-bubble-${m.role}`}
            dangerouslySetInnerHTML={{ __html: renderInlineMarkdown(m.message) }}
          />
        ))}

        {status === 'loading' && (
          <div className="chat-bubble chat-bubble-assistant chat-typing">
            <span className="dot" /><span className="dot" /><span className="dot" />
          </div>
        )}

        {lastToolCalls?.length > 0 && (
          <div className="tool-call-tag">
            🛠 Tool used: {lastToolCalls.join(', ')}
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      <div className="ai-chat-input-row">
        <textarea
          rows={1}
          placeholder="Describe interaction..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
        />
        <button className="btn-primary" onClick={handleSend} disabled={status === 'loading'}>
          Log
        </button>
      </div>
    </div>
  );
}

export default AIChatPanel;