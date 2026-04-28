"""System-level commands: apt update, upgrade, install, service management."""

from .base_command import command, CommandMeta


@command(CommandMeta(
    name="apt_update",
    description="Update package lists",
    category="system",
    scenarios=["nextjs_fresh", "django_fresh", "nextjs_update", "django_update"],
))
def apt_update(config):
    return "sudo apt update"


@command(CommandMeta(
    name="apt_upgrade",
    description="Upgrade all packages",
    category="system",
    scenarios=["nextjs_fresh", "django_fresh"],
))
def apt_upgrade(config):
    return "sudo apt upgrade -y"


@command(CommandMeta(
    name="apt_install",
    description="Install packages via apt",
    category="system",
    scenarios=["nextjs_fresh", "django_fresh", "nextjs_update", "django_update"],
))
def apt_install(config):
    return "sudo apt install -y"


@command(CommandMeta(
    name="install_nginx",
    description="Install Nginx web server",
    category="system",
    scenarios=["nextjs_fresh", "django_fresh"],
))
def install_nginx(config):
    return "sudo apt install nginx -y"


@command(CommandMeta(
    name="start_nginx",
    description="Start Nginx service",
    category="system",
    scenarios=["nextjs_fresh", "django_fresh"],
))
def start_nginx(config):
    return "sudo systemctl start nginx"


@command(CommandMeta(
    name="enable_nginx",
    description="Enable Nginx to start on boot",
    category="system",
    scenarios=["nextjs_fresh", "django_fresh"],
))
def enable_nginx(config):
    return "sudo systemctl enable nginx"


@command(CommandMeta(
    name="restart_nginx",
    description="Restart Nginx service",
    category="system",
    scenarios=["nextjs_fresh", "django_fresh", "nextjs_update", "django_update"],
))
def restart_nginx(config):
    return "sudo systemctl restart nginx"


@command(CommandMeta(
    name="daemon_reload",
    description="Reload systemd daemon",
    category="system",
    scenarios=["django_fresh", "django_update"],
))
def daemon_reload(config):
    return "sudo systemctl daemon-reload"


@command(CommandMeta(
    name="install_curl",
    description="Install curl",
    category="system",
    scenarios=["nextjs_fresh"],
))
def install_curl(config):
    return "sudo apt install curl -y"


@command(CommandMeta(
    name="install_python_dev",
    description="Install Python development tools",
    category="system",
    scenarios=["django_fresh"],
))
def install_python_dev(config):
    return "sudo apt install python3-pip python3-dev python3-venv libpq-dev -y"


@command(CommandMeta(
    name="install_ufw",
    description="Install UFW firewall",
    category="system",
    scenarios=["django_fresh"],
))
def install_ufw(config):
    return "sudo apt install ufw -y"