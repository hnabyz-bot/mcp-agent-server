# Worktree Management Guide

This guide documents the **Balanced Hierarchical Worktree Structure** strategy used in the mcp-agent-server project for managing parallel development streams with MoAI-ADK workflows.

---

## Overview

Git worktrees enable multiple working directories to be linked to a single repository, allowing developers to work on multiple branches simultaneously without context switching. This project uses worktrees to support MoAI's three-phase SPEC-First DDD workflow:

- **Phase 1 (Plan)**: `/moai:1-plan` - Create SPEC documents
- **Phase 2 (Run)**: `/moai:2-run` - Implement with DDD
- **Phase 3 (Sync)**: `/moai:3-sync` - Generate documentation

### Key Benefits

- **Parallel Development**: Work on multiple phases simultaneously
- **Context Isolation**: Each phase has its own working directory
- **Token Optimization**: Separate contexts prevent token bloat
- **Smooth Transitions**: Move between phases without stashing changes

---

## Worktree Structure

### Directory Layout

```
d:/git_workspace/
├── mcp-agent-server/                    # Main repository (main branch)
│   ├── .git/                            # Shared Git objects
│   ├── .moai/                           # MoAI configuration
│   ├── WORKTREE.md                      # This file
│   └── README.md                        # Project documentation
│
├── mcp-agent-server-SPEC-GX10-001/      # Main worktree for SPEC-GX10-001
│   ├── src/                             # Implementation source
│   ├── tests/                           # Test files
│   └── .moai/specs/SPEC-GX10-001/       # SPEC documents
│
├── mcp-agent-server-SPEC-GX10-001-phase0/  # Phase 0: Infrastructure setup
│   ├── docker/                          # Docker configurations
│   ├── scripts/                         # Setup scripts
│   └── infrastructure/                  # Infrastructure as code
│
└── mcp-agent-server-SPEC-GX10-001-phase1/  # Phase 1: Initial implementation
    ├── src/core/                        # Core functionality
    ├── src/api/                         # API endpoints
    └── tests/                           # Test files
```

### Worktree Naming Convention

Format: `{repo-name}-{spec-id}{-phase}`

**Components:**
- `repo-name`: Base repository name (e.g., `mcp-agent-server`)
- `spec-id`: SPEC identifier (e.g., `SPEC-GX10-001`)
- `phase` (optional): Phase suffix (e.g., `phase0`, `phase1`)

**Examples:**
- `mcp-agent-server-SPEC-GX10-001` - Main SPEC worktree
- `mcp-agent-server-SPEC-GX10-001-phase0` - Phase 0 worktree
- `mcp-agent-server-SPEC-GX10-001-phase1` - Phase 1 worktree

---

## Current Worktrees

| Worktree | Branch | Path | Purpose | Status |
|:---------|:-------|:-----|:--------|:-------|
| **Main** | `main` | `d:/git_workspace/mcp-agent-server` | Primary repository, production code | Active |
| **SPEC-GX10-001** | `feature/SPEC-GX10-001` | `d:/git_workspace/mcp-agent-server-SPEC-GX10-001` | Main development for SPEC-GX10-001 | Active |
| **Phase 0** | `feature/SPEC-GX10-001-phase0` | `d:/git_workspace/mcp-agent-server-SPEC-GX10-001-phase0` | Infrastructure setup for GX10 hardware | Active |
| **Phase 1** | `feature/SPEC-GX10-001-phase1` | `d:/git_workspace/mcp-agent-server-SPEC-GX10-001-phase1` | Initial implementation and testing | Active |

---

## Usage Examples

### Creating a New Worktree

```bash
# Navigate to main repository
cd d:/git_workspace/mcp-agent-server

# Create worktree for new SPEC
git worktree add ../mcp-agent-server-SPEC-XXX -b feature/SPEC-XXX

# Create worktree with specific starting point
git worktree add ../mcp-agent-server-SPEC-XXX-phase0 -b feature/SPEC-XXX-phase0 main
```

