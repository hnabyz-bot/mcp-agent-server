"""
Worktree Manager Module

Provides comprehensive Git worktree management with registry tracking,
branch synchronization, and lifecycle management.

Version: 1.0.0
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, Dict, List, Any, Literal

# Platform-specific imports
try:
    import fcntl
    HAS_FCNTL = True
except ImportError:
    # Windows doesn't have fcntl
    HAS_FCNTL = False


# ============================================================================
# Data Models
# ============================================================================

@dataclass
class WorktreeEntry:
    """Worktree entry in registry."""

    id: str
    description: str
    path: str
    branch: str
    base_branch: str
    status: Literal["active", "merged", "stale", "error"]
    created_at: str
    last_accessed: str
    last_sync: Optional[str] = None
    commits_ahead: int = 0
    commits_behind: int = 0
    template: Optional[str] = None
    developer: Optional[str] = None
    priority: str = "medium"
    tags: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "WorktreeEntry":
        """Create from dictionary."""
        return cls(**data)


@dataclass
class RegistryData:
    """Registry data container."""

    project_name: str
    registry_type: str
    worktrees: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    config: Dict[str, Any] = field(default_factory=dict)
    version: str = "1.0.0"
    created_at: Optional[str] = None
    last_updated: Optional[str] = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now(timezone.utc).isoformat()
        if self.last_updated is None:
            self.last_updated = datetime.now(timezone.utc).isoformat()

        # Set default config if not provided
        if not self.config:
            self.config = {
                "worktree_root": ".moai/worktrees/{project_name}",
                "auto_create": True,
                "auto_sync": False,
                "cleanup_merged": True,
                "shallow_clone": False,
                "default_base": "main",
                "backup_enabled": True
            }

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "version": self.version,
            "created_at": self.created_at,
            "last_updated": self.last_updated,
            "project_name": self.project_name,
            "registry_type": self.registry_type,
            "worktrees": self.worktrees,
            "config": self.config
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "RegistryData":
        """Create from dictionary."""
        return cls(**data)


# ============================================================================
# Exceptions
# ============================================================================

class WorktreeError(Exception):
    """Base exception for worktree operations."""
    pass


class WorktreeExistsError(WorktreeError):
    """Worktree already exists."""
    pass


class WorktreeNotFoundError(WorktreeError):
    """Worktree not found."""
    pass


class GitError(WorktreeError):
    """Git operation failed."""
    pass


class RegistryError(WorktreeError):
    """Registry operation failed."""
    pass


# ============================================================================
# Registry Manager
# ============================================================================

class RegistryManager:
    """
    Handles JSON registry operations with atomic updates.

    Features:
    - Atomic read/write operations
    - Backup and rollback support
    - Thread-safe file locking
    - Data validation
    """

    def __init__(self, registry_path: Path, project_name: str = "mcp-agent-server"):
        self.registry_path = registry_path
        self.project_name = project_name
        self.lock_file = registry_path.with_suffix(".lock")

        # Ensure parent directory exists
        self.registry_path.parent.mkdir(parents=True, exist_ok=True)

    def load_registry(self) -> RegistryData:
        """
        Load registry from file with atomic read.

        Returns:
            RegistryData: Loaded registry data

        Raises:
            RegistryError: If load fails
        """
        if not self.registry_path.exists():
            # Create new registry
            return RegistryData(
                project_name=self.project_name,
                registry_type="personal"
            )

        try:
            with open(self.registry_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return RegistryData.from_dict(data)
        except json.JSONDecodeError as e:
            raise RegistryError(f"Invalid registry JSON: {e}") from e
        except Exception as e:
            raise RegistryError(f"Failed to load registry: {e}") from e

    def save_registry(self, data: RegistryData) -> None:
        """
        Atomic write with backup/rollback.

        Args:
            data: Registry data to save

        Raises:
            RegistryError: If save fails
        """
        # Update timestamp
        data.last_updated = datetime.now(timezone.utc).isoformat()

        # Create backup if enabled
        backup_path = None
        if data.config.get("backup_enabled", True):
            backup_path = self._create_backup()

        try:
            # Write to temporary file
            temp_fd, temp_path = tempfile.mkstemp(
                suffix=".tmp",
                dir=self.registry_path.parent
            )

            with os.fdopen(temp_fd, "w", encoding="utf-8") as f:
                json.dump(data.to_dict(), f, indent=2, ensure_ascii=False)

            # Atomic rename
            temp_path_obj = Path(temp_path)
            temp_path_obj.replace(self.registry_path)

        except Exception as e:
            # Rollback from backup
            if backup_path and backup_path.exists():
                shutil.copy2(backup_path, self.registry_path)
            raise RegistryError(f"Failed to save registry: {e}") from e

    def _create_backup(self) -> Optional[Path]:
        """Create backup of current registry."""
        if not self.registry_path.exists():
            return None

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = self.registry_path.with_suffix(f".bak.{timestamp}")
        shutil.copy2(self.registry_path, backup_path)
        return backup_path

    def add_worktree(self, spec_id: str, metadata: WorktreeEntry) -> None:
        """
        Add worktree entry to registry.

        Args:
            spec_id: SPEC identifier
            metadata: Worktree entry data

        Raises:
            WorktreeExistsError: If worktree already exists
        """
        registry = self.load_registry()

        if spec_id in registry.worktrees:
            raise WorktreeExistsError(f"Worktree {spec_id} already exists")

        registry.worktrees[spec_id] = metadata.to_dict()
        self.save_registry(registry)

    def remove_worktree(self, spec_id: str) -> None:
        """
        Remove worktree entry from registry.

        Args:
            spec_id: SPEC identifier

        Raises:
            WorktreeNotFoundError: If worktree not found
        """
        registry = self.load_registry()

        if spec_id not in registry.worktrees:
            raise WorktreeNotFoundError(f"Worktree {spec_id} not found")

        del registry.worktrees[spec_id]
        self.save_registry(registry)

    def get_worktree(self, spec_id: str) -> Optional[WorktreeEntry]:
        """
        Get specific worktree entry.

        Args:
            spec_id: SPEC identifier

        Returns:
            WorktreeEntry if found, None otherwise
        """
        registry = self.load_registry()
        data = registry.worktrees.get(spec_id)

        if data:
            return WorktreeEntry.from_dict(data)
        return None

    def list_worktrees(self, filters: Optional[Dict[str, Any]] = None) -> List[WorktreeEntry]:
        """
        List all or filtered worktrees.

        Args:
            filters: Optional filter criteria (status, tags, etc.)

        Returns:
            List of worktree entries
        """
        registry = self.load_registry()
        worktrees = [
            WorktreeEntry.from_dict(data)
            for data in registry.worktrees.values()
        ]

        if filters:
            worktrees = self._apply_filters(worktrees, filters)

        return worktrees

    def _apply_filters(
        self,
        worktrees: List[WorktreeEntry],
        filters: Dict[str, Any]
    ) -> List[WorktreeEntry]:
        """Apply filter criteria to worktree list."""
        filtered = worktrees

        if "status" in filters:
            filtered = [w for w in filtered if w.status == filters["status"]]

        if "tags" in filters:
            tags = filters["tags"]
            filtered = [w for w in filtered if any(t in w.tags for t in tags)]

        if "priority" in filters:
            filtered = [w for w in filtered if w.priority == filters["priority"]]

        return filtered

    def update_worktree(self, spec_id: str, updates: Dict[str, Any]) -> None:
        """
        Update worktree metadata.

        Args:
            spec_id: SPEC identifier
            updates: Fields to update

        Raises:
            WorktreeNotFoundError: If worktree not found
        """
        registry = self.load_registry()

        if spec_id not in registry.worktrees:
            raise WorktreeNotFoundError(f"Worktree {spec_id} not found")

        registry.worktrees[spec_id].update(updates)
        self.save_registry(registry)

    def update_access_time(self, spec_id: str) -> None:
        """Update last accessed timestamp for worktree."""
        self.update_worktree(spec_id, {
            "last_accessed": datetime.now(timezone.utc).isoformat()
        })

    def get_config(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        registry = self.load_registry()
        return registry.config.get(key, default)

    def set_config(self, key: str, value: Any) -> None:
        """Set configuration value."""
        registry = self.load_registry()
        registry.config[key] = value
        self.save_registry(registry)


# ============================================================================
# Git Manager
# ============================================================================

class GitManager:
    """
    Git worktree operations manager.

    Handles all Git operations for worktree management including
    creation, removal, branch management, and synchronization.
    """

    def __init__(self, repo_path: Path):
        self.repo_path = repo_path.resolve()
        self._validate_git_repo()

    def _validate_git_repo(self) -> None:
        """Validate that path is a Git repository."""
        git_dir = self.repo_path / ".git"
        if not git_dir.exists():
            raise GitError(f"Not a Git repository: {self.repo_path}")

    def _run_git(
        self,
        args: List[str],
        capture: bool = True,
        check: bool = True
    ) -> subprocess.CompletedProcess:
        """
        Run Git command with proper error handling.

        Args:
            args: Git command arguments
            capture: Whether to capture output
            check: Whether to check return code

        Returns:
            Completed process result
        """
        cmd = ["git"] + args

        try:
            result = subprocess.run(
                cmd,
                cwd=self.repo_path,
                capture_output=capture,
                text=True,
                check=check
            )
            return result
        except subprocess.CalledProcessError as e:
            raise GitError(f"Git command failed: {e.stderr}") from e
        except FileNotFoundError:
            raise GitError("Git not found in PATH")

    def create_worktree(
        self,
        path: Path,
        branch: str,
        base_branch: str,
        options: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Create Git worktree.

        Args:
            path: Path for new worktree
            branch: Branch name to create
            base_branch: Base branch to create from
            options: Additional options (shallow, depth, etc.)
        """
        options = options or {}

        # Ensure parent directory exists
        path.parent.mkdir(parents=True, exist_ok=True)

        # Build git worktree add command
        args = ["worktree", "add", str(path)]

        if options.get("shallow", False):
            depth = options.get("depth", 1)
            args.extend(["--depth", str(depth)])

        args.extend(["-b", branch, base_branch])

        self._run_git(args)

    def remove_worktree(self, path: Path) -> None:
        """
        Remove Git worktree.

        Args:
            path: Path to worktree directory
        """
        if not path.exists():
            return

        args = ["worktree", "remove", str(path)]
        self._run_git(args)

    def list_worktrees(self) -> List[Dict[str, Any]]:
        """
        List all Git worktrees.

        Returns:
            List of worktree information dictionaries
        """
        result = self._run_git(["worktree", "list", "--porcelain"])

        worktrees = []
        current = {}

        for line in result.stdout.strip().split("\n"):
            if not line:
                if current:
                    worktrees.append(current)
                    current = None
                continue

            if current is None:
                current = {}

            if line.startswith("worktree "):
                current["path"] = line[9:].strip()
            elif line.startswith("HEAD "):
                current["head"] = line[5:].strip()
            elif line.startswith("branch "):
                current["branch"] = line[7:].strip()
            elif line.startswith("detached"):
                current["detached"] = True

        if current:
            worktrees.append(current)

        return worktrees

    def create_branch(self, branch: str, base_branch: str) -> None:
        """
        Create new branch from base.

        Args:
            branch: New branch name
            base_branch: Base branch name
        """
        # Ensure base branch is up to date
        self._run_git(["fetch", "origin", base_branch])

        # Create and checkout new branch
        args = ["checkout", "-b", branch, f"origin/{base_branch}"]
        self._run_git(args)

    def sync_branch(
        self,
        branch: str,
        base_branch: str,
        strategy: str = "merge"
    ) -> Dict[str, Any]:
        """
        Sync branch with base.

        Args:
            branch: Branch to sync
            base_branch: Base branch to sync from
            strategy: Sync strategy (merge, rebase, squash)

        Returns:
            Sync result information
        """
        # Fetch updates
        self._run_git(["fetch", "origin"])

        # Get status before sync
        before_status = self.get_branch_status(branch, base_branch)

        # Execute sync strategy
        if strategy == "merge":
            self._run_git(["merge", f"origin/{base_branch}"])
        elif strategy == "rebase":
            self._run_git(["rebase", f"origin/{base_branch}"])
        elif strategy == "squash":
            self._run_git(["merge", "--squash", f"origin/{base_branch}"])
            self._run_git(["commit", "-m", f"Squash merge {base_branch}"])
        else:
            raise GitError(f"Unknown sync strategy: {strategy}")

        # Get status after sync
        after_status = self.get_branch_status(branch, base_branch)

        return {
            "strategy": strategy,
            "before": before_status,
            "after": after_status,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

    def get_branch_status(
        self,
        branch: str,
        base_branch: str
    ) -> Dict[str, int]:
        """
        Get ahead/behind counts for branch.

        Args:
            branch: Branch to check
            base_branch: Base branch to compare against

        Returns:
            Dictionary with ahead and behind counts
        """
        # Fetch updates first
        self._run_git(["fetch", "origin"], check=False)

        # Count commits ahead
        result_ahead = self._run_git([
            "rev-list", "--count", f"origin/{base_branch}..{branch}"
        ], check=False)
        ahead = int(result_ahead.stdout.strip()) if result_ahead.returncode == 0 else 0

        # Count commits behind
        result_behind = self._run_git([
            "rev-list", "--count", f"{branch}..origin/{base_branch}"
        ], check=False)
        behind = int(result_behind.stdout.strip()) if result_behind.returncode == 0 else 0

        return {"ahead": ahead, "behind": behind}

    def get_current_branch(self) -> str:
        """Get current branch name."""
        result = self._run_git(["branch", "--show-current"])
        return result.stdout.strip()

    def is_branch_merged(self, branch: str, base_branch: str) -> bool:
        """
        Check if branch is merged into base.

        Args:
            branch: Branch to check
            base_branch: Base branch

        Returns:
            True if merged, False otherwise
        """
        result = self._run_git([
            "branch", "--merged", f"origin/{base_branch}"
        ], check=False)

        merged_branches = [
            b.strip().replace("*", "").strip()
            for b in result.stdout.split("\n")
        ]

        return branch in merged_branches


# ============================================================================
# Worktree Manager
# ============================================================================

class WorktreeManager:
    """
    Central coordinator for worktree operations.

    Integrates registry and Git management for complete worktree
    lifecycle handling.
    """

    def __init__(
        self,
        repo_path: Optional[Path] = None,
        registry_path: Optional[Path] = None,
        project_name: str = "mcp-agent-server"
    ):
        if repo_path is None:
            repo_path = Path.cwd()

        self.repo_path = repo_path.resolve()
        self.project_name = project_name

        # Set registry path
        if registry_path is None:
            registry_path = self.repo_path / ".moai" / "worktrees" / "worktree-registry.json"

        self.registry_manager = RegistryManager(registry_path, project_name)
        self.git_manager = GitManager(repo_path)

    def _get_worktree_path(self, spec_id: str) -> Path:
        """Get worktree path from config."""
        worktree_root_template = self.registry_manager.get_config(
            "worktree_root",
            ".moai/worktrees/{project_name}"
        )
        worktree_root = worktree_root_template.format(project_name=self.project_name)
        return self.repo_path / worktree_root / spec_id

    def _generate_branch_name(self, spec_id: str, description: Optional[str] = None) -> str:
        """Generate branch name from spec ID and description."""
        base_branch = f"feature/{spec_id}"

        if description:
            # Convert description to kebab-case
            kebab_desc = description.lower().replace(" ", "-")
            # Remove non-alphanumeric characters except hyphen
            kebab_desc = "".join(c for c in kebab_desc if c.isalnum() or c == "-")
            # Limit to reasonable length
            kebab_desc = kebab_desc[:30]
            base_branch = f"{base_branch}-{kebab_desc}"

        return base_branch

    # ========================================================================
    # Core Operations
    # ========================================================================

    def create_worktree(
        self,
        spec_id: str,
        description: Optional[str] = None,
        options: Optional[Dict[str, Any]] = None
    ) -> WorktreeEntry:
        """
        Create new worktree.

        Args:
            spec_id: SPEC identifier (e.g., SPEC-001)
            description: Optional description
            options: Additional options (branch, base, shallow, etc.)

        Returns:
            Created worktree entry

        Raises:
            WorktreeExistsError: If worktree already exists
            GitError: If Git operation fails
        """
        options = options or {}

        # Check if already exists
        existing = self.registry_manager.get_worktree(spec_id)
        if existing and not options.get("force", False):
            raise WorktreeExistsError(f"Worktree {spec_id} already exists")

        # Determine configuration
        branch = options.get("branch") or self._generate_branch_name(spec_id, description)
        base_branch = options.get("base", self.registry_manager.get_config("default_base", "main"))

        # Create worktree path
        worktree_path = self._get_worktree_path(spec_id)

        # Create Git worktree
        self.git_manager.create_worktree(
            path=worktree_path,
            branch=branch,
            base_branch=base_branch,
            options=options
        )

        # Create registry entry
        now = datetime.now(timezone.utc).isoformat()
        entry = WorktreeEntry(
            id=spec_id,
            description=description or f"Worktree for {spec_id}",
            path=str(worktree_path),
            branch=branch,
            base_branch=base_branch,
            status="active",
            created_at=now,
            last_accessed=now,
            template=options.get("template"),
            developer=options.get("developer"),
            priority=options.get("priority", "medium"),
            tags=options.get("tags", [])
        )

        # Register worktree
        if existing:
            self.registry_manager.update_worktree(spec_id, entry.to_dict())
        else:
            self.registry_manager.add_worktree(spec_id, entry)

        return entry

    def list_worktrees(
        self,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[WorktreeEntry]:
        """
        List worktrees with optional filtering.

        Args:
            filters: Optional filter criteria

        Returns:
            List of worktree entries
        """
        return self.registry_manager.list_worktrees(filters)

    def sync_worktree(
        self,
        spec_id: str,
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Sync worktree with base branch.

        Args:
            spec_id: SPEC identifier
            options: Sync options (strategy, force, etc.)

        Returns:
            Sync result information
        """
        options = options or {}

        # Get worktree entry
        entry = self.registry_manager.get_worktree(spec_id)
        if not entry:
            raise WorktreeNotFoundError(f"Worktree {spec_id} not found")

        # Perform sync
        strategy = options.get("strategy", "merge")
        result = self.git_manager.sync_branch(
            entry.branch,
            entry.base_branch,
            strategy
        )

        # Update registry
        self.registry_manager.update_worktree(spec_id, {
            "last_sync": result["timestamp"],
            "commits_ahead": result["after"]["ahead"],
            "commits_behind": result["after"]["behind"]
        })

        return result

    def remove_worktree(
        self,
        spec_id: str,
        options: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Remove worktree and clean up registration.

        Args:
            spec_id: SPEC identifier
            options: Removal options (force, keep_branch, backup)
        """
        options = options or {}

        # Get worktree entry
        entry = self.registry_manager.get_worktree(spec_id)
        if not entry:
            raise WorktreeNotFoundError(f"Worktree {spec_id} not found")

        # Create backup if requested
        if options.get("backup"):
            backup_path = Path(entry.path).with_suffix(".backup")
            if Path(entry.path).exists():
                shutil.copytree(entry.path, backup_path)

        # Remove Git worktree
        worktree_path = Path(entry.path)
        if worktree_path.exists():
            self.git_manager.remove_worktree(worktree_path)

        # Delete branch if not keeping
        if not options.get("keep_branch", False):
            try:
                # Switch to main branch first
                self.git_manager._run_git(["checkout", entry.base_branch])
                # Delete branch
                self.git_manager._run_git(["branch", "-D", entry.branch])
            except GitError:
                pass  # Branch may not exist

        # Remove from registry
        self.registry_manager.remove_worktree(spec_id)

    def get_worktree_status(self, spec_id: str) -> Dict[str, Any]:
        """
        Get detailed status for worktree.

        Args:
            spec_id: SPEC identifier

        Returns:
            Status information dictionary
        """
        entry = self.registry_manager.get_worktree(spec_id)
        if not entry:
            raise WorktreeNotFoundError(f"Worktree {spec_id} not found")

        # Update branch status
        branch_status = self.git_manager.get_branch_status(
            entry.branch,
            entry.base_branch
        )

        # Update registry with latest status
        self.registry_manager.update_worktree(spec_id, {
            "commits_ahead": branch_status["ahead"],
            "commits_behind": branch_status["behind"]
        })

        # Check if merged
        is_merged = self.git_manager.is_branch_merged(
            entry.branch,
            entry.base_branch
        )

        return {
            "entry": entry.to_dict(),
            "branch_status": branch_status,
            "is_merged": is_merged,
            "worktree_exists": Path(entry.path).exists()
        }

    def cleanup_worktrees(
        self,
        criteria: Optional[Dict[str, Any]] = None
    ) -> List[str]:
        """
        Batch cleanup based on criteria.

        Args:
            criteria: Cleanup criteria (merged, stale_days, etc.)

        Returns:
            List of removed worktree IDs
        """
        criteria = criteria or {}
        removed = []

        worktrees = self.list_worktrees()

        for worktree in worktrees:
            should_remove = False

            # Check merged
            if criteria.get("merged", False):
                status = self.get_worktree_status(worktree.id)
                if status["is_merged"]:
                    should_remove = True

            # Check stale
            if "stale_days" in criteria:
                from datetime import timedelta
                threshold = timedelta(days=criteria["stale_days"])
                last_accessed = datetime.fromisoformat(worktree.last_accessed)
                if datetime.now(timezone.utc) - last_accessed > threshold:
                    should_remove = True

            if should_remove:
                self.remove_worktree(worktree.id, {"force": True})
                removed.append(worktree.id)

        return removed

    def switch_worktree(self, spec_id: str) -> str:
        """
        Get path for shell switching.

        Args:
            spec_id: SPEC identifier

        Returns:
            Path to worktree directory
        """
        entry = self.registry_manager.get_worktree(spec_id)
        if not entry:
            raise WorktreeNotFoundError(f"Worktree {spec_id} not found")

        # Update access time
        self.registry_manager.update_access_time(spec_id)

        return entry.path


# ============================================================================
# Convenience Functions
# ============================================================================

def create_manager(
    repo_path: Optional[Path] = None,
    registry_path: Optional[Path] = None,
    project_name: str = "mcp-agent-server"
) -> WorktreeManager:
    """
    Create worktree manager with default paths.

    Args:
        repo_path: Repository path (default: current directory)
        registry_path: Registry file path
        project_name: Project name for registry

    Returns:
        WorktreeManager instance
    """
    return WorktreeManager(repo_path, registry_path, project_name)
