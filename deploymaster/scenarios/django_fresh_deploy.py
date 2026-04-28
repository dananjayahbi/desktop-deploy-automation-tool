"""SCENARIO-02: Full Django provisioning pipeline."""

from typing import List
from core.session import AppConfig
from core.result import Step
from .base_scenario import BaseScenario


class DjangoFreshDeploy(BaseScenario):
    """Fresh Django deployment - full server provisioning from scratch."""

    def __init__(self):
        self._id = "django_fresh"
        self._name = "Fresh Django Deploy"

    def get_step_list(self, config: AppConfig) -> List[Step]:
        folder = config.folder_name
        server_name = config.server_ip or folder

        return [
            # 1 - System Update
            self._make_step("sys_update", "System Update",
                            "sudo apt update", timeout=120),

            # 2 - System Upgrade
            self._make_step("sys_upgrade", "System Upgrade",
                            "sudo apt upgrade -y", timeout=300),

            # 3 - Install Python & Dev Tools
            self._make_step("install_python_dev", "Install Python & Dev Tools",
                            "sudo apt install python3-pip python3-dev python3-venv libpq-dev -y",
                            timeout=180),

            # 4 - Create App Directory
            self._make_step("create_app_dir", "Create App Directory",
                            f"mkdir -p /home/ubuntu/{folder}", retry_allowed=False),

            # 5 - Upload Application Archive
            self._make_step("upload_archive", "Upload Application Archive",
                            f"Upload {config.tar_gz_local_path} to /home/ubuntu/{folder}/archive.tar.gz",
                            retry_allowed=True, max_retries=3),

            # 6 - Extract Archive
            self._make_step("extract_archive", "Extract Archive",
                            f"cd /home/ubuntu/{folder} && tar -xzvf /home/ubuntu/{folder}/archive.tar.gz",
                            timeout=60),

            # 7 - Delete Archive
            self._make_step("delete_archive", "Delete Archive",
                            f"rm /home/ubuntu/{folder}/archive.tar.gz", retry_allowed=False),

            # 8 - Create Virtual Environment
            self._make_step("create_venv", "Create Virtual Environment",
                            f"cd /home/ubuntu/{folder} && python3 -m venv venv",
                            timeout=60),

            # 9 - Activate Venv & Install Wheel/Gunicorn
            self._make_step("install_wheel_gunicorn", "Install Wheel & Gunicorn",
                            f"cd /home/ubuntu/{folder} && source venv/bin/activate && pip install wheel gunicorn",
                            timeout=120),

            # 10 - Install Requirements
            self._make_step("install_requirements", "Install Requirements",
                            f"cd /home/ubuntu/{folder} && source venv/bin/activate && pip install -r requirements.txt",
                            timeout=300),

            # 11 - Run Makemigrations
            self._make_step("django_makemigrations", "Run Makemigrations",
                            f"cd /home/ubuntu/{folder} && source venv/bin/activate && python manage.py makemigrations",
                            timeout=60),

            # 12 - Run Migrate
            self._make_step("django_migrate", "Run Migrate",
                            f"cd /home/ubuntu/{folder} && source venv/bin/activate && python manage.py migrate",
                            timeout=120),

            # 13 - Set Ownership
            self._make_step("set_ownership", "Set Ownership",
                            f"sudo chown -R ubuntu:www-data /home/ubuntu/{folder}"),

            # 14 - Set Permissions
            self._make_step("set_permissions", "Set Permissions",
                            f"sudo chmod -R 755 /home/ubuntu/{folder}"),

            # 15 - Write Gunicorn Socket Unit
            self._make_step("write_gunicorn_socket", "Write Gunicorn Socket Unit",
                            "Write gunicorn.socket systemd file",
                            retry_allowed=False),

            # 16 - Write Gunicorn Service Unit
            self._make_step("write_gunicorn_service", "Write Gunicorn Service Unit",
                            "Write gunicorn.service systemd file",
                            retry_allowed=False),

            # 17 - Daemon Reload
            self._make_step("daemon_reload", "Daemon Reload",
                            "sudo systemctl daemon-reload", retry_allowed=False),

            # 18 - Start Gunicorn Socket
            self._make_step("start_gunicorn_socket", "Start Gunicorn Socket",
                            "sudo systemctl start gunicorn.socket",
                            timeout=30),

            # 19 - Enable Gunicorn Socket
            self._make_step("enable_gunicorn_socket", "Enable Gunicorn Socket",
                            "sudo systemctl enable gunicorn.socket", retry_allowed=False),

            # 20 - Check Socket Status
            self._make_step("check_gunicorn_socket", "Check Socket Status",
                            "sudo systemctl status gunicorn.socket",
                            success_keywords=["active"], retry_allowed=False),

            # 21 - Verify Socket File
            self._make_step("verify_socket_file", "Verify Socket File",
                            "file /run/gunicorn.sock",
                            success_keywords=["socket"], retry_allowed=False),

            # 22 - Install Nginx
            self._make_step("install_nginx", "Install Nginx",
                            "sudo apt install nginx -y", timeout=120),

            # 23 - Write Nginx Config
            self._make_step("write_nginx_config", "Write Nginx Config",
                            f"Write Nginx config for {server_name}",
                            retry_allowed=False),

            # 24 - Enable Nginx Site
            self._make_step("enable_nginx_site", "Enable Nginx Site",
                            f"sudo ln -s /etc/nginx/sites-available/{folder} /etc/nginx/sites-enabled/{folder}"),

            # 25 - Remove Default Site
            self._make_step("remove_default_site", "Remove Default Site",
                            "sudo rm /etc/nginx/sites-enabled/default", retry_allowed=False),

            # 26 - Test Nginx Config
            self._make_step("test_nginx", "Test Nginx Config",
                            "sudo nginx -t",
                            retry_allowed=False, max_retries=0),

            # 27 - Restart Nginx
            self._make_step("restart_nginx", "Restart Nginx",
                            "sudo systemctl restart nginx"),

            # 28 - Install UFW
            self._make_step("install_ufw", "Install UFW",
                            "sudo apt install ufw -y", timeout=120),

            # 29 - Allow OpenSSH
            self._make_step("ufw_openssh", "Allow OpenSSH",
                            "sudo ufw allow 'OpenSSH'", retry_allowed=False),

            # 30 - Allow Nginx Full
            self._make_step("ufw_nginx_full", "Allow Nginx Full",
                            "sudo ufw allow 'Nginx Full'", retry_allowed=False),

            # 31 - Enable Firewall
            self._make_step("ufw_enable", "Enable Firewall",
                            "sudo ufw --force enable", timeout=30),
        ]