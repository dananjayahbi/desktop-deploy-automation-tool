"""File upload and download via SFTP."""

import os
import paramiko
from typing import Optional, Callable


class SFTPError(Exception):
    """Raised when an SFTP operation fails."""
    pass


class SFTPClient:
    """Manages SFTP file transfers over an existing SSH transport."""

    def __init__(self):
        self.client: Optional[paramiko.SFTPClient] = None
        self.transport: Optional[paramiko.Transport] = None

    def set_transport(self, transport: paramiko.Transport) -> None:
        """Set the SSH transport to use for SFTP (shares the connection)."""
        self.transport = transport
        try:
            self.client = paramiko.SFTPClient.from_transport(transport)
        except Exception as e:
            raise SFTPError(f"Failed to open SFTP session: {str(e)}")

    def upload_file(
        self,
        local_path: str,
        remote_path: str,
        progress_callback: Optional[Callable[[int, int], None]] = None,
    ) -> None:
        """
        Upload a local file to the remote server via SFTP.
        Calls progress_callback(bytes_transferred, total_bytes) periodically.
        """
        if not self.client:
            raise SFTPError("SFTP client is not initialized. Call set_transport() first.")

        if not os.path.isfile(local_path):
            raise SFTPError(f"Local file not found: {local_path}")

        try:
            # Ensure remote directory exists
            remote_dir = os.path.dirname(remote_path)
            self._ensure_remote_dir(remote_dir)

            # Upload with progress
            file_size = os.path.getsize(local_path)

            def _progress_callback(transferred, total):
                if progress_callback:
                    progress_callback(transferred, total)

            self.client.put(local_path, remote_path, callback=_progress_callback)

        except Exception as e:
            raise SFTPError(f"Upload failed: {str(e)}")

    def download_file(
        self,
        remote_path: str,
        local_path: str,
        progress_callback: Optional[Callable[[int, int], None]] = None,
    ) -> None:
        """
        Download a remote file to the local machine via SFTP.
        """
        if not self.client:
            raise SFTPError("SFTP client is not initialized.")

        try:
            # Ensure local directory exists
            local_dir = os.path.dirname(local_path)
            os.makedirs(local_dir, exist_ok=True)

            def _progress_callback(transferred, total):
                if progress_callback:
                    progress_callback(transferred, total)

            self.client.get(remote_path, local_path, callback=_progress_callback)

        except Exception as e:
            raise SFTPError(f"Download failed: {str(e)}")

    def write_file_content(self, remote_path: str, content: str) -> None:
        """
        Write a string directly to a remote file (useful for config files).
        """
        if not self.client:
            raise SFTPError("SFTP client is not initialized.")

        try:
            remote_dir = os.path.dirname(remote_path)
            self._ensure_remote_dir(remote_dir)

            with self.client.open(remote_path, "w") as f:
                f.write(content)

        except Exception as e:
            raise SFTPError(f"Failed to write remote file: {str(e)}")

    def _ensure_remote_dir(self, remote_dir: str) -> None:
        """Ensure a remote directory exists, creating it if necessary."""
        if not self.client:
            return

        try:
            self.client.stat(remote_dir)
        except FileNotFoundError:
            # Directory doesn't exist, create it
            parts = remote_dir.strip("/").split("/")
            current = ""
            for part in parts:
                current = f"{current}/{part}" if current else f"/{part}"
                try:
                    self.client.stat(current)
                except FileNotFoundError:
                    self.client.mkdir(current, mode=0o755)

    def disconnect(self) -> None:
        """Close the SFTP session."""
        try:
            if self.client:
                self.client.close()
        except Exception:
            pass
        self.client = None