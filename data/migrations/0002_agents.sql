-- =========================================================
-- AutoCTO Agents Migration
-- =========================================================

-- =========================================================
-- Agent Memory
-- =========================================================

CREATE TABLE agent_memories (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  agent_id TEXT NOT NULL
    REFERENCES agents(id)
    ON DELETE CASCADE,

  key TEXT NOT NULL,

  value JSONB NOT NULL DEFAULT '{}'::JSONB,

  namespace TEXT DEFAULT 'default',

  expires_at TIMESTAMPTZ,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  UNIQUE (
    agent_id,
    namespace,
    key
  )
);

CREATE INDEX idx_agent_memories_agent_id
ON agent_memories(agent_id);

CREATE INDEX idx_agent_memories_namespace
ON agent_memories(namespace);

CREATE INDEX idx_agent_memories_expires_at
ON agent_memories(expires_at);

-- =========================================================
-- Agent Conversations
-- =========================================================

CREATE TABLE agent_conversations (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  agent_id TEXT NOT NULL
    REFERENCES agents(id)
    ON DELETE CASCADE,

  user_id TEXT
    REFERENCES users(id)
    ON DELETE SET NULL,

  title TEXT,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_agent_conversations_agent_id
ON agent_conversations(agent_id);

CREATE INDEX idx_agent_conversations_user_id
ON agent_conversations(user_id);

-- =========================================================
-- Agent Messages
-- =========================================================

CREATE TABLE agent_messages (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  conversation_id TEXT NOT NULL
    REFERENCES agent_conversations(id)
    ON DELETE CASCADE,

  role TEXT NOT NULL,

  content TEXT NOT NULL,

  tokens INTEGER DEFAULT 0,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_agent_messages_conversation_id
ON agent_messages(conversation_id);

CREATE INDEX idx_agent_messages_role
ON agent_messages(role);

CREATE INDEX idx_agent_messages_created_at
ON agent_messages(created_at);

-- =========================================================
-- Agent Tools
-- =========================================================

CREATE TABLE agent_tools (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  agent_id TEXT NOT NULL
    REFERENCES agents(id)
    ON DELETE CASCADE,

  name TEXT NOT NULL,

  description TEXT,

  enabled BOOLEAN NOT NULL DEFAULT TRUE,

  timeout_ms INTEGER NOT NULL DEFAULT 30000,

  permissions TEXT[] DEFAULT ARRAY[]::TEXT[],

  configuration JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  UNIQUE (
    agent_id,
    name
  )
);

CREATE INDEX idx_agent_tools_agent_id
ON agent_tools(agent_id);

CREATE INDEX idx_agent_tools_enabled
ON agent_tools(enabled);

-- =========================================================
-- Agent Tool Executions
-- =========================================================

CREATE TABLE agent_tool_executions (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  agent_execution_id TEXT NOT NULL
    REFERENCES agent_executions(id)
    ON DELETE CASCADE,

  tool_id TEXT
    REFERENCES agent_tools(id)
    ON DELETE SET NULL,

  tool_name TEXT NOT NULL,

  input JSONB DEFAULT '{}'::JSONB,

  output JSONB,

  success BOOLEAN NOT NULL DEFAULT FALSE,

  error TEXT,

  duration_ms INTEGER DEFAULT 0,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_agent_tool_executions_agent_execution_id
ON agent_tool_executions(agent_execution_id);

CREATE INDEX idx_agent_tool_executions_tool_id
ON agent_tool_executions(tool_id);

-- =========================================================
-- Agent Knowledge Base
-- =========================================================

CREATE TABLE agent_knowledge (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  agent_id TEXT NOT NULL
    REFERENCES agents(id)
    ON DELETE CASCADE,

  title TEXT NOT NULL,

  content TEXT NOT NULL,

  embedding VECTOR(1536),

  source TEXT,

  metadata JSONB DEFAULT '{}'::JSONB,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_agent_knowledge_agent_id
ON agent_knowledge(agent_id);

CREATE INDEX idx_agent_knowledge_source
ON agent_knowledge(source);

-- =========================================================
-- Agent Tasks
-- =========================================================

CREATE TABLE agent_tasks (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  agent_id TEXT NOT NULL
    REFERENCES agents(id)
    ON DELETE CASCADE,

  workflow_execution_id TEXT
    REFERENCES workflow_executions(id)
    ON DELETE SET NULL,

  title TEXT NOT NULL,

  description TEXT,

  priority TEXT NOT NULL DEFAULT 'NORMAL',

  status TEXT NOT NULL DEFAULT 'PENDING',

  input JSONB DEFAULT '{}'::JSONB,

  output JSONB,

  error TEXT,

  assigned_at TIMESTAMPTZ,

  completed_at TIMESTAMPTZ,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_agent_tasks_agent_id
ON agent_tasks(agent_id);

CREATE INDEX idx_agent_tasks_status
ON agent_tasks(status);

CREATE INDEX idx_agent_tasks_priority
ON agent_tasks(priority);

-- =========================================================
-- Agent Metrics
-- =========================================================

CREATE TABLE agent_metrics (
  id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,

  agent_id TEXT NOT NULL
    REFERENCES agents(id)
    ON DELETE CASCADE,

  executions_count INTEGER NOT NULL DEFAULT 0,

  success_count INTEGER NOT NULL DEFAULT 0,

  failure_count INTEGER NOT NULL DEFAULT 0,

  average_latency_ms INTEGER DEFAULT 0,

  total_tokens_used BIGINT DEFAULT 0,

  estimated_total_cost NUMERIC(14, 6) DEFAULT 0,

  last_execution_at TIMESTAMPTZ,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  UNIQUE (agent_id)
);

CREATE INDEX idx_agent_metrics_agent_id
ON agent_metrics(agent_id);

-- =========================================================
-- Triggers
-- =========================================================

CREATE TRIGGER trg_agent_memories_updated_at
BEFORE UPDATE ON agent_memories
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_agent_conversations_updated_at
BEFORE UPDATE ON agent_conversations
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_agent_tools_updated_at
BEFORE UPDATE ON agent_tools
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_agent_knowledge_updated_at
BEFORE UPDATE ON agent_knowledge
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_agent_tasks_updated_at
BEFORE UPDATE ON agent_tasks
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_agent_metrics_updated_at
BEFORE UPDATE ON agent_metrics
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

-- =========================================================
-- Full Text Search
-- =========================================================

CREATE INDEX idx_agent_knowledge_search
ON agent_knowledge
USING GIN (
  to_tsvector(
    'english',
    title || ' ' || content
  )
);

-- =========================================================
-- Migration Complete
-- =========================================================