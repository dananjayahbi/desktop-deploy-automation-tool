"""SCENARIO-03: NextJS App Update pipeline."""

from typing import List
from core.session import AppConfig
from core.result import Step
from .base_scenario import BaseScenario


class NextJSUpdate(BaseScenario):
    """NextJS application update - stop PM2, replace files, restart."""

    def __init__(self):
        self._id = "nextjs_update"
        self._name = "NextJS App Update"

    def get_step_list(self, config: AppConfig) -> List[Step]:
        folder = config.folder_name
        pm2_name = config.pm2_name or config.app_name or folder

        return [
            # 1 - Stop PM2 Process
            self._make_step("pm2_stop", "Stop PM2 Process",
                            f"pm2 stop {pm2_name}",
                            failure_keywords=["not found"]),

            # 2 - Clear App Directory
            self._make_step("clear_app_dir", "Clear App Directory",
                            f"rm -rf /home/ubuntu/{folder}/{{*,.*}}",
                            timeout=30),

            # 3 - Upload New Archive
            self._make_step("upload_archive", "Upload New Archive",
                            f"Upload {config.tar_gz_local_path} to /home/ubuntu/{folder}/archive.tar.gz",
                            retry_allowed=True, max_retries=3),

            # 4 - Extract New Archive
            self._make_step("extract_archive", "Extract New Archive",
                            f"cd /home/ubuntu/{folder} && tar -xzvf /home/ubuntu/{folder}/archive.tar.gz",
                            timeout=60),

            # 5 - Delete Archive
            self._make_step("delete_archive", "Delete Archive",
                            f"rm /home/ubuntu/{folder}/archive.tar.gz", retry_allowed=False),

            # 6 - Install Dependencies
            self._make_step("yarn_install", "Install Dependencies",
                            f"cd /home/ubuntu/{folder} && yarn install",
                            timeout=300),

            # 7 - Start PM2 Process
            self._make_step("pm2_start", "Start PM2 Process",
                            f"cd /home/ubuntu/{folder} && pm2 start npm --name {pm2_name} -- start",
                            timeout=60),

            # 8 - Restart Nginx
            self._make_step("restart_nginx", "Restart Nginx",
                            "sudo systemctl restart nginx"),
        ]