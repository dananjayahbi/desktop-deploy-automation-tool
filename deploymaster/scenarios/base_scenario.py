"""Abstract base class all scenarios inherit from."""

from abc import ABC, abstractmethod
from typing import List
from core.session import AppConfig
from core.result import Step


class BaseScenario(ABC):
    """Abstract base class for deployment scenarios."""

    def __init__(self):
        self._id: str = ""
        self._name: str = ""

    @property
    def id(self) -> str:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @abstractmethod
    def get_step_list(self, app_config: AppConfig) -> List[Step]:
        """Return the ordered list of steps for this scenario."""
        pass

    def _make_step(self, step_id: str, name: str, command: str,
                   timeout: int = 120, retry_allowed: bool = True,
                   max_retries: int = 3, success_keywords: list = None,
                   failure_keywords: list = None,
                   pre_step_delay: int = 0) -> Step:
        """Helper to create a Step with consistent defaults."""
        return Step(
            step_id=step_id,
            name=name,
            command=command,
            timeout_seconds=timeout,
            retry_allowed=retry_allowed,
            max_retries=max_retries,
            success_keywords=success_keywords,
            failure_keywords=failure_keywords,
            pre_step_delay_seconds=pre_step_delay,
        )