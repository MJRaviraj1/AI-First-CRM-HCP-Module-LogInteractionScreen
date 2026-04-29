# AI-First HCP CRM Module Architecture

## Log Interaction Screen

The screen is built for field representatives who need fast, accurate, compliant capture after an HCP visit. It supports two modes at the same time:

- Structured form for reps who already know the required CRM fields.
- Conversational AI assistant for reps who prefer to type natural notes like: "Met Dr. Sharma, discussed Product X efficacy, positive sentiment, shared Phase III PDF."

Both modes update the same interaction draft so the rep can start in chat, review the structured fields, edit details, and submit.

## LangGraph Agent Role

The LangGraph agent is the orchestration layer between the user interface, the Groq LLM, CRM data, and domain-specific sales tools. It classifies the rep's intent, routes the request to a tool, uses the LLM for summarization and field extraction, and returns normalized data to the UI.

The agent helps with:

- Capturing unstructured HCP notes.
- Extracting HCP name, topics, sentiment, outcomes, materials, and follow-ups.
- Editing existing CRM records.
- Recommending approved next best actions.
- Checking for basic compliance risk signals.

## Required Tools

1. `log_interaction`
   - Captures interaction data from structured or conversational input.
   - Uses Groq `gemma2-9b-it` to summarize notes, infer sentiment, extract entities, and normalize fields.
   - Persists data to SQL through FastAPI.

2. `edit_interaction`
   - Modifies an existing interaction record.
   - Accepts natural language corrections such as "change sentiment to positive and add Dr. Mehta as attendee."
   - Uses LLM extraction, merges the update with the saved record, and writes a patch.

3. `suggest_followups`
   - Generates sales next steps based on topics, sentiment, samples, and outcomes.
   - Examples: schedule next visit, send approved clinical material, add to advisory board invite list.

4. `find_hcp_profile`
   - Retrieves HCP context such as specialty, tier, preferred channel, and last discussion topic.
   - In production this would query master data and territory alignment tables.

5. `recommend_materials`
   - Suggests approved materials for the interaction, such as efficacy reprints, safety one-pagers, or access support sheets.
   - Uses topics and outcomes as inputs.

6. `compliance_check`
   - Flags risky terms like off-label claims or inappropriate guarantees.
   - Returns a compliance status before submission.

## Backend Components

- FastAPI routes expose interaction CRUD and agent chat.
- SQLAlchemy models persist interaction details.
- LangGraph manages agent state and tool routing.
- Groq ChatGroq client calls `gemma2-9b-it`; `llama-3.3-70b-versatile` is available for richer context summarization.

## Database Choice

The backend accepts any SQLAlchemy database URL. For production, PostgreSQL is recommended because JSONB is useful for flexible CRM entities such as attendees, extracted entities, materials, samples, compliance flags, and AI metadata.

