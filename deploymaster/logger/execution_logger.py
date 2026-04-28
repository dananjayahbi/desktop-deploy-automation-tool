"""Per-deployment log file writer."""

import os
from datetime import datetime
from typing import List
from core.session import DeploymentSession
from core.result import StepStatus


class ExecutionLogger:
    """Writes a structured log file for each deployment run."""

    def __init__(self, log_dir: str = None):
        if log_dir is None:
            log_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "logs",
            )
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)

    def write_log(self, session: DeploymentSession) -> str:
        """
        Write a deployment execution log file.
        Returns the path to the created log file.
        """
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        safe_name = session.app_config.folder_name or "unknown"
        scenario_short = session.scenario_id or "deploy"
        filename = f"{timestamp}_{safe_name}_{scenario_short}.log"
        filepath = os.path.join(self.log_dir, filename)

        lines = []
        lines.append("=" * 80)
        lines.append("  DEPLOYMASTER EXECUTION LOG")
        lines.append("=" * 80)
        lines.append("")

        # Header
        lines.append(f"Scenario:       {session.scenario_name} ({session.scenario_id})")
        lines.append(f"Server:         {session.credentials.host}:{session.credentials.port}")
        lines.append(f"Username:       {session.credentials.username}")
        lines.append(f"App Folder:     {session.app_config.folder_name}")
        lines.append(f"App Name:       {session.app_config.app_name}")
        lines.append(f"Start Time:     {session.start_time}")
        lines.append(f"End Time:       {session.end_time}")
        lines.append(f"Total Duration: {session.elapsed_seconds:.1f}s")
        lines.append(f"Final Status:   {session.status.value.upper()}")
        lines.append("")

        # Per-step blocks
        lines.append("-" * 80)
        lines.append("  STEP EXECUTION DETAILS")
        lines.append("-" * 80)
        lines.append("")

        for i, step in enumerate(session.steps):
            lines.append(f"  Step {i + 1}: {step.name} ({step.step_id})")
            lines.append(f"  Status: {step.status.value.upper()}")
            lines.append(f"  Command: {step.command}")
            lines.append("")

            if step.result:
                if step.result.stdout:
                    lines.append("  --- STDOUT ---")
                    for line in step.result.stdout.splitlines():
                        lines.append(f"  {line}")
                    lines.append("  --- END STDOUT ---")
                    lines.append("")

                if step.result.stderr:
                    lines.append("  --- STDERR ---")
                    for line in step.result.stderr.splitlines():
                        lines.append(f"  {line}")
                    lines.append("  --- END STDERR ---")
                    lines.append("")

                lines.append(f"  Exit Code: {step.result.exit_code}")
                lines.append(f"  Duration: {step.result.duration_seconds:.1f}s")
                if step.result.timed_out:
                    lines.append("  TIMED OUT")
                if step.result.error_type:
                    lines.append(f"  Error Type: {step.result.error_type.value}")

            if step.troubleshoot_actions:
                lines.append("  Troubleshoot Actions:")
                for action in step.troubleshoot_actions:
                    lines.append(f"    - {action}")

            lines.append("")
            lines.append("-" * 40)
            lines.append("")

        # Footer
        lines.append("=" * 80)
        lines.append("  END OF EXECUTION LOG")
        lines.append("=" * 80)

        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))
        except IOError as e:
            raise IOError(f"Failed to write execution log: {str(e)}")

        return filepath

    def get_log_files(self) -> List[str]:
        """Return list of all execution log files sorted by modification time (newest first)."""
        try:
            files = [
                os.path.join(self.log_dir, f)
                for f in os.listdir(self.log_dir)
                if f.endswith(".log") and f != "app.log"
            ]
            files.sort(key=os.path.getmtime, reverse=True)
            return files
        except OSError:
            return []

    def read_log(self, filepath: str) -> str:
        """Read and return the contents of a log file."""
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return f.read()
        except IOError as e:
            return f"Error reading log file: {str(e)}"