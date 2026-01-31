# Context Persistence System Design for ASUS GX10

**Specification ID:** SPEC-GX10-001
**Status:** Design Document
**Version:** 1.0.0
**Date:** 2026-01-31
**Target Environment:** ASUS GX10 Workstation (Long-running LLM development sessions)

---

## Executive Summary

This document outlines a comprehensive context persistence system designed to address the limitations of long-running LLM development sessions on ASUS GX10 workstations. The proposed hybrid solution combines enhanced Memory MCP, RAG-based semantic search, and file-based persistence to provide seamless session resume capabilities, intelligent context compression, and decision tracking across multi-day development workflows.

### Problem Statement

Current limitations in Claude Code development sessions:

- **Context Loss**: Long-running sessions (hours/days) lose critical context due to token limits
- **Session Fragility**: System reboots, crashes, or context limit breaks require complete re-explanation
- **Knowledge Attrition**: Decisions, preferences, and progress must be repeatedly re-established
- **Token Inefficiency**: Manual re-education wastes valuable token budget on repetitive context setting
- **Disconnected Workflows**: No continuity between Alfred, sub-agents, and across SPEC workflow phases

### Proposed Solution

A **Hybrid Context Persistence Architecture (HCPA)** that provides:

1. **Automatic Context Saving**: Incremental persistence of decisions, progress checkpoints, and specifications
2. **Intelligent Compression**: Progressive summarization maintaining critical information while reducing token overhead
3. **Semantic Retrieval**: RAG-based search for relevant historical context
4. **Seamless Resume**: Restoration of conversation state, task progress, and project context
5. **Agent Coordination**: Shared context across Alfred and sub-agents via enhanced Memory MCP

---

## System Architecture

### Component Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     Claude Code Interface                        │
│                    (User Conversation Layer)                     │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Alfred Orchestrator                         │
│                   (Session Management Layer)                     │
│  - Auto-save triggers (milestones, phase transitions)            │
│  - Context compression orchestration                             │
│  - Resume state reconstruction                                   │
└─────┬─────────────┬─────────────┬─────────────┬─────────────────┘
      │             │             │             │
      ▼             ▼             ▼             ▼
┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────────┐
│ Enhanced │  │  RAG     │  │ Context  │  │   File-Based │
│  Memory  │  │  Engine  │  │ Compress │  │   Storage   │
│   MCP    │  │          │  │          │  │             │
└────┬─────┘  └────┬─────┘  └────┬─────┘  └──────┬──────┘
     │              │              │               │
     ▼              ▼              ▼               ▼
┌─────────┐   ┌─────────┐   ┌─────────┐    ┌──────────────┐
│  Redis  │   │ChromaDB │   │  LLM    │    │ .claude/     │
│  Cache  │   │Vectors  │   │Summary │    │  session/    │
└─────────┘   └─────────┘   └─────────┘    │  context/    │
                                            │  decisions/  │
                                            └──────────────┘
