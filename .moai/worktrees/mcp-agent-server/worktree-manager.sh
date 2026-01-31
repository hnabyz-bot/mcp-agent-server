#!/bin/bash

# MoAI Worktree Manager for SPEC Parallel Development
# Usage: ./worktree-manager.sh <command> [args...]

set -e

# Configuration
REGISTRY_FILE="../../worktree-registry.json"
WORKTREE_ROOT="../../.moai/worktrees/mcp-agent-server"
BASE_BRANCH="main"
PROJECT_NAME="mcp-agent-server"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Helper functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if registry exists
ensure_registry() {
    if [[ ! -f "$REGISTRY_FILE" ]]; then
        log_error "Worktree registry not found at $REGISTRY_FILE"
        exit 1
    fi
}

# Get worktree path
get_worktree_path() {
    local spec_id=$1
    echo "$WORKTREE_ROOT/$spec_id"
}

# Check if worktree exists
worktree_exists() {
    local spec_id=$1
    local path=$(get_worktree_path "$spec_id")
    [[ -d "$path" ]]
}

# Create worktree
create_worktree() {
    local spec_id=$1
    local description=$2
    local path=$(get_worktree_path "$spec_id")

    log_info "Creating worktree for SPEC-$spec_id"

    # Check if worktree already exists
    if worktree_exists "$spec_id"; then
        log_warning "Worktree for SPEC-$spec_id already exists"
        return 1
    fi

    # Create worktree directory
    mkdir -p "$path"

    # Create worktree from base branch
    git worktree add "$path" "$BASE_BRANCH"

    # Create .git file for worktree reference
    (
        cd "$path"
        echo "gitdir: $(git rev-parse --git-dir)" > .git
    )

    # Update registry
    local timestamp=$(date -Iseconds)
    jq --arg spec_id "$spec_id" \
       --arg path "$path" \
       --arg branch "SPEC-$spec_id" \
       --arg timestamp "$timestamp" \
       --arg description "$description" \
       '.worktrees[$spec_id] = {
           "id": $spec_id,
           "path": $path,
           "branch": "SPEC-$spec_id",
           "description": $description,
           "created_at": $timestamp,
           "last_sync": null,
           "status": "active"
       }' "$REGISTRY_FILE" > tmp.json && mv tmp.json "$REGISTRY_FILE"

    log_success "Worktree created for SPEC-$spec_id at $path"
    echo ""
    echo "Switch to worktree:"
    echo "  cd $path"
    echo ""
    echo "Start development:"
    echo "  /moai:2-run SPEC-$spec_id"
}

# List worktrees
list_worktrees() {
    ensure_registry

    log_info "Active Worktrees:"
    echo ""

    local count=0
    while IFS= read -r spec_id; do
        if [[ -n "$spec_id" && "$spec_id" != "null" ]]; then
            local data=$(jq -r ".worktrees[\"$spec_id\"]" "$REGISTRY_FILE")
            local path=$(echo "$data" | jq -r '.path')
            local desc=$(echo "$data" | jq -r '.description')
            local created=$(echo "$data" | jq -r '.created_at')
            local status=$(echo "$data" | jq -r '.status')

            if [[ "$status" == "active" && -d "$path" ]]; then
                echo "  SPEC-$spec_id: $desc"
                echo "    Path: $path"
                echo "    Created: $created"
                echo ""
                count=$((count + 1))
            fi
        fi
    done < <(jq -r '.worktrees | keys[]' "$REGISTRY_FILE")

    if [[ $count -eq 0 ]]; then
        echo "  No active worktrees found"
    fi
}

# Switch to worktree
switch_worktree() {
    local spec_id=$1
    local path=$(get_worktree_path "$spec_id")

    if ! worktree_exists "$spec_id"; then
        log_error "Worktree for SPEC-$spec_id not found"
        exit 1
    fi

    log_info "Switching to worktree: $path"
    cd "$path"
    pwd
}

# Get worktree path for shell integration
go_worktree() {
    local spec_id=$1
    local path=$(get_worktree_path "$spec_id")

    if ! worktree_exists "$spec_id"; then
        log_error "Worktree for SPEC-$spec_id not found"
        exit 1
    fi

    echo "cd \"$path\""
}

# Sync worktree
sync_worktree() {
    local spec_id=$1
    local path=$(get_worktree_path "$spec_id")

    if ! worktree_exists "$spec_id"; then
        log_error "Worktree for SPEC-$spec_id not found"
        exit 1
    fi

    log_info "Syncing worktree for SPEC-$spec_id"

    (
        cd "$path"

        # Fetch latest changes
        git fetch origin

        # Merge changes from base branch
        if git merge origin/"$BASE_BRANCH" --no-edit; then
            log_success "Sync completed for SPEC-$spec_id"

            # Update registry
            local timestamp=$(date -Iseconds)
            jq --arg timestamp "$timestamp" \
               '.worktrees["'"$spec_id"'"].last_sync = $timestamp' \
               "$REGISTRY_FILE" > tmp.json && mv tmp.json "$REGISTRY_FILE"
        else
            log_error "Sync failed for SPEC-$spec_id - merge conflicts detected"
            exit 1
        fi
    )
}

