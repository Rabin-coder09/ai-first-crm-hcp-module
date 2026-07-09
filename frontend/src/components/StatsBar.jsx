import { useSelector } from 'react-redux';
import './StatsBar.css';

function StatsBar() {
  const interactions = useSelector((state) => state.interactions.list);

  const total = interactions.length;
  const positive = interactions.filter((i) => i.sentiment === 'positive').length;
  const negative = interactions.filter((i) => i.sentiment === 'negative').length;
  const uniqueHcps = new Set(interactions.map((i) => i.hcp_id)).size;

  const stats = [
    { label: 'Total Interactions', value: total, tone: 'default' },
    { label: 'Unique HCPs', value: uniqueHcps, tone: 'default' },
    { label: 'Positive Sentiment', value: positive, tone: 'positive' },
    { label: 'Needs Attention', value: negative, tone: 'negative' },
  ];

  return (
    <div className="stats-bar">
      {stats.map((s) => (
        <div className={`stat-card stat-${s.tone}`} key={s.label}>
          <div className="stat-value">{s.value}</div>
          <div className="stat-label">{s.label}</div>
        </div>
      ))}
    </div>
  );
}

export default StatsBar;