```

### Data Flow

#### Context Preservation Flow

1. **Trigger Detection**: Alfred identifies save points (SPEC completion, phase transition, significant decision)
2. **Context Extraction**: Extract relevant state (decisions, progress, user preferences, conversation excerpts)
3. **Classification**: Categorize context type (requirement, architecture, decision, progress, user_pref)
4. **Storage Strategy**:
   - Hot path (frequent access): Enhanced Memory MCP with Redis backing
   - Warm path (semantic retrieval): RAG engine with vector embeddings
   - Cold path (long-term archive): File-based JSON with git versioning
5. **Indexing**: Update semantic search indexes and graph relationships

#### Session Resume Flow

1. **State Detection**: Alfred detects new session or context limit approach
2. **Reconstruction Query**: Retrieve recent session state, active SPEC, pending tasks
3. **Semantic Enrichment**: Fetch relevant historical context via RAG search
4. **Progress Restoration**: Rehydrate task state, decision history, conversation context
5. **Verification**: Validate context completeness with user

---

## Implementation Approach Comparison

### Option A: Enhanced Memory MCP (Simple Extension)

**Architecture:**
- Extend existing Memory MCP with structured storage schemas
- Add compression and summarization capabilities
- Implement hierarchical key-value storage
- Simple version tracking

**Pros:**
- Leverages existing MCP infrastructure
- Minimal new dependencies
- Quick implementation (1-2 weeks)
- Low operational complexity

**Cons:**
- Limited semantic search capability
- No relationship graph between artifacts
- Scaling challenges with large context
- Limited query capabilities

**ASUS GX10 Suitability:** ⭐⭐⭐ (Good for basic persistence, lacks advanced features)

### Option B: RAG-Based System (Full Vector Database)

**Architecture:**
- ChromaDB or Weaviate for vector storage
- OpenAI/Claude embeddings for semantic search
- Context chunking and retrieval strategies
- Automatic summarization pipeline

**Pros:**
- Powerful semantic search
- Intelligent context retrieval
- Scales to large context bases
- Automatic relevance ranking

**Cons:**
- High operational complexity
- Significant infrastructure overhead
- Embedding costs (API or compute)
- Longer implementation (4-6 weeks)

**ASUS GX10 Suitability:** ⭐⭐⭐⭐⭐ (Ideal for workstation with ample resources)

### Option C: Hybrid Approach (Recommended)

**Architecture:**
- **Layer 1 - Hot Cache**: Enhanced Memory MCP with Redis for instant access (<50ms)
- **Layer 2 - Semantic Search**: ChromaDB with local embeddings for context retrieval (<200ms)
- **Layer 3 - Persistent Storage**: File-based JSON with git versioning for long-term archive
- **Layer 4 - Compression**: LLM-based progressive summarization for token optimization

**Pros:**
- Balanced performance and complexity
- Graceful degradation (layers operate independently)
- Optimal for ASUS GX10 resources (32GB+ RAM, strong CPU)
- Flexible scaling path
- Best of both worlds: speed + intelligence

**Cons:**
- Moderate implementation complexity (2-3 weeks)
- Multiple integration points
- Requires monitoring of 3 subsystems

**ASUS GX10 Suitability:** ⭐⭐⭐⭐⭐ (Optimal balance for high-performance workstation)

### Recommendation

**Adopt Option C (Hybrid Approach)** for ASUS GX10 deployment.

**Rationale:**
1. ASUS GX10 provides ample resources for multi-layer architecture
2. Hybrid approach provides immediate benefits (Layer 1) while enabling advanced features (Layers 2-4)
3. Graceful degradation ensures system reliability
4. Phased implementation allows incremental value delivery

---

## Data Models

### Session State Schema

```json
{
  "session_id": "uuid-v4",
  "created_at": "ISO8601 timestamp",
  "last_updated": "ISO8601 timestamp",
  "user_profile": {
    "language": "ko",
    "coding_style": "descriptive",
    "expertise_level": "senior"
  },
  "active_spec": {
    "spec_id": "SPEC-001",
    "phase": "run",
    "progress_percentage": 65
  },
  "pending_tasks": [
    {
      "task_id": "task-uuid",
      "description": "Implement JWT authentication",
      "agent": "expert-backend",
      "status": "in_progress"
    }
  ],
  "conversation_context": {
    "recent_messages": "last 10 messages",
    "key_decisions": ["decision summaries"],
    "compression_token_count": 2000
  }
}
```

### Decision Tracking Schema

```json
{
  "decision_id": "uuid-v4",
  "timestamp": "ISO8601 timestamp",
  "spec_id": "SPEC-001",
  "category": "architecture",
  "title": "JWT with refresh token rotation",
  "rationale": "Security requirement from SPEC-001",
  "alternatives_considered": [
    "OAuth2 provider",
    "Session-based auth"
  ],
  "tradeoffs": {
    "pros": ["No external dependencies", "Stateless scaling"],
    "cons": ["Token revocation complexity", "Refresh token management"]
  },
  "related_decisions": ["decision-uuid-1", "decision-uuid-2"],
  "implementation_notes": "Use httpOnly cookies for refresh tokens"
}
```

### Context Compression Schema

```json
{
  "compression_id": "uuid-v4",
  "original_token_count": 15000,
  "compressed_token_count": 3000,
  "compression_ratio": 5.0,
  "method": "llm_summarization",
  "summary": {
    "key_points": [
      "JWT authentication pattern selected",
      "PostgreSQL with SQLAlchemy 2.0",
      "FastAPI for REST API"
    ],
    "decisions_made": 5,
    "artifacts_created": ["api-spec.yaml", "db-schema.sql"]
  },
  "preserved_details": [
    "SPEC-001 requirements",
    "Architecture diagrams",
    "API endpoints"
  ],
  "created_at": "ISO8601 timestamp"
}
```

### Vector Embedding Schema (ChromaDB)

```json
{
  "id": "ctx-uuid-v4",
  "embedding": [0.123, 0.456, ...], // 1536-dimensional OpenAI embedding
  "metadata": {
    "spec_id": "SPEC-001",
    "category": "architecture",
    "timestamp": "ISO8601",
    "agent": "manager-strategy",
    "phase": "plan"
  },
  "document": "Full text content for semantic search",
  "collection": "context_store"
}
```

---

## Implementation Roadmap

### Phase 1: Foundation (Week 1-2)

**Goal:** Basic context persistence with Enhanced Memory MCP

**Deliverables:**

1. **Enhanced Memory MCP Server**
   - Extend `@modelcontextprotocol/server-memory` with structured schemas
   - Implement hierarchical key-value storage (handoff_, context_, decision_)
   - Add Redis backing for persistent cache
   - Implement basic version tracking

2. **Alfred Integration**
   - Auto-save hooks at phase transitions (Plan → Run → Sync)
   - Context extraction and storage triggers
   - Session state management in `.claude/session/`

3. **Basic Resume Capability**
   - Session state restoration on startup
   - Load last active SPEC and phase
   - Restore user preferences from Memory MCP

**Success Criteria:**
- Session state persists across Claude restarts
- User preferences maintained without re-specification
- SPEC context available in new sessions
- <100ms retrieval latency for hot path queries

**File Structure:**
```
.claude/
├── session/
│   ├── state.json              # Current session state
│   ├── history/                # Session history snapshots
│   │   └── 2026-01-31_session.json
├── context/
│   ├── decisions/              # Decision records
│   │   └── SPEC-001_decisions.json
│   └── summaries/              # Compressed context
│       └── 2026-01-31_summary.json
└── mcp-servers/
    └── memory-enhanced/
        ├── server.py           # Enhanced Memory MCP
        ├── schemas.py          # Data models
        └── redis_client.py     # Redis integration
