#!/usr/bin/env python3
"""
MoAI Worktree CLI

Command-line interface for Git worktree management in SPEC-driven development.

Usage:
    python worktree-cli.py new SPEC-001 "Description"
    python worktree-cli.py list
    python worktree-cli.py status SPEC-001
    python worktree-cli.py sync SPEC-001
    python worktree-cli.py remove SPEC-001
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, Dict, Any, List

# Add parent directory to path for imports
SCRIPT_DIR = Path(__file__).parent.resolve()
# Try both possible locations for the lib directory
LIB_DIR = SCRIPT_DIR.parent.parent / ".claude" / "hooks" / "moai" / "lib"
if not LIB_DIR.exists():
    LIB_DIR = SCRIPT_DIR.parents[2] / ".claude" / "hooks" / "moai" / "lib"

if LIB_DIR.exists():
    sys.path.insert(0, str(LIB_DIR))

try:
    from worktree_manager import (
        WorktreeManager,
        WorktreeEntry,
        WorktreeError,
        WorktreeExistsError,
        WorktreeNotFoundError,
        GitError,
        RegistryError
    )
except ImportError:
    print("Error: Could not import worktree_manager module", file=sys.stderr)
    print(f"LIB_DIR: {LIB_DIR}", file=sys.stderr)
    sys.exit(1)


# ============================================================================
# CLI Output Formatters
# ============================================================================

class OutputFormatter:
    """Format CLI output in various formats."""

    @staticmethod
    def table(data: List[Dict[str, Any]], headers: List[str]) -> str:
        """Format data as table."""
        if not data:
            return "No worktrees found."

        # Calculate column widths
        widths = [len(h) for h in headers]
        for row in data:
            for i, h in enumerate(headers):
                value = str(row.get(h, ""))
                widths[i] = max(widths[i], len(value))

        # Build table
        lines = []

        # Header
        header_row = " | ".join(h.ljust(w) for h, w in zip(headers, widths))
        lines.append(header_row)
        lines.append("-" * len(header_row))

        # Data rows
        for row in data:
            data_row = " | ".join(
                str(row.get(h, "")).ljust(w) for h, w in zip(headers, widths)
            )
            lines.append(data_row)

        return "\n".join(lines)

    @staticmethod
    def json(data: Any) -> str:
        """Format data as JSON."""
        return json.dumps(data, indent=2, ensure_ascii=False, default=str)

    @staticmethod
    def status_badge(status: str) -> str:
        """Add color/status indicator to status."""
        badges = {
            "active": "\u2713 active",  # checkmark
            "merged": "\u2713 merged",  # checkmark
            "stale": "! stale",
            "error": "\u2717 error",    # x mark
        }
        return badges.get(status, status)


# ============================================================================
# Command Handlers
# ============================================================================

class CommandHandler:
    """Handle CLI commands."""

    def __init__(self, repo_path: Optional[Path] = None):
        if repo_path is None:
            repo_path = Path.cwd()

        self.manager = WorktreeManager(repo_path)
        self.formatter = OutputFormatter()

    # ========================================================================
    # Create Command
    # ========================================================================

    def cmd_new(self, args: argparse.Namespace) -> int:
        """Handle 'new' command."""
        try:
            options = {}

            if args.branch:
                options["branch"] = args.branch

            if args.base:
                options["base"] = args.base

            if args.template:
                options["template"] = args.template

            if args.shallow:
                options["shallow"] = True
                if args.depth:
                    options["depth"] = args.depth

            if args.force:
                options["force"] = True

            description = " ".join(args.description) if args.description else None

            entry = self.manager.create_worktree(
                spec_id=args.spec_id,
                description=description,
                options=options
            )

            print(f"\n\u2713 Worktree created successfully!")
            print(f"  ID:          {entry.id}")
            print(f"  Path:        {entry.path}")
            print(f"  Branch:      {entry.branch}")
            print(f"  Base:        {entry.base_branch}")
            print(f"  Status:      {entry.status}")

            if description:
                print(f"  Description: {description}")

            print(f"\nTo switch to this worktree:")
            print(f"  cd {entry.path}")

            return 0

        except WorktreeExistsError as e:
            print(f"Error: {e}", file=sys.stderr)
            print(f"Use --force to overwrite existing worktree.", file=sys.stderr)
            return 1

        except (GitError, WorktreeError) as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1

    # ========================================================================
    # List Command
    # ========================================================================

    def cmd_list(self, args: argparse.Namespace) -> int:
        """Handle 'list' command."""
        try:
            filters = {}

            if args.status:
                filters["status"] = args.status

            worktrees = self.manager.list_worktrees(filters)

            if args.format == "json":
                data = [w.to_dict() for w in worktrees]
                print(self.formatter.json(data))
                return 0

            # Table format
            headers = ["ID", "Branch", "Status", "Created"]
            data = []

            for w in worktrees:
                created = datetime.fromisoformat(w.created_at).strftime("%Y-%m-%d")
                data.append({
                    "ID": w.id,
                    "Branch": w.branch,
                    "Status": self.formatter.status_badge(w.status),
                    "Created": created
                })

            if args.verbose:
                headers.extend(["Description", "Path"])
                for i, w in enumerate(worktrees):
                    data[i]["Description"] = w.description[:40]
                    data[i]["Path"] = w.path

            print(self.formatter.table(data, headers))
            return 0

        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1

    # ========================================================================
    # Status Command
    # ========================================================================

    def cmd_status(self, args: argparse.Namespace) -> int:
        """Handle 'status' command."""
        try:
            if args.all:
                worktrees = self.manager.list_worktrees()
                results = []

                for w in worktrees:
                    results.append(self.manager.get_worktree_status(w.id))

                if args.format == "json":
                    print(self.formatter.json(results))
                    return 0

                # Print table
                headers = ["ID", "Branch", "Ahead", "Behind", "Merged"]
                data = []

                for r in results:
                    entry = r["entry"]
                    bs = r["branch_status"]
                    data.append({
                        "ID": entry["id"],
                        "Branch": entry["branch"],
                        "Ahead": bs["ahead"],
                        "Behind": bs["behind"],
                        "Merged": "Yes" if r["is_merged"] else "No"
                    })

                print(self.formatter.table(data, headers))
                return 0

            # Single worktree status
            spec_id = args.spec_id
            status = self.manager.get_worktree_status(spec_id)

            if args.format == "json":
                print(self.formatter.json(status))
                return 0

            # Human-readable format
            entry = status["entry"]
            bs = status["branch_status"]

            print(f"\nWorktree: {entry['id']}")
            print(f"{'=' * 60}")
            print(f"Description:  {entry['description']}")
            print(f"Path:         {entry['path']}")
            print(f"Branch:       {entry['branch']}")
            print(f"Base:         {entry['base_branch']}")
            print(f"Status:       {self.formatter.status_badge(entry['status'])}")
            print(f"\nSync Status:")
            print(f"  Ahead:      {bs['ahead']} commits")
            print(f"  Behind:     {bs['behind']} commits")
            print(f"  Merged:     {'Yes' if status['is_merged'] else 'No'}")
            print(f"  Last Sync:  {entry.get('last_sync', 'Never')}")
            print(f"\nTimestamps:")
            print(f"  Created:      {entry['created_at']}")
            print(f"  Last Access:  {entry['last_accessed']}")

            return 0

        except WorktreeNotFoundError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1

        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1

    # ========================================================================
    # Sync Command
    # ========================================================================

    def cmd_sync(self, args: argparse.Namespace) -> int:
        """Handle 'sync' command."""
        try:
            options = {
                "strategy": args.strategy or "merge"
            }

            if args.force:
                options["force"] = True

            if args.dry_run:
                print(f"DRY RUN: Would sync {args.spec_id}")
                return 0

            result = self.manager.sync_worktree(args.spec_id, options)

            print(f"\n\u2713 Sync completed!")
            print(f"  Strategy:  {result['strategy']}")
            print(f"  Before:    +{result['before']['ahead']} -{result['before']['behind']}")
            print(f"  After:     +{result['after']['ahead']} -{result['after']['behind']}")
            print(f"  Timestamp: {result['timestamp']}")

            return 0

        except WorktreeNotFoundError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1

        except GitError as e:
            print(f"Git Error: {e}", file=sys.stderr)
            return 1

        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1

    # ========================================================================
    # Remove Command
    # ========================================================================

    def cmd_remove(self, args: argparse.Namespace) -> int:
        """Handle 'remove' command."""
        try:
            # Get worktree info for confirmation
            entry = self.manager.registry_manager.get_worktree(args.spec_id)
            if not entry:
                print(f"Error: Worktree {args.spec_id} not found", file=sys.stderr)
                return 1

            if args.dry_run:
                print(f"DRY RUN: Would remove worktree {args.spec_id}")
                print(f"  Path:   {entry.path}")
                print(f"  Branch: {entry.branch}")
                return 0

            if not args.force:
                response = input(f"Remove worktree {args.spec_id}? (y/N): ")
                if response.lower() != "y":
                    print("Cancelled.")
                    return 0

            options = {
                "keep_branch": args.keep_branch,
                "backup": args.backup
            }

            self.manager.remove_worktree(args.spec_id, options)

            print(f"\n\u2713 Worktree {args.spec_id} removed successfully!")

            return 0

        except WorktreeNotFoundError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1

        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1

    # ========================================================================
    # Clean Command
    # ========================================================================

    def cmd_clean(self, args: argparse.Namespace) -> int:
        """Handle 'clean' command."""
        try:
            criteria = {}

            if args.merged_only:
                criteria["merged"] = True

            if args.stale:
                criteria["stale_days"] = args.days or 30

            if args.dry_run:
                print(f"DRY RUN: Would clean worktrees matching criteria: {criteria}")
                return 0

            if not args.force:
                response = input(f"Clean worktrees matching criteria? (y/N): ")
                if response.lower() != "y":
                    print("Cancelled.")
                    return 0

            removed = self.manager.cleanup_worktrees(criteria)

            if removed:
                print(f"\n\u2713 Removed {len(removed)} worktree(s):")
                for spec_id in removed:
                    print(f"  - {spec_id}")
            else:
                print(f"\nNo worktrees matched the cleanup criteria.")

            return 0

        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1

    # ========================================================================
    # Go Command
    # ========================================================================

    def cmd_go(self, args: argparse.Namespace) -> int:
        """Handle 'go' command."""
        try:
            path = self.manager.switch_worktree(args.spec_id)

            if args.export:
                print(f"export WORKTREE_PATH=\"{path}\"")
                print(f"cd \"$WORKTREE_PATH\"")
            elif args.absolute:
                print(path)
            else:
                # Relative path from current directory
                try:
                    rel_path = Path(path).relative_to(Path.cwd())
                    print(rel_path)
                except ValueError:
                    print(path)

            return 0

        except WorktreeNotFoundError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1

        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1


# ============================================================================
# Argument Parser
# ============================================================================

def create_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="moai-worktree",
        description="MoAI Git Worktree Management CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s new SPEC-001 "User Authentication"      Create new worktree
  %(prog)s list                                    List all worktrees
  %(prog)s status SPEC-001                         Show worktree status
  %(prog)s sync SPEC-001                           Sync with base branch
  %(prog)s remove SPEC-001 --force                 Remove worktree
  %(prog)s clean --merged-only                     Clean merged worktrees
  %(prog)s go SPEC-001 --absolute                  Get worktree path
        """
    )

    subparsers = parser.add_subparsers(
        dest="command",
        title="Commands",
        description="Available commands"
    )

    # ========================================================================
    # New Command
    # ========================================================================
    new_parser = subparsers.add_parser(
        "new",
        help="Create new worktree",
        description="Create a new Git worktree for SPEC development"
    )

    new_parser.add_argument(
        "spec_id",
        help="SPEC identifier (e.g., SPEC-001)"
    )

    new_parser.add_argument(
        "description",
        nargs="*",
        help="Worktree description"
    )

    new_parser.add_argument(
        "--branch",
        help="Custom branch name"
    )

    new_parser.add_argument(
        "--base",
        help="Base branch (default: main)"
    )

    new_parser.add_argument(
        "--template",
        help="Use predefined template"
    )

    new_parser.add_argument(
        "--shallow",
        action="store_true",
        help="Create shallow clone"
    )

    new_parser.add_argument(
        "--depth",
        type=int,
        default=1,
        help="Clone depth for shallow clone (default: 1)"
    )

    new_parser.add_argument(
        "--force",
        action="store_true",
        help="Force creation even if worktree exists"
    )

    # ========================================================================
    # List Command
    # ========================================================================
    list_parser = subparsers.add_parser(
        "list",
        help="List worktrees",
        description="List all registered worktrees"
    )

    list_parser.add_argument(
        "--format",
        choices=["table", "json"],
        default="table",
        help="Output format"
    )

    list_parser.add_argument(
        "--status",
        choices=["active", "merged", "stale", "error"],
        help="Filter by status"
    )

    list_parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show detailed information"
    )

    # ========================================================================
    # Status Command
    # ========================================================================
    status_parser = subparsers.add_parser(
        "status",
        help="Show worktree status",
        description="Display detailed status information"
    )

    status_parser.add_argument(
        "spec_id",
        nargs="?",
        help="SPEC identifier (omit for current worktree)"
    )

    status_parser.add_argument(
        "--all",
        action="store_true",
        help="Show status of all worktrees"
    )

    status_parser.add_argument(
        "--format",
        choices=["table", "json"],
        default="table",
        help="Output format"
    )

    # ========================================================================
    # Sync Command
    # ========================================================================
    sync_parser = subparsers.add_parser(
        "sync",
        help="Sync worktree",
        description="Synchronize worktree with base branch"
    )

    sync_parser.add_argument(
        "spec_id",
        help="SPEC identifier"
    )

    sync_parser.add_argument(
        "--strategy",
        choices=["merge", "rebase", "squash"],
        default="merge",
        help="Sync strategy (default: merge)"
    )

    sync_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be synced without doing it"
    )

    sync_parser.add_argument(
        "--force",
        action="store_true",
        help="Force sync even with uncommitted changes"
    )

    # ========================================================================
    # Remove Command
    # ========================================================================
    remove_parser = subparsers.add_parser(
        "remove",
        help="Remove worktree",
        description="Remove worktree and clean up registration"
    )

    remove_parser.add_argument(
        "spec_id",
        help="SPEC identifier"
    )

    remove_parser.add_argument(
        "--force",
        action="store_true",
        help="Force removal without confirmation"
    )

    remove_parser.add_argument(
        "--keep-branch",
        action="store_true",
        help="Keep the branch after removing worktree"
    )

    remove_parser.add_argument(
        "--backup",
        action="store_true",
        help="Create backup before removal"
    )

    remove_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be removed without doing it"
    )

    # ========================================================================
    # Clean Command
    # ========================================================================
    clean_parser = subparsers.add_parser(
        "clean",
        help="Clean up worktrees",
        description="Remove merged or stale worktrees"
    )

    clean_parser.add_argument(
        "--merged-only",
        action="store_true",
        help="Only remove worktrees with merged branches"
    )

    clean_parser.add_argument(
        "--stale",
        action="store_true",
        help="Remove stale worktrees"
    )

    clean_parser.add_argument(
        "--days",
        type=int,
        default=30,
        help="Stale threshold in days (default: 30)"
    )

    clean_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be cleaned without doing it"
    )

    clean_parser.add_argument(
        "--force",
        action="store_true",
        help="Skip confirmation prompts"
    )

    # ========================================================================
    # Go Command
    # ========================================================================
    go_parser = subparsers.add_parser(
        "go",
        help="Get worktree path",
        description="Output path for shell navigation"
    )

    go_parser.add_argument(
        "spec_id",
        help="SPEC identifier"
    )

    go_parser.add_argument(
        "--absolute",
        action="store_true",
        help="Show absolute path"
    )

    go_parser.add_argument(
        "--export",
        action="store_true",
        help="Export as environment variable"
    )

    return parser


# ============================================================================
# Main Entry Point
# ============================================================================

def main() -> int:
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    # Get repository path
    repo_path = Path.cwd()

    # Handle command
    handler = CommandHandler(repo_path)

    command_map = {
        "new": handler.cmd_new,
        "list": handler.cmd_list,
        "status": handler.cmd_status,
        "sync": handler.cmd_sync,
        "remove": handler.cmd_remove,
        "clean": handler.cmd_clean,
        "go": handler.cmd_go,
    }

    command_func = command_map.get(args.command)
    if command_func:
        return command_func(args)

    print(f"Unknown command: {args.command}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
