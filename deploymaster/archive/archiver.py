"""Creates .tar.gz archives from local directories with exclusion support."""

import os
import tarfile
import fnmatch
import threading
from typing import Callable, Optional, List
from .exclusion_profiles import ExclusionProfile


class ArchiverError(Exception):
    """Raised when archiving fails."""
    pass


class Archiver:
    """Creates .tar.gz archives with configurable exclusion rules."""

    def __init__(self):
        self._thread: Optional[threading.Thread] = None
        self._cancel_flag = threading.Event()

    def create_archive(
        self,
        source_dir: str,
        output_path: str,
        exclusion_profile: Optional[ExclusionProfile] = None,
        custom_exclusions: Optional[List[str]] = None,
        progress_callback: Optional[Callable[[int, int], None]] = None,
    ) -> str:
        """
        Create a .tar.gz archive from source_dir.

        Args:
            source_dir: Absolute path to the directory to archive
            output_path: Absolute path where the .tar.gz should be saved
            exclusion_profile: Predefined exclusion profile
            custom_exclusions: Additional custom exclusion patterns
            progress_callback: Called with (files_processed, total_files)

        Returns:
            The path to the created archive

        Raises:
            ArchiverError: If archiving fails
        """
        if not os.path.isdir(source_dir):
            raise ArchiverError(f"Source directory not found: {source_dir}")

        # Ensure output directory exists
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        # Collect exclusion patterns
        exclusion_patterns = []
        if exclusion_profile:
            exclusion_patterns.extend(exclusion_profile.patterns)
        if custom_exclusions:
            exclusion_patterns.extend(custom_exclusions)

        # Collect all files
        all_files = []
        for root, dirs, files in os.walk(source_dir):
            # Skip excluded directories
            rel_root = os.path.relpath(root, source_dir)
            if rel_root == ".":
                rel_root = ""

            dirs[:] = [
                d for d in dirs
                if not self._is_excluded(os.path.join(rel_root, d) + "/", exclusion_patterns)
            ]

            for file in files:
                rel_path = os.path.join(rel_root, file) if rel_root else file
                if not self._is_excluded(rel_path, exclusion_patterns):
                    all_files.append(os.path.join(root, file))

        if not all_files:
            raise ArchiverError("No files to archive after applying exclusion rules")

        total_files = len(all_files)

        # Create archive
        try:
            with tarfile.open(output_path, "w:gz") as tar:
                for idx, file_path in enumerate(all_files):
                    if self._cancel_flag.is_set():
                        raise ArchiverError("Archive creation was cancelled")

                    arcname = os.path.relpath(file_path, source_dir)
                    tar.add(file_path, arcname=arcname)

                    if progress_callback:
                        progress_callback(idx + 1, total_files)

        except (tarfile.TarError, IOError, OSError) as e:
            raise ArchiverError(f"Failed to create archive: {str(e)}")

        if not os.path.isfile(output_path):
            raise ArchiverError(f"Archive was not created at: {output_path}")

        return output_path

    def create_archive_async(
        self,
        source_dir: str,
        output_path: str,
        exclusion_profile: Optional[ExclusionProfile] = None,
        custom_exclusions: Optional[List[str]] = None,
        progress_callback: Optional[Callable[[int, int], None]] = None,
        completion_callback: Optional[Callable[[str, Optional[str]], None]] = None,
    ) -> None:
        """Create archive in a background thread."""
        self._cancel_flag.clear()

        def _run():
            try:
                result = self.create_archive(
                    source_dir=source_dir,
                    output_path=output_path,
                    exclusion_profile=exclusion_profile,
                    custom_exclusions=custom_exclusions,
                    progress_callback=progress_callback,
                )
                if completion_callback:
                    completion_callback(result, None)
            except ArchiverError as e:
                if completion_callback:
                    completion_callback("", str(e))

        self._thread = threading.Thread(target=_run, daemon=True)
        self._thread.start()

    def cancel(self) -> None:
        """Cancel an ongoing archive creation."""
        self._cancel_flag.set()

    def estimate_size(
        self,
        source_dir: str,
        exclusion_profile: Optional[ExclusionProfile] = None,
        custom_exclusions: Optional[List[str]] = None,
    ) -> int:
        """Estimate the total size of files to be archived (in bytes)."""
        if not os.path.isdir(source_dir):
            return 0

        exclusion_patterns = []
        if exclusion_profile:
            exclusion_patterns.extend(exclusion_profile.patterns)
        if custom_exclusions:
            exclusion_patterns.extend(custom_exclusions)

        total_size = 0
        for root, dirs, files in os.walk(source_dir):
            rel_root = os.path.relpath(root, source_dir)
            if rel_root == ".":
                rel_root = ""

            dirs[:] = [
                d for d in dirs
                if not self._is_excluded(os.path.join(rel_root, d) + "/", exclusion_patterns)
            ]

            for file in files:
                rel_path = os.path.join(rel_root, file) if rel_root else file
                if not self._is_excluded(rel_path, exclusion_patterns):
                    try:
                        total_size += os.path.getsize(os.path.join(root, file))
                    except OSError:
                        pass

        return total_size

    @staticmethod
    def _is_excluded(path: str, patterns: List[str]) -> bool:
        """Check if a path matches any exclusion pattern."""
        for pattern in patterns:
            if fnmatch.fnmatch(path, pattern):
                return True
            # Check if any parent directory matches
            parts = path.replace("\\", "/").split("/")
            for i in range(len(parts)):
                partial = "/".join(parts[:i + 1])
                if fnmatch.fnmatch(partial, pattern):
                    return True
        return False