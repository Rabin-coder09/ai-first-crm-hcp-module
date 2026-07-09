import { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { clearToast } from '../features/ui/uiSlice';
import './Toast.css';

function Toast() {
  const dispatch = useDispatch();
  const toast = useSelector((state) => state.ui.toast);

  useEffect(() => {
    if (!toast) return;
    const timer = setTimeout(() => dispatch(clearToast()), 3500);
    return () => clearTimeout(timer);
  }, [toast, dispatch]);

  if (!toast) return null;

  return (
    <div className={`toast toast-${toast.tone}`} key={toast.id}>
      <span className="toast-icon">{toast.tone === 'success' ? '✓' : '⚠'}</span>
      {toast.message}
    </div>
  );
}

export default Toast;