"""SCENARIO-04: Django App Update pipeline."""

from typing import List
from core.session import AppConfig
from core.result import Step
from .base_scenario import BaseScenario


class DjangoUpdate(BaseScenario):
    """Django application update - stop Gunicorn, replace files, migrate, restart."""

    def __init__(self):
        self._id = "django_update"
        self._name = "Django App Update"

    def get_step_list(self, config: AppConfig) -> List[Step]:
        folder = config.folder_name

        return [
            # 1 - Stop Gunicorn Service
            self._make_step("stop_gunicorn", "Stop Gunicorn Service",
                            "sudo systemctl stop gunicorn",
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

            # 6 - Activate Venv & Install Requirements
            self._make_step("install_requirements", "Install Requirements",
                            f"cd /home/ubuntu/{folder} && source venv/bin/activate && pip install -r requirements.txt",
                            timeout=300),

            # 7 - Run Makemigrations
            self._make_step("django_makemigrations", "Run Makemigrations",
                            f"cd /home/ubuntu/{folder} && source venv/bin/activate && python manage.py makemigrations",
                            timeout=60),

            # 8 - Run Migrate
            self._make_step("django_migrate", "Run Migrate",
                            f"cd /home/ubuntu/{folder} && source venv/bin/activate && python manage.py migrate",
                            timeout=120),

            # 9 - Daemon Reload
            self._make_step("daemon_reload", "Daemon Reload",
                            "sudo systemctl daemon-reload", retry_allowed=False),

            # 10 - Restart Gunicorn Socket
            self._make_step("restart_gunicorn_socket", "Restart Gunicorn Socket",
                            "sudo systemctl restart gunicorn.socket"),

            # 11 - Restart Gunicorn Service
            self._make_step("restart_gunicorn_service", "Restart Gunicorn Service",
                            "sudo systemctl restart gunicorn"),

            # 12 - Restart Nginx
            self._make_step("restart_nginx", "Restart Nginx",
                            "sudo systemctl restart nginx"),
        ]