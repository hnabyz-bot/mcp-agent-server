#!/bin/bash
# Worktree Switch Helper for MoAI-ADK
# Usage: source .moai/bin/worktree-go.sh && worktree-go SPEC-GX10-001

WORKTREE_BASE_PATH="${WORKTREE_BASE_PATH:-d:/git_workspace}"
PROJECT_NAME="${PROJECT_NAME:-mcp-agent-server}"

worktree-go() {
    local spec_id="$1"

    if [[ -z "$spec_id" ]]; then
        echo "Usage: worktree-go SPEC-ID"
        echo "Example: worktree-go SPEC-GX10-001"
        echo ""
        echo "Available worktrees:"
        git worktree list
        return 1
    fi

    # Try to find the worktree by spec_id
    local worktree_path=""
    local worktree_list=$(git worktree list)

    while IFS= read -r line; do
        local path=$(echo "$line" | awk '{print $1}')
        local branch=$(echo "$line" | awk '{print $2}' | sed 's/[\[\]]//g')

        if [[ "$path" == *"$spec_id"* ]]; then
            worktree_path="$path"
            break
        fi
    done <<< "$worktree_list"

    if [[ -z "$worktree_path" ]]; then
        echo "Error: Worktree for '$spec_id' not found"
        echo ""
        echo "Available worktrees:"
        git worktree list
        return 1
    fi

    if [[ ! -d "$worktree_path" ]]; then
        echo "Error: Worktree path '$worktree_path' does not exist"
        return 1
    fi

    echo "Switching to worktree: $spec_id"
    echo "Path: $worktree_path"
    cd "$worktree_path" || {
        echo "Error: Failed to cd to $worktree_path"
        return 1
    }

    # Show current worktree info
    echo ""
    echo "Current worktree:"
    echo "  Branch: $(git branch --show-current)"
    echo "  Path: $(pwd)"
}

# List all worktrees
worktree-list() {
    echo "MoAI-ADK Worktrees for $PROJECT_NAME"
    echo "===================================="
    echo ""
    git worktree list
    echo ""
    echo "Use 'worktree-go SPEC-ID' to switch to a worktree"
}

# Show current worktree info
worktree-info() {
    local current_path=$(pwd)
    local current_branch=$(git branch --show-current 2>/dev/null || echo "detached")

    echo "Current Worktree Info"
    echo "===================="
    echo "  Path: $current_path"
    echo "  Branch: $current_branch"
    echo "  Project: $PROJECT_NAME"

    # Check if this is a worktree
    local git_dir=$(git rev-parse --git-dir 2>/dev/null)
    if [[ -n "$git_dir" ]]; then
        if [[ "$git_dir" == *.worktrees* ]]; then
            echo "  Type: Worktree"
        else
            echo "  Type: Main repository"
        fi
    fi
}

# Create alias for quick access
alias wgo=worktree-go
alias wlist=worktree-list
alias winfo=worktree-info

echo "MoAI-ADK Worktree Helper loaded"
echo "Commands: worktree-go, worktree-list, worktree-info (wgo, wlist, winfo)"
