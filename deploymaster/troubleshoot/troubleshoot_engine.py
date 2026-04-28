"""Main entry point for error analysis and recovery."""

from typing import Optional
from core.result import StepResult, ErrorType
from .error_classifier import ErrorClassifier
from .fix_registry import FixRegistry


class TroubleshootEngine:
    """Analyzes step output and determines the appropriate fix strategy."""

    def __init__(self, ssh_client=None):
        self.ssh_client = ssh_client
        self.classifier = ErrorClassifier()
        self.registry = FixRegistry()
        self._consecutive_unknown_count = 0

    def analyze(self, result: StepResult) -> ErrorType:
        """
        Analyze step output and classify the error.
        Returns the classified ErrorType.
        """
        error_type = self.classifier.classify(result)

        if error_type == ErrorType.UNKNOWN:
            self._consecutive_unknown_count += 1
        else:
            self._consecutive_unknown_count = 0

        return error_type

    def get_fix(self, error_type: ErrorType) -> Optional[dict]:
        """
        Get the fix strategy for a given error type.
        Returns None if no fix is available (permanent failure).
        """
        fix = self.registry.get_fix(error_type)

        if fix is None:
            return None

        # For NGINX_CONFIG_SYNTAX_ERROR, don't retry - needs manual intervention
        if error_type == ErrorType.NGINX_CONFIG_SYNTAX_ERROR:
            return fix

        # For consecutive unknown errors, escalate
        if error_type == ErrorType.UNKNOWN and self._consecutive_unknown_count > 3:
            return None

        return fix

    def reset(self) -> None:
        """Reset the engine state for a new deployment."""
        self._consecutive_unknown_count = 0