```

### Phase 2: Semantic Search (Week 3-4)

**Goal:** Intelligent context retrieval via RAG

**Deliverables:**

1. **ChromaDB Integration**
   - Local ChromaDB instance for vector storage
   - OpenAI embedding API or local sentence-transformers
   - Context chunking strategies (by SPEC, by phase, by category)
   - Semantic search API

2. **Embedding Pipeline**
   - Automatic embedding of new context
   - Metadata enrichment (spec_id, phase, category, timestamp)
   - Incremental index updates
   - Embedding cache for repeated queries

3. **Semantic Retrieval**
   - Query expansion and reformulation
   - Relevance ranking and filtering
   - Context-aware result fusion
   - Retrieval optimization (top-k, threshold filtering)

**Success Criteria:**
- Semantic search returns relevant historical context in <200ms
- Retrieval precision >80% for architecture decision queries
- Automatic embedding of new context within 5 seconds of storage
- Support for natural language queries ("What was the JWT decision?")

**Integration Points:**
```python
# Enhanced Memory MCP with semantic search
class EnhancedMemoryMCP:
    def __init__(self):
        self.redis = RedisClient()
        self.chromadb = ChromaDBClient()
        self.local_cache = {}  # Hot cache

    async def store_context(self, key: str, value: dict, metadata: dict):
        # Store in Redis for fast access
        await self.redis.set(key, value)

        # Create embedding and store in ChromaDB
        embedding = await self.create_embedding(value)
        await self.chromadb.add(
            documents=[value["content"]],
            embeddings=[embedding],
            metadatas=[metadata]
        )

    async def semantic_search(self, query: str, spec_id: str = None, top_k: int = 5):
        results = await self.chromadb.query(
            query_texts=[query],
            n_results=top_k,
            where={"spec_id": spec_id} if spec_id else None
        )
        return results
