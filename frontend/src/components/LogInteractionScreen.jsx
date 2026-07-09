import { useEffect } from 'react';
import { useDispatch } from 'react-redux';
import InteractionForm from './InteractionForm';
import AIChatPanel from './AIChatPanel';
import StatsBar from './StatsBar';
import InteractionHistory from './InteractionHistory';
import Toast from './Toast';
import { fetchHcps } from '../features/hcps/hcpsSlice';
import { fetchInteractions } from '../features/interactions/interactionsSlice';
import './LogInteractionScreen.css';

function LogInteractionScreen() {
  const dispatch = useDispatch();

  useEffect(() => {
    dispatch(fetchHcps());
    dispatch(fetchInteractions());
  }, [dispatch]);

  return (
    <div className="screen">
      <header className="screen-header">
        <h1>Log HCP Interaction</h1>
        <p className="screen-subtitle">
          Record a field visit using the structured form, or describe it naturally to the AI assistant.
        </p>
      </header>

      <StatsBar />

      <div className="screen-body">
        <div className="screen-main-col">
          <InteractionForm />
          <InteractionHistory />
        </div>
        <AIChatPanel />
      </div>

      <Toast />
    </div>
  );
}

export default LogInteractionScreen;