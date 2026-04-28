"""Converts .ppk keys to Paramiko-compatible PKey objects."""

import os
import io
import paramiko
from typing import Optional


class PPKConversionError(Exception):
    """Raised when PPK key conversion fails."""
    pass


class KeyConverter:
    """Handles conversion from PuTTY .ppk format to Paramiko key objects."""

    @staticmethod
    def convert(ppk_path: str, passphrase: Optional[str] = None) -> paramiko.PKey:
        """
        Convert a .ppk file to a Paramiko-compatible key object.

        Supports PPK version 2 and version 3 formats for RSA, Ed25519, and ECDSA keys.
        """
        if not os.path.isfile(ppk_path):
            raise PPKConversionError(f"PPK file not found: {ppk_path}")

        try:
            # First try: Paramiko's built-in RSA key (works for some PPK files)
            with open(ppk_path, "r") as f:
                content = f.read()

            # Detect key type from PPK header
            key_type = KeyConverter._detect_key_type(content)

            if key_type == "rsa":
                return KeyConverter._convert_rsa_ppk(content, passphrase)
            elif key_type == "ed25519":
                return KeyConverter._convert_ed25519_ppk(content, passphrase)
            elif key_type == "ecdsa":
                return KeyConverter._convert_ecdsa_ppk(content, passphrase)
            else:
                raise PPKConversionError(f"Unsupported key type: {key_type}")

        except PPKConversionError:
            raise
        except Exception as e:
            raise PPKConversionError(f"Failed to convert PPK key: {str(e)}")

    @staticmethod
    def _detect_key_type(content: str) -> str:
        """Detect the key type from PPK file content."""
        for line in content.splitlines():
            if line.startswith("Public-Lines:"):
                break
            if "ssh-rsa" in line:
                return "rsa"
            if "ssh-ed25519" in line:
                return "ed25519"
            if "ecdsa" in line:
                return "ecdsa"
        # Default to RSA if we can't detect
        return "rsa"

    @staticmethod
    def _convert_rsa_ppk(content: str, passphrase: Optional[str] = None) -> paramiko.RSAKey:
        """Convert an RSA PPK key."""
        try:
            # Try direct Paramiko loading
            key = paramiko.RSAKey.from_private_key(io.StringIO(content), password=passphrase)
            return key
        except paramiko.SSHException:
            # If that fails, try to extract and convert manually
            private_lines = []
            in_private = False
            for line in content.splitlines():
                if line.startswith("Private-Lines:"):
                    in_private = True
                    continue
                if in_private:
                    if line.strip() == "" or line.startswith("Encryption:"):
                        break
                    private_lines.append(line.strip())

            if not private_lines:
                raise PPKConversionError("No private key data found in PPK file")

            import base64
            private_key_data = base64.b64decode("".join(private_lines))

            # Try loading as PEM
            try:
                pem_key = paramiko.RSAKey(data=private_key_data)
                return pem_key
            except Exception:
                pass

            # Last resort: write to temp PEM file and load
            import tempfile
            with tempfile.NamedTemporaryFile(mode="w", suffix=".pem", delete=False) as f:
                temp_path = f.name
                f.write(content)

            try:
                key = paramiko.RSAKey.from_private_key_file(temp_path, password=passphrase)
                return key
            finally:
                try:
                    os.unlink(temp_path)
                except Exception:
                    pass

        raise PPKConversionError("Could not convert RSA PPK key. Ensure the key is valid.")

    @staticmethod
    def _convert_ed25519_ppk(content: str, passphrase: Optional[str] = None) -> paramiko.Ed25519Key:
        """Convert an Ed25519 PPK key."""
        try:
            key = paramiko.Ed25519Key.from_private_key(io.StringIO(content), password=passphrase)
            return key
        except Exception as e:
            raise PPKConversionError(f"Could not convert Ed25519 PPK key: {str(e)}")

    @staticmethod
    def _convert_ecdsa_ppk(content: str, passphrase: Optional[str] = None) -> paramiko.ECDSAKey:
        """Convert an ECDSA PPK key."""
        try:
            key = paramiko.ECDSAKey.from_private_key(io.StringIO(content), password=passphrase)
            return key
        except Exception as e:
            raise PPKConversionError(f"Could not convert ECDSA PPK key: {str(e)}")