```

### Phase 3: Auto-Resume & Compression (Week 5-6)

**Goal:** Seamless session restoration and token optimization

**Deliverables:**

1. **Intelligent Session Resume**
   - Automatic detection of session break (reboot, crash, timeout)
   - Progressive context restoration (critical → optional)
   - Context gap detection and user validation
   - Resume workflow orchestration

2. **Context Compression Pipeline**
   - LLM-based summarization (Claude API or local LLM)
   - Progressive summarization (hourly → daily → weekly)
   - Decision extraction and preservation
   - Artifact reference preservation

3. **Token Budget Optimization**
   - Context cost analysis (storage vs. retrieval)
   - Automatic compression triggers (token limit approach)
   - Compression quality metrics (information retention)
   - User-controlled compression thresholds

**Success Criteria:**
- Session resume restores 90%+ of critical context automatically
- Compressed context retains >95% of decision rationale
- Token savings >60% for multi-day sessions
- User validation time <2 minutes per resume

**Resume Workflow:**
```python
async def resume_session(session_id: str):
    # 1. Load session state
    state = await load_session_state(session_id)

    # 2. Restore user preferences
    apply_user_preferences(state["user_profile"])

    # 3. Restore active SPEC context
    spec_context = await semantic_search(
        query=f"SPEC {state['active_spec']['spec_id']} requirements architecture",
        spec_id=state["active_spec"]["spec_id"],
        top_k=10
    )

    # 4. Restore decision history
    decisions = await load_decisions(
        spec_id=state["active_spec"]["spec_id"]
    )

    # 5. Rehydrate task progress
    tasks = await load_pending_tasks(session_id)

    # 6. Present context summary to user for validation
    return compile_resume_summary(state, spec_context, decisions, tasks)
```

---

## Integration Points

### Alfred Orchestration Integration

**Save Triggers:**
```python
# In Alfred workflow hooks
class WorkflowHooks:
    async def on_spec_completion(self, spec_id: str, spec_content: dict):
        await context_manager.store_context(
            key=f"context_{spec_id}_requirements",
            value=spec_content,
            metadata={"category": "requirements", "agent": "manager-spec"}
        )

    async def on_phase_transition(self, spec_id: str, from_phase: str, to_phase: str):
        await context_manager.store_context(
            key=f"handoff_{from_phase}_{to_phase}_{spec_id}",
            value={"progress": get_current_progress(spec_id)},
            metadata={"category": "handoff", "phase": to_phase}
        )

    async def on_decision(self, spec_id: str, decision: dict):
        await context_manager.store_decision(
            spec_id=spec_id,
            decision=decision,
            relationships=extract_related_decisions(decision)
        )
```

**Resume Triggers:**
```python
# On session start or context limit
async def on_session_start():
    if await detect_session_break():
        resume_state = await context_manager.resume_session()
        present_resume_summary(resume_state)
        await validate_context_with_user(resume_state)
```

### Sub-Agent Integration

**Context Retrieval Pattern:**
```python
# expert-backend example
class ExpertBackendAgent:
    async def execute_task(self, spec_id: str, task: dict):
        # Retrieve relevant context
        requirements = await context_manager.retrieve(
            key=f"context_{spec_id}_requirements"
        )

        architecture = await context_manager.semantic_search(
            query=f"API architecture database authentication {spec_id}",
            top_k=5
        )

        # Execute with enriched context
        result = await self.implement(requirements, architecture, task)

        # Store new context
        await context_manager.store_context(
            key=f"context_{spec_id}_api",
            value=result["api_spec"],
            metadata={"category": "api", "agent": "expert-backend"}
        )

        return result
```

### SPEC Workflow Integration

**Plan Phase (manager-spec):**
```python
# After SPEC creation
await context_manager.store_context(
    key=f"context_{spec_id}_requirements",
    value={
        "summary": spec_summary,
        "acceptance_criteria": criteria,
        "tech_decisions": tech_stack,
        "constraints": constraints
    },
    metadata={"phase": "plan", "agent": "manager-spec"}
)

await context_manager.create_handoff(
    from_agent="manager-spec",
    to_agent="manager-ddd",
    spec_id=spec_id,
    context=spec_summary
)
```

**Run Phase (manager-ddd):**
```python
# On phase start
handoff = await context_manager.retrieve_handoff(
    from_agent="manager-spec",
    to_agent="manager-ddd",
    spec_id=spec_id
)

requirements = await context_manager.retrieve(
    key=f"context_{spec_id}_requirements"
)

# Execute DDD cycle with context
```

**Sync Phase (manager-docs):**
```python
# Gather all context for documentation
all_context = await context_manager.semantic_search(
    query=f"All context for {spec_id}",
    spec_id=spec_id,
    top_k=50
)