# Remove worktree
remove_worktree() {
    local spec_id=$1
    local path=$(get_worktree_path "$spec_id")

    if ! worktree_exists "$spec_id"; then
        log_error "Worktree for SPEC-$spec_id not found"
        exit 1
    fi

    log_info "Removing worktree for SPEC-$spec_id"

    # Remove worktree from git
    git worktree remove "$path"

    # Remove directory
    rm -rf "$path"

    # Update registry
    jq --arg spec_id "$spec_id" \
       'del(.worktrees[$spec_id])' \
       "$REGISTRY_FILE" > tmp.json && mv tmp.json "$REGISTRY_FILE"

    log_success "Worktree removed for SPEC-$spec_id"
}

# Clean merged worktrees
clean_worktrees() {
    log_info "Cleaning merged worktrees"

    local count=0
    while IFS= read -r spec_id; do
        if [[ -n "$spec_id" && "$spec_id" != "null" ]]; then
            local data=$(jq -r ".worktrees[\"$spec_id\"]" "$REGISTRY_FILE")
            local path=$(echo "$data" | jq -r '.path')
            local status=$(echo "$data" | jq -r '.status')

            if [[ "$status" == "merged" || ! -d "$path" ]]; then
                # Remove from registry
                jq --arg spec_id "$spec_id" \
                   'del(.worktrees[$spec_id])' \
                   "$REGISTRY_FILE" > tmp.json && mv tmp.json "$REGISTRY_FILE"

                log_info "Cleaned up SPEC-$spec_id from registry"
                count=$((count + 1))
            fi
        fi
    done < <(jq -r '.worktrees | keys[]' "$REGISTRY_FILE")

    if [[ $count -gt 0 ]]; then
        log_success "Cleaned up $count worktree(s)"
    else
        log_info "No worktrees to clean"
    fi
}

# Show worktree status
show_status() {
    ensure_registry

    log_info "Worktree Status:"
    echo ""

    local total=0
    local active=0
    local merged=0

    while IFS= read -r spec_id; do
        if [[ -n "$spec_id" && "$spec_id" != "null" ]]; then
            local data=$(jq -r ".worktrees[\"$spec_id\"]" "$REGISTRY_FILE")
            local path=$(echo "$data" | jq -r '.path')
            local status=$(echo "$data" | jq -r '.status')

            total=$((total + 1))

            if [[ -d "$path" ]]; then
                if [[ "$status" == "active" ]]; then
                    active=$((active + 1))
                    echo "  SPEC-$spec_id: ${GREEN}active${NC}"
                else
                    merged=$((merged + 1))
                    echo "  SPEC-$spec_id: ${YELLOW}merged${NC}"
                fi
            else
                echo "  SPEC-$spec_id: ${RED}missing${NC}"
            fi
        fi
    done < <(jq -r '.worktrees | keys[]' "$REGISTRY_FILE")

    echo ""
    echo "Summary: $total total, $active active, $merged merged"
}

# Main command handler
case "${1:-help}" in
    "new")
        if [[ -z "$2" ]]; then
            log_error "SPEC ID required"
            echo "Usage: $0 new <SPEC_ID> [description]"
            exit 1
        fi
        create_worktree "$2" "$3"
        ;;
    "list")
        list_worktrees
        ;;
    "switch")
        if [[ -z "$2" ]]; then
            log_error "SPEC ID required"
            echo "Usage: $0 switch <SPEC_ID>"
            exit 1
        fi
        switch_worktree "$2"
        ;;
    "go")
        if [[ -z "$2" ]]; then
            log_error "SPEC ID required"
            echo "Usage: $0 go <SPEC_ID>"
            exit 1
        fi
        go_worktree "$2"
        ;;
    "sync")
        if [[ -z "$2" ]]; then
            log_error "SPEC ID required"
            echo "Usage: $0 sync <SPEC_ID>"
            exit 1
        fi
        sync_worktree "$2"
        ;;
    "remove")
        if [[ -z "$2" ]]; then
            log_error "SPEC ID required"
            echo "Usage: $0 remove <SPEC_ID>"
            exit 1
        fi
        remove_worktree "$2"
        ;;
    "clean")
        clean_worktrees
        ;;
    "status")
        show_status
        ;;
    "help"|*)
        echo "MoAI Worktree Manager"
        echo ""
        echo "Commands:"
        echo "  new <SPEC_ID> [description]  Create new worktree for SPEC"
        echo "  list                          List all worktrees"
        echo "  switch <SPEC_ID>             Switch to worktree directory"
        echo "  go <SPEC_ID>                 Get worktree path for shell integration"
        echo "  sync <SPEC_ID>               Sync worktree with base branch"
        echo "  remove <SPEC_ID>             Remove worktree"
        echo "  clean                        Clean up merged worktrees"
        echo "  status                       Show worktree status"
        echo "  help                         Show this help"
        echo ""
        echo "Examples:"
        echo "  $0 new 001 'User Authentication'"
        echo "  $0 switch 001"
        echo "  $0 sync 001"
        echo ""
        echo "MoAI Integration:"
        echo "  After creating worktree, run '/moai:2-run SPEC-ID'"
        ;;
esac