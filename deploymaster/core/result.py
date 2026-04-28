"""Standardized result/response objects for deployment steps."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class StepStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    RETRYING = "retrying"
    PERMANENTLY_FAILED = "permanently_failed"
    SKIPPED = "skipped"


class SessionStatus(Enum):
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ErrorType(Enum):
    APT_LOCK = "apt_lock"
    APT_DPKG_INTERRUPTED = "apt_dpkg_interrupted"
    PORT_IN_USE = "port_in_use"
    PM2_PROCESS_NOT_FOUND = "pm2_process_not_found"
    PM2_PORT_CONFLICT = "pm2_port_conflict"
    NGINX_CONFIG_SYNTAX_ERROR = "nginx_config_syntax_error"
    NGINX_SYMLINK_EXISTS = "nginx_symlink_exists"
    YARN_INSTALL_NETWORK = "yarn_install_network"
    PERMISSION_DENIED = "permission_denied"
    SYSTEMD_UNIT_NOT_FOUND = "systemd_unit_not_found"
    GUNICORN_SOCKET_FAILED = "gunicorn_socket_failed"
    PYTHON_VENV_EXISTS = "python_venv_exists"
    DJANGO_MIGRATION_CONFLICT = "django_migration_conflict"
    TAR_FILE_NOT_FOUND = "tar_file_not_found"
    NODE_NOT_FOUND = "node_not_found"
    PACKAGE_NOT_FOUND = "package_not_found"
    UNKNOWN = "unknown"


@dataclass
class StepResult:
    """Result of a single SSH command execution."""
    stdout: str = ""
    stderr: str = ""
    exit_code: int = -1
    duration_seconds: float = 0.0
    timed_out: bool = False
    error_type: Optional[ErrorType] = None


@dataclass
class Step:
    """A single step in a deployment pipeline."""
    step_id: str
    name: str
    command: str = ""
    expected_exit_codes: list = field(default_factory=lambda: [0])
    timeout_seconds: int = 120
    retry_allowed: bool = True
    max_retries: int = 3
    success_keywords: Optional[list] = None
    failure_keywords: Optional[list] = None
    pre_step_delay_seconds: int = 0
    status: StepStatus = StepStatus.PENDING
    result: Optional[StepResult] = None
    retry_count: int = 0
    troubleshoot_actions: list = field(default_factory=list)