generate_documentation(all_context)
```

---

## Performance Considerations

### ASUS GX10 Resource Optimization

**Assumed Specifications:**
- CPU: High-performance multi-core (Intel i9 / AMD Ryzen 9)
- RAM: 32GB+ (adequate for in-memory caching)
- Storage: NVMe SSD (fast file I/O)
- Network: Local development (no API latency)

**Resource Allocation:**

| Component | RAM Usage | CPU Usage | Storage | Notes |
|-----------|-----------|-----------|---------|-------|
| Redis Cache | 2-4GB | Low | 500MB | Hot path, must be in-memory |
| ChromaDB | 4-8GB | Medium | 2-5GB | Vector search requires RAM |
| File Storage | Minimal | Minimal | 100-500MB | Long-term archive |
| Embedding Service | 2-4GB | High (GPU optional) | 1-2GB | Local sentence-transformers |

**Optimization Strategies:**

1. **Redis Configuration:**
   ```python
   # Max memory policy for Redis
   maxmemory: 4gb
   maxmemory-policy: allkeys-lru  # Evict least recently used
   ```

2. **ChromaDB Optimization:**
   ```python
   # Use HNSW index for fast approximate search
   chroma_client.update_collection(
       collection_name="context_store",
       metadata={"hnsw:space": "cosine", "hnsw:M": 16}
   )
   ```

3. **Lazy Loading:**
   - Load only recent session data on startup
   - Load historical context on-demand via semantic search
   - Implement LRU cache for frequently accessed context

4. **Compression Triggers:**
   - Compress when uncompressed context >50,000 tokens
   - Compress after phase transitions
   - Compress daily at end of workday

### Latency Targets

| Operation | Target Latency | 95th Percentile | Strategy |
|-----------|----------------|-----------------|----------|
| Hot path retrieval (Redis) | <50ms | <100ms | In-memory cache |
| Semantic search (ChromaDB) | <200ms | <500ms | HNSW index |
| File storage read/write | <100ms | <200ms | NVMe SSD |
| Session resume | <2s | <5s | Parallel loading |
| Context compression | <30s | <60s | Async LLM call |

---

## Security & Privacy

### Data Protection

1. **Sensitive Data Handling:**
   - Never store credentials, API keys, or secrets
   - Sanitize PII before storage (emails, names, IPs)
   - Encrypt file storage at rest (AES-256)

2. **Access Control:**
   - File permissions: `.claude/` directory owner-only (0700)
   - Redis: AUTH enabled, local-only binding (127.0.0.1)
   - ChromaDB: Local-only, no network exposure

3. **Data Retention:**
   - Automatic cleanup of context older than 90 days
   - Manual archive flag for important decisions
   - GDPR-style right to be forgotten (clear_all_context)

### Audit Trail

```json
{
  "audit_log": {
    "timestamp": "ISO8601",
    "action": "store_context|retrieve_context|compress",
    "agent": "alfred|manager-spec|expert-backend",
    "keys_accessed": ["context_SPEC-001_requirements"],
    "token_count": 2500,
    "success": true
  }
}
```

---

## Monitoring & Observability

### Metrics to Track

1. **Storage Metrics:**
   - Total context size (tokens, bytes)
   - Growth rate (contexts per day, tokens per day)
   - Compression ratio (original / compressed)

2. **Retrieval Metrics:**
   - Query latency (p50, p95, p99)
   - Cache hit rate (Redis hits / total queries)
   - Semantic search precision (relevant results / total results)

3. **Resume Metrics:**
   - Session restore success rate
   - Context completeness (% of critical context restored)
   - User validation time

4. **Resource Metrics:**
   - RAM usage by component
   - CPU usage during embedding/compression
   - Storage usage (Redis, ChromaDB, files)

### Health Checks

```python
async def health_check():
    return {
        "redis": await redis.ping(),
        "chromadb": await chromadb.heartbeat(),
        "file_storage": os.access(".claude/context", os.W_OK),
        "embedding_service": await embedding_service.available()
    }
