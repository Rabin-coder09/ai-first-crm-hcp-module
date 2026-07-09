import { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchInteractions } from '../features/interactions/interactionsSlice';
import './InteractionHistory.css';

function timeAgo(dateStr) {
  const diffMs = Date.now() - new Date(dateStr).getTime();
  const mins = Math.floor(diffMs / 60000);
  if (mins < 1) return 'just now';
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  const days = Math.floor(hrs / 24);
  return `${days}d ago`;
}

function initials(name) {
  if (!name) return '?';
  return name
    .replace(/^Dr\.?\s*/i, '')
    .split(' ')
    .map((p) => p[0])
    .join('')
    .slice(0, 2)
    .toUpperCase();
}

function InteractionHistory() {
  const dispatch = useDispatch();
  const interactions = useSelector((state) => state.interactions.list);
  const hcps = useSelector((state) => state.hcps.list);

  useEffect(() => {
    dispatch(fetchInteractions());
  }, [dispatch]);

  const hcpName = (hcpId) => {
    const hcp = hcps.find((h) => h.id === hcpId);
    return hcp?.name || `HCP #${hcpId}`;
  };

  return (
    <div className="history-panel">
      <div className="history-header">
        <h2>Recent Interactions</h2>
        <span className="history-count">{interactions.length}</span>
      </div>

      {interactions.length === 0 && (
        <div className="history-empty">
          Nothing logged yet — use the form or the AI assistant above to log your first interaction.
        </div>
      )}

      <div className="history-list">
        {interactions.map((item) => (
          <div className={`history-item sentiment-border-${item.sentiment}`} key={item.id}>
            <div className="history-avatar">{initials(hcpName(item.hcp_id))}</div>
            <div className="history-content">
              <div className="history-top-row">
                <span className="history-hcp">{hcpName(item.hcp_id)}</span>
                <span className="history-time">{timeAgo(item.interaction_date)}</span>
              </div>
              <div className="history-topics">{item.topics_discussed}</div>
              <div className="history-meta-row">
                <span className={`badge badge-${item.sentiment}`}>{item.sentiment}</span>
                <span className="badge badge-type">{item.interaction_type}</span>
                <span className="badge badge-source">{item.created_via === 'chat' ? '🤖 via AI' : '📝 via form'}</span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default InteractionHistory;