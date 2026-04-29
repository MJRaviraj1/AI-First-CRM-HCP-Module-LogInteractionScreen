CREATE TABLE hcp_interactions (
  id BIGSERIAL PRIMARY KEY,
  hcp_name VARCHAR(160) NOT NULL,
  interaction_type VARCHAR(60) NOT NULL DEFAULT 'Meeting',
  interaction_date DATE NOT NULL,
  interaction_time TIME NOT NULL,
  attendees JSONB NOT NULL DEFAULT '[]',
  topics_discussed TEXT,
  materials_shared JSONB NOT NULL DEFAULT '[]',
  samples_distributed JSONB NOT NULL DEFAULT '[]',
  sentiment VARCHAR(20) NOT NULL DEFAULT 'Neutral',
  outcomes TEXT,
  follow_up_actions TEXT,
  ai_summary TEXT,
  extracted_entities JSONB NOT NULL DEFAULT '{}',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_hcp_interactions_hcp_name ON hcp_interactions (hcp_name);
CREATE INDEX idx_hcp_interactions_created_at ON hcp_interactions (created_at DESC);