### Listing All Worktrees

```bash
# From main repository
cd d:/git_workspace/mcp-agent-server
git worktree list

# Output:
# d:/git_workspace/mcp-agent-server              1a2b3c4 [main]
# d:/git_workspace/mcp-agent-server-SPEC-GX10-001 5e6f7g8 [feature/SPEC-GX10-001]
# d:/git_workspace/mcp-agent-server-SPEC-GX10-001-phase0 9h0i1j2 [feature/SPEC-GX10-001-phase0]
# d:/git_workspace/mcp-agent-server-SPEC-GX10-001-phase1 3k4l5m6 [feature/SPEC-GX10-001-phase1]
```

### Removing a Worktree

```bash
# Remove worktree after completing phase
git worktree remove ../mcp-agent-server-SPEC-XXX-phase0

# Or remove manually then prune
cd ../mcp-agent-server-SPEC-XXX-phase0
# ... do work ...
git checkout main
cd ../mcp-agent-server
git worktree remove ../mcp-agent-server-SPEC-XXX-phase0
```

### Pruning Worktrees

```bash
# Remove stale worktree references
git worktree prune
```

---

## Integration with MoAI Workflow

### Phase 1: Plan (`/moai:1-plan`)

```bash
# 1. Create worktree for SPEC planning
cd d:/git_workspace/mcp-agent-server
git worktree add ../mcp-agent-server-SPEC-XXX -b feature/SPEC-XXX

# 2. Navigate to worktree
cd ../mcp-agent-server-SPEC-XXX

# 3. Run MoAI plan phase
/moai:1-plan "Implement feature X"

# 4. SPEC document created at .moai/specs/SPEC-XXX/spec.md

# 5. After approval, clear context to save tokens
/clear
```

### Phase 2: Run (`/moai:2-run`)

```bash
# 1. Navigate to SPEC worktree
cd d:/git_workspace/mcp-agent-server-SPEC-XXX

# 2. Run MoAI implementation phase
/moai:2-run SPEC-XXX

# 3. DDD cycle executes: ANALYZE -> PRESERVE -> IMPROVE
#    - Characterization tests created
#    - Implementation with behavior preservation
#    - 85%+ code coverage achieved
```

### Phase 3: Sync (`/moai:3-sync`)

```bash
# 1. Generate documentation from completed work
/moai:3-sync SPEC-XXX

# 2. Documentation generated:
#    - API documentation
#    - Updated README
#    - CHANGELOG entry
#    - Pull request prepared

# 3. Merge to main
git checkout main
git merge feature/SPEC-XXX
git push origin main

# 4. Clean up worktree
git worktree remove ../mcp-agent-server-SPEC-XXX
```

---

## Parallel Phase Development

### Strategy: Balanced Hierarchical Worktree Structure

This approach allows working on multiple phases simultaneously while maintaining clean separation.

**Workflow Example:**

```mermaid
graph LR
    A[Main: main] --> B[Phase 0: Infrastructure]
    A --> C[Phase 1: Implementation]
    A --> D[Phase 2: Testing]

    B --> E[Phase 3: Documentation]
    C --> E
    D --> E

    E --> F[Merge to Main]

    style A fill:#e1f5ff
    style E fill:#c8e6c9
    style F fill:#fff9c4
```

### Use Cases

**1. Infrastructure and Feature Development**

```bash
# Phase 0: Setup infrastructure (in worktree-phase0)
cd d:/git_workspace/mcp-agent-server-SPEC-GX10-001-phase0
# ... Docker, deployment, networking ...

# Phase 1: Develop features (in worktree)
cd d:/git_workspace/mcp-agent-server-SPEC-GX10-001
# ... Feature implementation ...
```

**2. Feature and Documentation Development**

```bash
# Phase 2: Implement feature (in worktree)
cd d:/git_workspace/mcp-agent-server-SPEC-GX10-001
/moai:2-run SPEC-GX10-001

# Phase 3: Write documentation (parallel worktree)
cd d:/git_workspace/mcp-agent-server-SPEC-GX10-001-docs
# ... Documentation writing ...
```

