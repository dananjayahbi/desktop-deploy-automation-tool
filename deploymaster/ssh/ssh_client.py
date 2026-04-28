"""SSH connection lifecycle (connect, disconnect, execute)."""

import time
import socket
import paramiko
from typing import Optional, Callable
from core.session import Credentials
from core.result import StepResult
from .key_converter import KeyConverter, PPKConversionError


class SSHAuthError(Exception):
    """Raised when SSH authentication fails."""
    pass


class SSHHostUnreachableError(Exception):
    """Raised when the SSH host is unreachable."""
    pass


class SSHKeyError(Exception):
    """Raised when there is a problem with the SSH key."""
    pass


class SSHClient:
    """Manages SSH connection lifecycle and command execution."""

    def __init__(self):
        self.client: Optional[paramiko.SSHClient] = None
        self.transport: Optional[paramiko.Transport] = None
        self._connected = False
        self._sudo_password: Optional[str] = None

    def connect(self, credentials: Credentials) -> None:
        """
        Establish SSH connection with the given credentials.
        Raises SSHAuthError, SSHHostUnreachableError, or SSHKeyError on failure.
        """
        self._sudo_password = credentials.password if credentials.password else None

        try:
            # Resolve hostname
            try:
                socket.gethostbyname(credentials.host)
            except socket.gaierror:
                raise SSHHostUnreachableError(
                    f"Cannot resolve hostname: {credentials.host}"
                )

            # Convert PPK key
            try:
                pkey = KeyConverter.convert(credentials.ppk_path, credentials.passphrase)
            except PPKConversionError as e:
                raise SSHKeyError(str(e))

            # Create SSH client
            self.client = paramiko.SSHClient()
            self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

            # Connect
            try:
                self.client.connect(
                    hostname=credentials.host,
                    port=credentials.port,
                    username=credentials.username,
                    pkey=pkey,
                    look_for_keys=False,
                    allow_agent=False,
                    timeout=15,
                    banner_timeout=30,
                )
            except paramiko.AuthenticationException as e:
                raise SSHAuthError(f"Authentication failed: {str(e)}")
            except socket.timeout:
                raise SSHHostUnreachableError(
                    f"Connection timed out: {credentials.host}:{credentials.port}"
                )
            except socket.error as e:
                raise SSHHostUnreachableError(
                    f"Cannot connect to {credentials.host}:{credentials.port} - {str(e)}"
                )

            # Get transport
            self.transport = self.client.get_transport()
            if self.transport:
                self.transport.set_keepalive(30)
            self._connected = True

        except (SSHAuthError, SSHHostUnreachableError, SSHKeyError):
            raise
        except Exception as e:
            raise SSHHostUnreachableError(f"Connection failed: {str(e)}")

    def execute(
        self,
        command: str,
        timeout: int = 120,
        output_callback: Optional[Callable[[str], None]] = None,
    ) -> StepResult:
        """
        Execute a command on the remote server and return the result.
        Output is streamed via output_callback if provided.
        """
        result = StepResult()
        start_time = time.time()

        if not self.client or not self._connected:
            raise RuntimeError("SSH client is not connected")

        # Wrap with sudo if password is provided and command starts with sudo
        exec_command = command
        if self._sudo_password and command.startswith("sudo"):
            exec_command = f"echo '{self._sudo_password}' | sudo -S {command[5:]}"

        try:
            stdin, stdout, stderr = self.client.exec_command(
                exec_command,
                timeout=timeout,
                get_pty=True,
            )

            # Read stdout
            stdout_chunks = []
            for line in iter(stdout.readline, ""):
                stdout_chunks.append(line)
                if output_callback:
                    output_callback(line)

            # Read stderr
            stderr_chunks = []
            for line in iter(stderr.readline, ""):
                stderr_chunks.append(line)
                if output_callback:
                    output_callback(line)

            # Wait for exit status
            exit_status = stdout.channel.recv_exit_status()

            result.stdout = "".join(stdout_chunks)
            result.stderr = "".join(stderr_chunks)
            result.exit_code = exit_status
            result.duration_seconds = time.time() - start_time

        except paramiko.SSHException as e:
            result.stderr = str(e)
            result.exit_code = -1
        except socket.timeout:
            result.timed_out = True
            result.stderr = "Command timed out"
            result.exit_code = -1
        except Exception as e:
            result.stderr = str(e)
            result.exit_code = -1

        result.duration_seconds = time.time() - start_time
        return result

    def test_connection(self, credentials: Credentials) -> tuple:
        """
        Test SSH connection by executing 'echo ping'.
        Returns (success: bool, message: str).
        """
        try:
            self.connect(credentials)
            result = self.execute("echo ping", timeout=10)
            self.disconnect()
            if "ping" in result.stdout:
                return True, "Connection successful"
            return False, f"Unexpected response: {result.stdout[:100]}"
        except SSHAuthError as e:
            return False, str(e)
        except SSHHostUnreachableError as e:
            return False, str(e)
        except SSHKeyError as e:
            return False, str(e)
        except Exception as e:
            return False, str(e)

    def disconnect(self) -> None:
        """Close the SSH connection cleanly."""
        self._connected = False
        try:
            if self.transport:
                self.transport.close()
        except Exception:
            pass
        try:
            if self.client:
                self.client.close()
        except Exception:
            pass
        self.client = None
        self.transport = None
        self._sudo_password = None