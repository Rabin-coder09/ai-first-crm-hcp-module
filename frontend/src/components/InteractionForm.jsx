import { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  updateFormField,
  addMaterial,
  addSample,
  createInteraction,
  fetchFollowUpSuggestion,
  resetForm,
} from '../features/interactions/interactionsSlice';
import './InteractionForm.css';

function InteractionForm() {
  const dispatch = useDispatch();
  const form = useSelector((state) => state.interactions.form);
  const followUpSuggestion = useSelector((state) => state.interactions.followUpSuggestion);
  const status = useSelector((state) => state.interactions.status);

  const [materialInput, setMaterialInput] = useState('');
  const [sampleInput, setSampleInput] = useState('');

  const handleChange = (field) => (e) => {
    dispatch(updateFormField({ field, value: e.target.value }));
  };

  const handleAddMaterial = () => {
    if (!materialInput.trim()) return;
    dispatch(addMaterial({ material_name: materialInput.trim(), material_type: 'document' }));
    setMaterialInput('');
  };

  const handleAddSample = () => {
    if (!sampleInput.trim()) return;
    dispatch(addSample({ sample_name: sampleInput.trim(), quantity: 1 }));
    setSampleInput('');
  };

  const handleGetSuggestions = () => {
    if (!form.topics_discussed.trim()) return;
    dispatch(
      fetchFollowUpSuggestion({
        topics_discussed: form.topics_discussed,
        sentiment: form.sentiment,
      })
    );
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    await dispatch(
      createInteraction({
        ...form,
        created_via: 'form',
      })
    );
  };

  return (
    <form className="interaction-form" onSubmit={handleSubmit}>
      <h2 className="form-section-title">Interaction Details</h2>

      <div className="form-row">
        <div className="form-field">
          <label>HCP Name</label>
          <input
            type="text"
            placeholder="Search or select HCP..."
            value={form.hcp_name}
            onChange={handleChange('hcp_name')}
          />
        </div>
        <div className="form-field">
          <label>Interaction Type</label>
          <select value={form.interaction_type} onChange={handleChange('interaction_type')}>
            <option value="meeting">Meeting</option>
            <option value="call">Call</option>
            <option value="email">Email</option>
            <option value="conference">Conference</option>
            <option value="virtual">Virtual</option>
          </select>
        </div>
      </div>

      <div className="form-row">
        <div className="form-field">
          <label>Date</label>
          <input
            type="date"
            value={form.interaction_date.slice(0, 10)}
            onChange={(e) =>
              dispatch(
                updateFormField({
                  field: 'interaction_date',
                  value: new Date(e.target.value).toISOString(),
                })
              )
            }
          />
        </div>
        <div className="form-field">
          <label>Attendees</label>
          <input
            type="text"
            placeholder="Enter names or search..."
            value={form.attendees}
            onChange={handleChange('attendees')}
          />
        </div>
      </div>

      <div className="form-field">
        <label>Topics Discussed</label>
        <textarea
          rows={3}
          placeholder="Enter key discussion points..."
          value={form.topics_discussed}
          onChange={handleChange('topics_discussed')}
        />
      </div>

      <div className="form-field">
        <label>Materials Shared / Samples Distributed</label>
        <div className="chip-row">
          <input
            type="text"
            placeholder="Add material (e.g. Brochure)"
            value={materialInput}
            onChange={(e) => setMaterialInput(e.target.value)}
          />
          <button type="button" className="btn-secondary" onClick={handleAddMaterial}>
            Add Material
          </button>
        </div>
        <div className="chip-list">
          {form.materials.length === 0 && <span className="empty-hint">No materials added.</span>}
          {form.materials.map((m, i) => (
            <span className="chip" key={i}>{m.material_name}</span>
          ))}
        </div>

        <div className="chip-row">
          <input
            type="text"
            placeholder="Add sample name"
            value={sampleInput}
            onChange={(e) => setSampleInput(e.target.value)}
          />
          <button type="button" className="btn-secondary" onClick={handleAddSample}>
            Add Sample
          </button>
        </div>
        <div className="chip-list">
          {form.samples.length === 0 && <span className="empty-hint">No samples added.</span>}
          {form.samples.map((s, i) => (
            <span className="chip" key={i}>{s.sample_name}</span>
          ))}
        </div>
      </div>

      <div className="form-field">
        <label>Observed / Inferred HCP Sentiment</label>
        <div className="sentiment-row">
          {['positive', 'neutral', 'negative'].map((s) => (
            <label key={s} className={`sentiment-option sentiment-${s}`}>
              <input
                type="radio"
                name="sentiment"
                value={s}
                checked={form.sentiment === s}
                onChange={handleChange('sentiment')}
              />
              {s.charAt(0).toUpperCase() + s.slice(1)}
            </label>
          ))}
        </div>
      </div>

      <div className="form-field">
        <label>Outcomes</label>
        <textarea
          rows={2}
          placeholder="Key outcomes or agreements..."
          value={form.outcomes}
          onChange={handleChange('outcomes')}
        />
      </div>

      <div className="form-field">
        <div className="label-row">
          <label>Follow-up Actions</label>
          <button type="button" className="btn-link" onClick={handleGetSuggestions}>
            ✨ Suggest follow-ups
          </button>
        </div>
        <textarea
          rows={2}
          placeholder="Enter next steps or tasks..."
          value={form.follow_up_actions}
          onChange={handleChange('follow_up_actions')}
        />
        {followUpSuggestion && (
          <div className="ai-suggestion-box">
            <strong>AI Suggested Follow-ups:</strong>
            <p>{followUpSuggestion}</p>
          </div>
        )}
      </div>

      <div className="form-actions">
        <button type="button" className="btn-secondary" onClick={() => dispatch(resetForm())}>
          Clear
        </button>
        <button type="submit" className="btn-primary" disabled={status === 'loading'}>
          {status === 'loading' ? 'Logging...' : 'Log Interaction'}
        </button>
      </div>
    </form>
  );
}

export default InteractionForm;