```

---

## Migration Strategy

### From Current Memory MCP

**Phase 1 (Week 1):**
- Deploy Enhanced Memory MCP alongside existing Memory MCP
- Implement compatibility layer for existing keys
- Begin dual-write (old + new format)

**Phase 2 (Week 2):**
- Migrate existing Memory MCP data to new schemas
- Validate data integrity
- Switch read operations to Enhanced Memory MCP

**Phase 3 (Week 3):**
- Deprecate old Memory MCP
- Remove dual-write overhead
- Clean up legacy keys

### Rollback Plan

If issues occur:
1. Disable Enhanced Memory MCP via feature flag
2. Restore from backup (Redis RDB, file snapshots)
3. Revert to basic Memory MCP
4. Investigate and fix issues

---

## Success Metrics

### Technical Metrics

- **Session Resume Success**: >95% of sessions restored without manual intervention
- **Context Retrieval Latency**: p95 <500ms for hot and warm path queries
- **Token Savings**: >60% reduction in re-explanation overhead
- **Semantic Search Precision**: >80% relevant results for architecture queries

### User Experience Metrics

- **Time to Productivity**: <2 minutes from session resume to active development
- **Context Completeness**: >90% of critical context available after resume
- **User Satisfaction**: Subjective rating >4/5 for context continuity

### Development Workflow Metrics

- **Reduced Repetition**: >70% reduction in repeated explanations across sessions
- **Decision Traceability**: 100% of architectural decisions documented and retrievable
- **SPEC Continuity**: Seamless handoff between Plan → Run → Sync phases

---

## Future Enhancements

### Short-term (3-6 months)

1. **Graph Database Integration:**
   - Add relationship tracking between decisions
   - Visualize decision dependency graphs
   - Enable impact analysis for changes

2. **Multi-Modal Context:**
   - Store and retrieve code snippets
   - Preserve diagram references (architecture diagrams)
   - Link to external artifacts (GitHub repos, docs)

3. **Collaborative Context:**
   - Shared context across team members
   - Conflict resolution for concurrent updates
   - Team decision knowledge base

### Long-term (6-12 months)

1. **AI-Powered Insights:**
   - Pattern recognition across projects
   - Recommended approaches based on historical decisions
   - Automatic conflict detection (inconsistent decisions)

2. **Advanced Compression:**
   - Hierarchical summarization (project → spec → phase)
   - Selective preservation based on decision impact
   - User-guided compression priorities

3. **Integration with External Tools:**
   - GitHub integration (link commits to decisions)
   - Jira/Linear integration (track decisions in issue trackers)
   - Documentation sync (auto-update docs from context)

---

## Conclusion

The proposed Hybrid Context Persistence Architecture (HCPA) provides a robust, scalable solution for long-running LLM development sessions on ASUS GX10 workstations. By combining the speed of enhanced Memory MCP, the intelligence of RAG-based semantic search, and the reliability of file-based persistence, the system delivers:

1. **Immediate Value** (Phase 1): Basic persistence and resume capability
2. **Intelligent Retrieval** (Phase 2): Semantic search for relevant historical context
3. **Token Optimization** (Phase 3): Automatic compression and progressive summarization

The phased implementation approach ensures incremental value delivery while managing technical complexity. The hybrid architecture gracefully degrades if any component fails, ensuring system reliability.

**Recommended Next Steps:**

1. Review and approve this design document
2. Set up development environment (Redis, ChromaDB, local embeddings)
3. Begin Phase 1 implementation (Enhanced Memory MCP)
4. Establish success metrics and monitoring dashboard
5. Iterate based on user feedback after Phase 1 deployment

---

## Appendix

### A. Configuration Examples

**Redis Configuration (`redis.conf`):**
```conf
# Memory limits
maxmemory 4gb
maxmemory-policy allkeys-lru

# Persistence
save 900 1
save 300 10
save 60 10000

# Security
bind 127.0.0.1
requirepass your_redis_password

# Logging
loglevel notice
logfile .claude/logs/redis.log
```

**ChromaDB Configuration:**
```python
import chromadb

client = chromadb.PersistentClient(path=".claude/chromadb")

collection = client.create_collection(
    name="context_store",
    metadata={
        "hnsw:space": "cosine",
        "hnsw:M": 16,
        "hnsw:ef_construction": 200
    }
)
```

### B. API References

**Enhanced Memory MCP API:**
```python
# Store context
mcp__memory__store(
    key="context_SPEC-001_requirements",
    value={...},
    metadata={"spec_id": "SPEC-001", "category": "requirements"}
)

# Semantic search
mcp__memory__semantic_search(
    query="JWT authentication decision",
    spec_id="SPEC-001",
    top_k=5
)

# Resume session
mcp__memory__resume_session(
    session_id="uuid-v4",
    restore_level="full"  # "critical", "standard", "full"
)
```

### C. Troubleshooting Guide

**Issue: High Redis memory usage**
- Solution: Adjust `maxmemory` setting, enable aggressive eviction policy

**Issue: Slow semantic search**
- Solution: Reduce embedding dimensionality, optimize HNSW parameters, use GPU

**Issue: Context not persisting**
- Solution: Check file permissions, verify Redis AUTH, examine error logs

**Issue: Resume fails**
- Solution: Validate session state file, check for corrupted data, restore from backup

---

**Document Status:** Ready for Review
**Next Review Date:** 2026-02-07
**Owner:** Alfred Orchestrator Team