---

## Best Practices

### 1. Worktree Lifecycle Management

- **Create** worktree when starting new phase or feature
- **Develop** in isolation within worktree
- **Test** thoroughly before merging
- **Merge** to main branch after validation
- **Remove** worktree after successful merge

### 2. Context Management

- **Clear context** between MoAI phases using `/clear`
- **Use worktrees** to maintain separate working contexts
- **Avoid stashing** by using dedicated worktrees instead
- **Sync changes** between worktrees when needed via git merge

### 3. Branch Naming

- Use `feature/SPEC-XXX` for main SPEC development
- Use `feature/SPEC-XXX-phase{N}` for phase-specific work
- Use `bugfix/SPEC-XXX` for bug fixes related to SPEC
- Use `hotfix/XXX` for production hotfixes

### 4. Commit Standards

- Follow TRUST 5 Trackable pillar: clear commit messages
- Reference SPEC IDs in commit messages: `SPEC-GX10-001: Implement core API`
- Use conventional commit format: `feat:`, `fix:`, `docs:`, `refactor:`

### 5. Token Optimization

- **Phase 1**: Plan with ~30K tokens, then `/clear`
- **Phase 2**: Implement with ~180K tokens
- **Phase 3**: Document with ~40K tokens
- **Total**: ~250K tokens across all phases

---

## Troubleshooting

### Worktree Commands Not Working

```bash
# Check if git worktree is supported
git worktree --version

# List all worktrees to find issues
git worktree list --verbose

# Prune stale references
git worktree prune
```

### Switching Between Worktrees

```bash
# Use absolute paths to avoid confusion
cd d:/git_workspace/mcp-agent-server-SPEC-GX10-001

# Or use relative path from main repository
cd ../mcp-agent-server-SPEC-GX10-001
```

### Merging Changes Between Worktrees

```bash
# In worktree A, commit changes
cd d:/git_workspace/mcp-agent-server-SPEC-GX10-001-phase0
git add .
git commit -m "feat: setup Docker infrastructure"

# In worktree B, merge worktree A's branch
cd d:/git_workspace/mcp-agent-server-SPEC-GX10-001
git merge feature/SPEC-GX10-001-phase0
```

### Cleaning Up After Merge

```bash
# After successful merge to main
cd d:/git_workspace/mcp-agent-server
git checkout main
git merge feature/SPEC-GX10-001
git branch -d feature/SPEC-GX10-001

# Remove worktree directory
git worktree remove ../mcp-agent-server-SPEC-GX10-001
```

---

## Quick Reference

### Essential Commands

```bash
# Create worktree
git worktree add <path> -b <branch-name>

# List worktrees
git worktree list

# Remove worktree
git worktree remove <path>

# Prune stale references
git worktree prune

# Move worktree
git worktree move <old-path> <new-path>
```

### MoAI Workflow Integration

```bash
# Phase 1: Plan (30K tokens)
/moai:1-plan "Feature description"
/clear  # Save 45-50K tokens

# Phase 2: Run (180K tokens)
/moai:2-run SPEC-XXX

# Phase 3: Sync (40K tokens)
/moai:3-sync SPEC-XXX
```

---

## Additional Resources

- **MoAI-ADK Documentation**: See `.claude/rules/moai/` for detailed workflow guides
- **SPEC Workflow Reference**: `.claude/rules/moai/workflow/spec-workflow.md`
- **Git Worktree Documentation**: https://git-scm.com/docs/git-worktree
- **Quick Reference**: `.moai/docs/worktree-quick-reference.md`

---

## Version History

- **v1.0.0** (2026-01-31): Initial documentation for Balanced Hierarchical Worktree Structure
  - Worktree strategy overview
  - Integration with MoAI workflow
  - Best practices and troubleshooting

---

**Maintained by**: MoAI-ADK Project Team
**Last Updated**: 2026-01-31
**Status**: Active
