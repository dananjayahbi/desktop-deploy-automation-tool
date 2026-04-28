"""Holds runtime deployment session state."""

from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime
from .result import SessionStatus, Step


@dataclass
class Credentials:
    """SSH connection credentials."""
    host: str = ""
    port: int = 22
    username: str = "ubuntu"
    ppk_path: str = ""
    password: str = ""
    passphrase: str = ""


@dataclass
class AppConfig:
    """Application-specific configuration for deployment."""
    app_name: str = ""
    folder_name: str = ""
    server_ip: str = ""
    pm2_name: str = ""
    wsgi_module: str = ""
    gunicorn_workers: int = 3
    tar_gz_local_path: str = ""
    exclude_patterns: list = field(default_factory=list)


@dataclass
class DeploymentSession:
    """Complete runtime state for a single deployment operation."""
    scenario_id: str = ""
    scenario_name: str = ""
    credentials: Credentials = field(default_factory=Credentials)
    app_config: AppConfig = field(default_factory=AppConfig)
    steps: list = field(default_factory=list)
    current_step_index: int = 0
    execution_log: list = field(default_factory=list)
    status: SessionStatus = SessionStatus.IDLE
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    cancelled: bool = False

    @property
    def elapsed_seconds(self) -> float:
        if self.start_time and self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        if self.start_time:
            return (datetime.now() - self.start_time).total_seconds()
        return 0.0

    @property
    def current_step(self) -> Optional[Step]:
        if 0 <= self.current_step_index < len(self.steps):
            return self.steps[self.current_step_index]
        return None

    @property
    def progress(self) -> float:
        if not self.steps:
            return 0.0
        completed = sum(1 for s in self.steps if s.status in (
            StepStatus.SUCCESS, StepStatus.FAILED,
            StepStatus.PERMANENTLY_FAILED, StepStatus.SKIPPED
        ))
        return completed / len(self.steps) * 100