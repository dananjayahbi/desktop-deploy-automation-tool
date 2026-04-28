"""SCENARIO-01: Full NextJS provisioning pipeline."""

from typing import List
from core.session import AppConfig
from core.result import Step
from .base_scenario import BaseScenario


class NextJSFreshDeploy(BaseScenario):
    """Fresh NextJS deployment - full server provisioning from scratch."""

    def __init__(self):
        self._id = "nextjs_fresh"
        self._name = "Fresh NextJS Deploy"

    def get_step_list(self, config: AppConfig) -> List[Step]:
        folder = config.folder_name
        pm2_name = config.pm2_name or config.app_name or folder
        server_name = config.server_ip or folder

        return [
            # 1 - System Update
            self._make_step("sys_update", "System Update",
                            "sudo apt update", timeout=120),

            # 2 - System Upgrade
            self._make_step("sys_upgrade", "System Upgrade",
                            "sudo apt upgrade -y", timeout=300),

            # 3 - Install Nginx
            self._make_step("install_nginx", "Install Nginx",
                            "sudo apt install nginx -y", timeout=120),

            # 4 - Start Nginx
            self._make_step("start_nginx", "Start Nginx",
                            "sudo systemctl start nginx",
                            failure_keywords=["Failed to start"]),

            # 5 - Enable Nginx
            self._make_step("enable_nginx", "Enable Nginx",
                            "sudo systemctl enable nginx", retry_allowed=False),

            # 6 - Install Curl
            self._make_step("install_curl", "Install Curl",
                            "sudo apt install curl -y", timeout=120),

            # 7 - Add NodeSource Repo
            self._make_step("add_nodesource", "Add NodeSource Repository",
                            "curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -",
                            timeout=60),

            # 8 - Install Node.js
            self._make_step("install_nodejs", "Install Node.js",
                            "sudo apt install -y nodejs", timeout=180),

            # 9 - Verify Node
            self._make_step("verify_node", "Verify Node.js",
                            "node -v",
                            success_keywords=["v"], retry_allowed=False),

            # 10 - Verify NPM
            self._make_step("verify_npm", "Verify NPM",
                            "npm -v",
                            success_keywords=[""], retry_allowed=False),

            # 11 - Install PM2
            self._make_step("install_pm2", "Install PM2",
                            "sudo npm install pm2@latest -g", timeout=120),

            # 12 - Create App Directory
            self._make_step("create_app_dir", "Create App Directory",
                            f"sudo mkdir -p /home/ubuntu/{folder}", retry_allowed=False),

            # 13 - Set Directory Ownership
            self._make_step("set_ownership", "Set Directory Ownership",
                            f"sudo chown -R ubuntu:ubuntu /home/ubuntu/{folder}"),

            # 14 - Upload Application Archive
            self._make_step("upload_archive", "Upload Application Archive",
                            f"Upload {config.tar_gz_local_path} to /home/ubuntu/{folder}/archive.tar.gz",
                            retry_allowed=True, max_retries=3),

            # 15 - Extract Archive
            self._make_step("extract_archive", "Extract Archive",
                            f"cd /home/ubuntu/{folder} && tar -xzvf /home/ubuntu/{folder}/archive.tar.gz",
                            timeout=60),

            # 16 - Delete Archive
            self._make_step("delete_archive", "Delete Archive",
                            f"rm /home/ubuntu/{folder}/archive.tar.gz", retry_allowed=False),

            # 17 - Add Yarn GPG Key
            self._make_step("add_yarn_gpg", "Add Yarn GPG Key",
                            "curl -sS https://dl.yarnpkg.com/debian/pubkey.gpg | sudo apt-key add -",
                            timeout=30),

            # 18 - Add Yarn APT Source
            self._make_step("add_yarn_source", "Add Yarn APT Source",
                            'echo "deb https://dl.yarnpkg.com/debian/ stable main | sudo tee /etc/apt/sources.list.d/yarn.list"',
                            retry_allowed=False),

            # 19 - APT Update for Yarn
            self._make_step("apt_update_yarn", "APT Update for Yarn",
                            "sudo apt update", timeout=120),

            # 20 - Install Yarn
            self._make_step("install_yarn", "Install Yarn",
                            "sudo apt install yarn -y", timeout=120),

            # 21 - Install Dependencies
            self._make_step("yarn_install", "Install Dependencies",
                            f"cd /home/ubuntu/{folder} && yarn install",
                            timeout=300),

            # 22 - Start App via PM2
            self._make_step("pm2_start", "Start App via PM2",
                            f"cd /home/ubuntu/{folder} && pm2 start npm --name {pm2_name} -- start",
                            timeout=60),

            # 23 - Check PM2 Status
            self._make_step("pm2_status", "Check PM2 Status",
                            "pm2 list", retry_allowed=False),

            # 24 - PM2 Startup Script
            self._make_step("pm2_startup", "PM2 Startup Script",
                            "pm2 startup systemd", timeout=30),

            # 25 - Save PM2 Processes
            self._make_step("pm2_save", "Save PM2 Processes",
                            "pm2 save", retry_allowed=False),

            # 26 - Write Nginx Config
            self._make_step("write_nginx_config", "Write Nginx Config",
                            f"Write Nginx config for {server_name}",
                            retry_allowed=False),

            # 27 - Enable Nginx Site
            self._make_step("enable_nginx_site", "Enable Nginx Site",
                            f"sudo ln -s /etc/nginx/sites-available/{folder} /etc/nginx/sites-enabled/{folder}"),

            # 28 - Remove Default Site
            self._make_step("remove_default_site", "Remove Default Site",
                            "sudo rm -f /etc/nginx/sites-enabled/default", retry_allowed=False),

            # 29 - Test Nginx Config
            self._make_step("test_nginx", "Test Nginx Config",
                            "sudo nginx -t",
                            retry_allowed=False, max_retries=0),

            # 30 - Restart Nginx
            self._make_step("restart_nginx", "Restart Nginx",
                            "sudo systemctl restart nginx"),

            # 31 - Allow Nginx HTTP (UFW)
            self._make_step("ufw_nginx", "Allow Nginx HTTP",
                            "sudo ufw allow 'Nginx HTTP'", retry_allowed=False),

            # 32 - Allow OpenSSH (UFW)
            self._make_step("ufw_openssh", "Allow OpenSSH",
                            "sudo ufw allow 'OpenSSH'", retry_allowed=False),

            # 33 - Enable Firewall
            self._make_step("ufw_enable", "Enable Firewall",
                            "sudo ufw --force enable", timeout=30),

            # 34 - Check Firewall Status
            self._make_step("ufw_status", "Check Firewall Status",
                            "sudo ufw status", retry_allowed=False),

            # 35 - Set Home Dir Permission
            self._make_step("set_home_perm", "Set Home Dir Permission",
                            "sudo chmod +x /home/ubuntu", retry_allowed=False),

            # 36 - Set App Dir Permission
            self._make_step("set_app_perm", "Set App Dir Permission",
                            f"sudo chmod +x /home/ubuntu/{folder}", retry_allowed=False),

            # 37 - Set .next Dir Permission
            self._make_step("set_next_perm", "Set .next Dir Permission",
                            f"sudo chmod -R 755 /home/ubuntu/{folder}/.next"),
        ]