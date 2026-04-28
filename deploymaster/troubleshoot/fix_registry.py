"""Maps error types to fix strategies."""

from typing import Optional
from core.result import ErrorType


class FixRegistry:
    """Registry mapping ErrorType to fix strategies."""

    @staticmethod
    def get_fix(error_type: ErrorType) -> Optional[dict]:
        """
        Return a fix strategy dict for the given error type.
        Returns None if no fix is available.
        
        Fix strategy format:
        {
            "description": str,
            "fix_commands": list[str],
            "retry_original_step": bool,
            "requires_delay_after_fix": bool,
        }
        """
        fix_map = {
            ErrorType.APT_LOCK: {
                "description": "APT lock detected. Removing lock and configuring pending packages...",
                "fix_commands": [
                    "sudo rm -f /var/lib/dpkg/lock-frontend",
                    "sudo rm -f /var/lib/apt/lists/lock",
                    "sudo rm -f /var/cache/apt/archives/lock",
                    "sudo rm -f /var/lib/dpkg/lock",
                    "sudo dpkg --configure -a",
                ],
                "retry_original_step": True,
                "requires_delay_after_fix": True,
            },
            ErrorType.APT_DPKG_INTERRUPTED: {
                "description": "dpkg was interrupted. Running dpkg --configure -a...",
                "fix_commands": [
                    "sudo dpkg --configure -a",
                ],
                "retry_original_step": True,
                "requires_delay_after_fix": True,
            },
            ErrorType.PORT_IN_USE: {
                "description": "Port is already in use. Identifying and freeing the port...",
                "fix_commands": [
                    "sudo fuser -k 80/tcp 2>/dev/null || true",
                    "sudo fuser -k 3000/tcp 2>/dev/null || true",
                    "sudo fuser -k 443/tcp 2>/dev/null || true",
                    "sleep 3",
                ],
                "retry_original_step": True,
                "requires_delay_after_fix": True,
            },
            ErrorType.PM2_PROCESS_NOT_FOUND: {
                "description": "PM2 process not found. Cleaning PM2 state and retrying...",
                "fix_commands": [
                    "pm2 delete all 2>/dev/null || true",
                    "pm2 flush 2>/dev/null || true",
                ],
                "retry_original_step": True,
                "requires_delay_after_fix": False,
            },
            ErrorType.PM2_PORT_CONFLICT: {
                "description": "PM2 port conflict detected. Stopping all PM2 processes and retrying...",
                "fix_commands": [
                    "pm2 delete all 2>/dev/null || true",
                    "pm2 flush 2>/dev/null || true",
                    "sudo fuser -k 3000/tcp 2>/dev/null || true",
                    "sleep 2",
                ],
                "retry_original_step": True,
                "requires_delay_after_fix": True,
            },
            ErrorType.NGINX_CONFIG_SYNTAX_ERROR: {
                "description": "Nginx configuration has syntax errors. This requires manual review.",
                "fix_commands": [
                    "sudo nginx -t 2>&1",
                ],
                "retry_original_step": False,
                "requires_delay_after_fix": False,
            },
            ErrorType.NGINX_SYMLINK_EXISTS: {
                "description": "Nginx symlink already exists. Removing and recreating...",
                "fix_commands": [
                    "sudo rm -f /etc/nginx/sites-enabled/*",
                ],
                "retry_original_step": True,
                "requires_delay_after_fix": False,
            },
            ErrorType.YARN_INSTALL_NETWORK: {
                "description": "Network issue during yarn install. Waiting and retrying...",
                "fix_commands": [
                    "sleep 10",
                ],
                "retry_original_step": True,
                "requires_delay_after_fix": False,
            },
            ErrorType.PERMISSION_DENIED: {
                "description": "Permission denied error. Fixing directory permissions...",
                "fix_commands": [
                    "sudo chmod -R 755 /home/ubuntu",
                    "sudo chown -R ubuntu:ubuntu /home/ubuntu",
                ],
                "retry_original_step": True,
                "requires_delay_after_fix": False,
            },
            ErrorType.SYSTEMD_UNIT_NOT_FOUND: {
                "description": "Systemd unit not found. The service may not be installed yet.",
                "fix_commands": [
                    "sudo systemctl daemon-reload",
                ],
                "retry_original_step": True,
                "requires_delay_after_fix": True,
            },
            ErrorType.GUNICORN_SOCKET_FAILED: {
                "description": "Gunicorn socket failed to start. Reloading systemd and retrying...",
                "fix_commands": [
                    "sudo systemctl daemon-reload",
                    "sudo systemctl stop gunicorn.socket 2>/dev/null || true",
                    "sleep 3",
                ],
                "retry_original_step": True,
                "requires_delay_after_fix": True,
            },
            ErrorType.PYTHON_VENV_EXISTS: {
                "description": "Virtual environment already exists. Removing and recreating...",
                "fix_commands": [
                    "rm -rf venv",
                ],
                "retry_original_step": True,
                "requires_delay_after_fix": False,
            },
            ErrorType.DJANGO_MIGRATION_CONFLICT: {
                "description": "Migration conflict detected. Attempting to resolve...",
                "fix_commands": [
                    "python manage.py migrate --run-syncdb 2>/dev/null || true",
                ],
                "retry_original_step": True,
                "requires_delay_after_fix": False,
            },
            ErrorType.TAR_FILE_NOT_FOUND: {
                "description": "Archive file not found. The upload may have failed.",
                "fix_commands": [
                    "ls -la /home/ubuntu/",
                ],
                "retry_original_step": True,
                "requires_delay_after_fix": False,
            },
            ErrorType.NODE_NOT_FOUND: {
                "description": "Node.js not found. Checking PATH and installation...",
                "fix_commands": [
                    "export PATH=$PATH:/usr/bin:/usr/local/bin && node -v 2>/dev/null || echo 'Node not in PATH'",
                    "which node || echo 'Node not installed'",
                ],
                "retry_original_step": True,
                "requires_delay_after_fix": False,
            },
            ErrorType.PACKAGE_NOT_FOUND: {
                "description": "Package not found. Updating package lists and retrying...",
                "fix_commands": [
                    "sudo apt update",
                ],
                "retry_original_step": True,
                "requires_delay_after_fix": True,
            },
            ErrorType.UNKNOWN: {
                "description": "Unknown error detected. Waiting and retrying...",
                "fix_commands": [
                    "sleep 5",
                ],
                "retry_original_step": True,
                "requires_delay_after_fix": False,
            },
        }

        return fix_map.get(error_type)