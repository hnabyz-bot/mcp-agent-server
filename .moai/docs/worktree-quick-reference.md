# Worktree Quick Reference

Quick reference guide for Git worktree management in the mcp-agent-server project with MoAI-ADK workflow integration.

---

## Essential Commands

### Create Worktree

```bash
# Create new worktree with new branch
git worktree add <path> -b <branch-name>

# Create worktree from existing branch
git worktree add <path> <existing-branch>

# Examples
git worktree add ../mcp-agent-server-SPEC-XXX -b feature/SPEC-XXX
git worktree add ../mcp-agent-server-SPEC-XXX-phase0 -b feature/SPEC-XXX-phase0 main
```

### List Worktrees

```bash
# List all worktrees
git worktree list

# List with detailed information
git worktree list --verbose

# List porceline format (for scripting)
git worktree list --porcelain
```

### Remove Worktree

```bash
# Remove worktree after clean working directory
git worktree remove <path>

# Force remove worktree
git worktree remove --force <path>

# Examples
git worktree remove ../mcp-agent-server-SPEC-XXX
git worktree remove ../mcp-agent-server-SPEC-XXX-phase0
```

### Other Commands

```bash
# Prune stale worktree references
git worktree prune

# Move worktree to new location
git worktree move <old-path> <new-path>

# Lock worktree to prevent cleanup
git worktree lock <path>

# Unlock worktree
git worktree unlock <path>
```

---

## Worktree Naming Convention

Format: `{repo-name}-{spec-id}{-phase}`

**Examples:**
- `mcp-agent-server-SPEC-GX10-001` - Main SPEC worktree
- `mcp-agent-server-SPEC-GX10-001-phase0` - Phase 0 worktree
- `mcp-agent-server-SPEC-GX10-001-phase1` - Phase 1 worktree

**Branch Naming:**
- `feature/SPEC-XXX` - Main feature branch
- `feature/SPEC-XXX-phase{N}` - Phase-specific branch
- `bugfix/SPEC-XXX` - Bug fix branch
- `hotfix/XXX` - Production hotfix

---

## MoAI Workflow Integration

### Phase 1: Plan

```bash
# Create worktree for SPEC
cd d:/git_workspace/mcp-agent-server
git worktree add ../mcp-agent-server-SPEC-XXX -b feature/SPEC-XXX

# Navigate to worktree
cd ../mcp-agent-server-SPEC-XXX

# Run MoAI plan phase (30K tokens)
/moai:1-plan "Feature description"

# Clear context to save 45-50K tokens
/clear
```

### Phase 2: Run

```bash
# Navigate to SPEC worktree
cd d:/git_workspace/mcp-agent-server-SPEC-XXX

# Run MoAI implementation (180K tokens)
/moai:2-run SPEC-XXX

# DDD cycle: ANALYZE -> PRESERVE -> IMPROVE
# Target: 85%+ code coverage
```

### Phase 3: Sync

```bash
# Generate documentation (40K tokens)
/moai:3-sync SPEC-XXX

# Merge to main
git checkout main
git merge feature/SPEC-XXX
git push origin main

# Clean up
git worktree remove ../mcp-agent-server-SPEC-XXX
```

---

## Current Worktrees

| Worktree | Branch | Path | Purpose |
|:---------|:-------|:-----|:--------|
| Main | `main` | `d:/git_workspace/mcp-agent-server` | Production code |
| SPEC-GX10-001 | `feature/SPEC-GX10-001` | `d:/git_workspace/mcp-agent-server-SPEC-GX10-001` | Main development |
| Phase 0 | `feature/SPEC-GX10-001-phase0` | `d:/git_workspace/mcp-agent-server-SPEC-GX10-001-phase0` | Infrastructure |
| Phase 1 | `feature/SPEC-GX10-001-phase1` | `d:/git_workspace/mcp-agent-server-SPEC-GX10-001-phase1` | Implementation |

---

## Token Budget Strategy

| Phase | Command | Budget | Strategy |
|:------|:--------|:-------|:--------|
| Plan | `/moai:1-plan` | 30K | Load requirements only, `/clear` after |
| Run | `/moai:2-run` | 180K | Selective file loading |
| Sync | `/moai:3-sync` | 40K | Result caching |
| **Total** | | **250K** | Phase separation prevents bloat |

---

## Common Workflows

### Creating New Feature

```bash
# 1. Create worktree
git worktree add ../mcp-agent-server-SPEC-XXX -b feature/SPEC-XXX

# 2. Navigate and plan
cd ../mcp-agent-server-SPEC-XXX
/moai:1-plan "Feature description"
/clear

# 3. Implement
/moai:2-run SPEC-XXX

# 4. Document and merge
/moai:3-sync SPEC-XXX
git checkout main
git merge feature/SPEC-XXX
git push origin main

# 5. Cleanup
git worktree remove ../mcp-agent-server-SPEC-XXX
```

### Parallel Phase Development

```bash
# Phase 0: Infrastructure
cd d:/git_workspace/mcp-agent-server-SPEC-GX10-001-phase0
# ... infrastructure work ...

# Phase 1: Implementation (separate worktree)
cd d:/git_workspace/mcp-agent-server-SPEC-GX10-001
/moai:2-run SPEC-GX10-001
```

### Merging Between Worktrees

```bash
# Commit in worktree A
cd d:/git_workspace/mcp-agent-server-SPEC-GX10-001-phase0
git add .
git commit -m "feat: setup Docker infrastructure"

# Merge into worktree B
cd d:/git_workspace/mcp-agent-server-SPEC-GX10-001
git merge feature/SPEC-GX10-001-phase0
```

---

## Troubleshooting

### Worktree Not Listed

```bash
# Check worktree status
git worktree list --verbose

# Prune stale references
git worktree prune
```

### Switching Context

```bash
# Use absolute paths
cd d:/git_workspace/mcp-agent-server-SPEC-GX10-001

# Or relative from main
cd ../mcp-agent-server-SPEC-GX10-001
```

### After Successful Merge

```bash
# Merge to main
git checkout main
git merge feature/SPEC-XXX
git branch -d feature/SPEC-XXX

# Remove worktree
git worktree remove ../mcp-agent-server-SPEC-XXX
```

---

## Best Practices

1. **Worktree Lifecycle**: Create → Develop → Test → Merge → Remove
2. **Context Management**: Use `/clear` between MoAI phases
3. **Branch Naming**: Follow `feature/SPEC-XXX` convention
4. **Commit Messages**: Reference SPEC IDs (TRUST 5 Trackable)
5. **Parallel Development**: Use phase-specific worktrees
6. **Cleanup**: Remove worktrees after successful merge

---

## Additional Resources

- **Full Guide**: See [WORKTREE.md](../../WORKTREE.md) for comprehensive documentation
- **MoAI Workflow**: See [.claude/rules/moai/workflow/spec-workflow.md](../../.claude/rules/moai/workflow/spec-workflow.md)
- **Git Worktree**: https://git-scm.com/docs/git-worktree

---

**Version**: 1.0.0
**Last Updated**: 2026-01-31
**Status**: Active
