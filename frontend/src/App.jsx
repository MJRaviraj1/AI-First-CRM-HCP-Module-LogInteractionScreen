import { AlertTriangle, Bot, Calendar, Clock, FileText, Mic, PackagePlus, Save, Search, Send, Sparkles, UserRound } from "lucide-react";
import { useState } from "react";
import { useDispatch, useSelector } from "react-redux";

import {
  addListItem,
  appendUserMessage,
  removeListItem,
  saveInteraction,
  sendAgentMessage,
  updateDraftField,
} from "./features/interaction/interactionSlice.js";

const interactionTypes = ["Meeting", "Call", "Email", "Conference", "Virtual"];
const sentiments = ["Positive", "Neutral", "Negative"];

function App() {
  const dispatch = useDispatch();
  const { draft, chat, suggestions, status, error, interactionId } = useSelector((state) => state.interaction);

  const setField = (field, value) => dispatch(updateDraftField({ field, value }));

  const submitForm = () => {
    dispatch(saveInteraction(draft));
  };

  return (
    <main className="page-shell">
      <section className="topbar">
        <div>
          <p className="eyebrow">AI-first CRM · HCP module</p>
          <h1>Log HCP Interaction</h1>
        </div>
        <div className="status-pill">
          <Sparkles size={16} />
          {status === "thinking" ? "AI reviewing" : status === "saving" ? "Saving" : "Ready"}
        </div>
      </section>

      <section className="workspace">
        <section className="panel form-panel" aria-label="Interaction details">
          <header className="panel-header">
            <div>
              <h2>Interaction Details</h2>
              <p>Structured CRM capture for compliant field reporting</p>
            </div>
            {interactionId && <span className="record-chip">Record #{interactionId}</span>}
          </header>

          <div className="field-grid">
            <Field label="HCP Name" icon={<UserRound size={16} />}>
              <input value={draft.hcp_name} onChange={(event) => setField("hcp_name", event.target.value)} placeholder="Search or select HCP..." />
            </Field>

            <Field label="Interaction Type">
              <select value={draft.interaction_type} onChange={(event) => setField("interaction_type", event.target.value)}>
                {interactionTypes.map((type) => (
                  <option key={type}>{type}</option>
                ))}
              </select>
            </Field>

            <Field label="Date" icon={<Calendar size={16} />}>
              <input type="date" value={draft.interaction_date} onChange={(event) => setField("interaction_date", event.target.value)} />
            </Field>

            <Field label="Time" icon={<Clock size={16} />}>
              <input type="time" value={draft.interaction_time?.slice(0, 5)} onChange={(event) => setField("interaction_time", event.target.value)} />
            </Field>
          </div>

          <TagInput label="Attendees" field="attendees" values={draft.attendees} placeholder="Enter names or search..." />

          <Field label="Topics Discussed">
            <textarea value={draft.topics_discussed} onChange={(event) => setField("topics_discussed", event.target.value)} placeholder="Enter key discussion points..." />
          </Field>

          <button className="ghost-action" type="button">
            <Mic size={16} />
            Summarize from Voice Note
          </button>

          <section className="subsection">
            <h3>Materials Shared / Samples Distributed</h3>
            <TagInput label="Materials Shared" field="materials_shared" values={draft.materials_shared} placeholder="Search/Add approved material..." actionIcon={<Search size={15} />} />
            <TagInput label="Samples Distributed" field="samples_distributed" values={draft.samples_distributed} placeholder="Add sample..." actionIcon={<PackagePlus size={15} />} />
          </section>

          <section className="sentiment-row">
            <h3>Observed/Inferred HCP Sentiment</h3>
            <div className="segmented">
              {sentiments.map((sentiment) => (
                <button
                  key={sentiment}
                  className={draft.sentiment === sentiment ? "active" : ""}
                  type="button"
                  onClick={() => setField("sentiment", sentiment)}
                >
                  {sentiment}
                </button>
              ))}
            </div>
          </section>

          <Field label="Outcomes">
            <textarea value={draft.outcomes} onChange={(event) => setField("outcomes", event.target.value)} placeholder="Key outcomes or agreements..." />
          </Field>

          <Field label="Follow-up Actions">
            <textarea value={draft.follow_up_actions} onChange={(event) => setField("follow_up_actions", event.target.value)} placeholder="Enter next steps or tasks..." />
          </Field>

          <section className="suggestions">
            <h3>AI Suggested Follow-ups</h3>
            {suggestions.map((suggestion) => (
              <button key={suggestion} type="button" onClick={() => setField("follow_up_actions", mergeText(draft.follow_up_actions, suggestion))}>
                + {suggestion}
              </button>
            ))}
          </section>

          {error && (
            <p className="error-text">
              <AlertTriangle size={15} />
              {error}
            </p>
          )}

          <footer className="form-actions">
            <button className="primary-action" type="button" onClick={submitForm} disabled={status === "saving"}>
              <Save size={17} />
              Save Interaction
            </button>
          </footer>
        </section>

        <AssistantPanel chat={chat} draft={draft} interactionId={interactionId} status={status} />
      </section>
    </main>
  );
}

function AssistantPanel({ chat, draft, interactionId, status }) {
  const dispatch = useDispatch();
  const [message, setMessage] = useState("");

  const submit = (event) => {
    event.preventDefault();
    if (!message.trim()) return;
    dispatch(appendUserMessage(message));
    dispatch(sendAgentMessage({ message, draft, interactionId }));
    setMessage("");
  };

  return (
    <aside className="panel assistant-panel" aria-label="AI assistant">
      <header className="assistant-header">
        <Bot size={21} />
        <div>
          <h2>AI Assistant</h2>
          <p>Log via chat or request sales support</p>
        </div>
      </header>

      <div className="messages">
        {chat.map((entry, index) => (
          <article className={`message ${entry.role}`} key={`${entry.role}-${index}`}>
            {entry.text}
          </article>
        ))}
        {status === "thinking" && <article className="message assistant">Thinking through the CRM fields...</article>}
      </div>

      <form className="chat-input" onSubmit={submit}>
        <input value={message} onChange={(event) => setMessage(event.target.value)} placeholder='Try "Met Dr. Smith, discussed efficacy, positive sentiment..."' />
        <button type="submit" disabled={status === "thinking"} aria-label="Send message">
          <Send size={17} />
        </button>
      </form>
    </aside>
  );
}

function Field({ label, icon, children }) {
  return (
    <label className="field">
      <span>
        {icon}
        {label}
      </span>
      {children}
    </label>
  );
}

function TagInput({ label, field, values, placeholder, actionIcon }) {
  const dispatch = useDispatch();
  const [value, setValue] = useState("");

  const add = () => {
    dispatch(addListItem({ field, value }));
    setValue("");
  };

  return (
    <section className="tag-field">
      <div className="tag-header">
        <h3>{label}</h3>
      </div>
      <div className="tag-entry">
        <input value={value} onChange={(event) => setValue(event.target.value)} placeholder={placeholder} onKeyDown={(event) => {
          if (event.key === "Enter") {
            event.preventDefault();
            add();
          }
        }} />
        <button type="button" onClick={add} aria-label={`Add ${label}`}>
          {actionIcon || <FileText size={15} />}
        </button>
      </div>
      <div className="tags">
        {values.length === 0 && <em>No items added.</em>}
        {values.map((item, index) => (
          <button key={`${item}-${index}`} type="button" onClick={() => dispatch(removeListItem({ field, index }))}>
            {item}
          </button>
        ))}
      </div>
    </section>
  );
}

function mergeText(current, addition) {
  return current ? `${current}\n${addition}` : addition;
}

export default App;

