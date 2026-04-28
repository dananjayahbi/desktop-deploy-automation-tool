"""Classifies error type from command output."""

import re
from typing import Optional
from core.result import StepResult, ErrorType


class ErrorClassifier:
    """Classifies error type from command output using pattern matching."""

    # Pattern definitions: (error_type, patterns_to_match)
    ERROR_PATTERNS = [
        (ErrorType.APT_LOCK, [
            "could not get lock /var/lib/dpkg/lock",
            "could not get lock /var/lib/dpkg/lock-frontend",
            "unable to lock the administration directory",
            "is locked by another process",
        ]),
        (ErrorType.APT_DPKG_INTERRUPTED, [
            "dpkg was interrupted",
            "dpkg --configure -a",
            "run 'dpkg --configure -a'",
        ]),
        (ErrorType.PORT_IN_USE, [
            "address already in use",
            "port is already allocated",
            "bind to 0.0.0.0:80 failed",
            "bind to 0.0.0.0:3000 failed",
            "eaddrinuse",
        ]),
        (ErrorType.PM2_PROCESS_NOT_FOUND, [
            "process not found",
            "pm2: process not found",
            "error: process not found",
            "name is not managed by pm2",
        ]),
        (ErrorType.PM2_PORT_CONFLICT, [
            "pm2: error",
            "errored",
            "port 3000 already in use",
            "listen eaddrinuse",
        ]),
        (ErrorType.NGINX_CONFIG_SYNTAX_ERROR, [
            "nginx: [emerg]",
            "nginx configuration test failed",
            "syntax error",
        ]),
        (ErrorType.NGINX_SYMLINK_EXISTS, [
            "failed to create symbolic link",
            "file exists",
            "ln: failed to create symlink",
        ]),
        (ErrorType.YARN_INSTALL_NETWORK, [
            "error an unexpected error occurred",
            "network issue",
            "getaddrinfo enotfound",
            "connect econnrefused",
            "yarn install failed",
        ]),
        (ErrorType.PERMISSION_DENIED, [
            "permission denied",
            "eacces",
            "operation not permitted",
        ]),
        (ErrorType.SYSTEMD_UNIT_NOT_FOUND, [
            "unit not found",
            "could not be found",
            "unit gunicorn.service not found",
            "unit gunicorn.socket not found",
        ]),
        (ErrorType.GUNICORN_SOCKET_FAILED, [
            "active: failed",
            "gunicorn.socket: failed",
            "socket failed",
            "could not start gunicorn.socket",
        ]),
        (ErrorType.PYTHON_VENV_EXISTS, [
            "file exists: venv",
            "venv already exists",
            "virtual environment already exists",
        ]),
        (ErrorType.DJANGO_MIGRATION_CONFLICT, [
            "conflicting migrations",
            "commanderror: conflicting migrations",
            "migration history mismatch",
        ]),
        (ErrorType.TAR_FILE_NOT_FOUND, [
            "cannot open: no such file or directory",
            "tar: cannot open",
            "no such file or directory",
        ]),
        (ErrorType.NODE_NOT_FOUND, [
            "node: not found",
            "node: command not found",
            "npm: not found",
            "npm: command not found",
        ]),
        (ErrorType.PACKAGE_NOT_FOUND, [
            "unable to locate package",
            "package not found",
            "has no installation candidate",
        ]),
    ]

    @classmethod
    def classify(cls, result: StepResult) -> ErrorType:
        """
        Analyze step output and classify the error type.
        Returns ErrorType.UNKNOWN if no pattern matches.
        """
        combined = (result.stdout + " " + result.stderr).lower()

        for error_type, patterns in cls.ERROR_PATTERNS:
            for pattern in patterns:
                if pattern.lower() in combined:
                    return error_type

        # Check exit code for generic failure
        if result.exit_code != 0 and not result.timed_out:
            return ErrorType.UNKNOWN

        if result.timed_out:
            return ErrorType.UNKNOWN

        return ErrorType.UNKNOWN