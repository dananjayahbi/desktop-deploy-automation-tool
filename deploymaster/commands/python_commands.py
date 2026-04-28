"""Python, pip, venv, and Gunicorn commands."""

from .base_command import command, CommandMeta


@command(CommandMeta(
    name="create_venv",
    description="Create Python virtual environment",
    category="python",
    scenarios=["django_fresh"],
))
def create_venv(config):
    return f"cd /home/ubuntu/{config.folder_name} && python3 -m venv venv"


@command(CommandMeta(
    name="install_wheel_gunicorn",
    description="Install wheel and gunicorn in virtual environment",
    category="python",
    scenarios=["django_fresh"],
))
def install_wheel_gunicorn(config):
    return (
        f"cd /home/ubuntu/{config.folder_name} && "
        "source venv/bin/activate && pip install wheel gunicorn"
    )


@command(CommandMeta(
    name="install_requirements",
    description="Install Python requirements from requirements.txt",
    category="python",
    scenarios=["django_fresh", "django_update"],
))
def install_requirements(config):
    return (
        f"cd /home/ubuntu/{config.folder_name} && "
        "source venv/bin/activate && pip install -r requirements.txt"
    )


@command(CommandMeta(
    name="django_makemigrations",
    description="Run Django makemigrations",
    category="python",
    scenarios=["django_fresh", "django_update"],
))
def django_makemigrations(config):
    return (
        f"cd /home/ubuntu/{config.folder_name} && "
        "source venv/bin/activate && python manage.py makemigrations"
    )


@command(CommandMeta(
    name="django_migrate",
    description="Run Django migrate",
    category="python",
    scenarios=["django_fresh", "django_update"],
))
def django_migrate(config):
    return (
        f"cd /home/ubuntu/{config.folder_name} && "
        "source venv/bin/activate && python manage.py migrate"
    )


@command(CommandMeta(
    name="django_collectstatic",
    description="Run Django collectstatic",
    category="python",
    scenarios=["django_fresh"],
))
def django_collectstatic(config):
    return (
        f"cd /home/ubuntu/{config.folder_name} && "
        "source venv/bin/activate && python manage.py collectstatic --noinput"
    )


# Gunicorn systemd socket unit template
GUNICORN_SOCKET_TEMPLATE = """[Unit]
Description=gunicorn socket

[Socket]
ListenStream=/run/gunicorn.sock

[Install]
WantedBy=sockets.target
"""

# Gunicorn systemd service unit template
GUNICORN_SERVICE_TEMPLATE = """[Unit]
Description=gunicorn daemon
Requires=gunicorn.socket
After=network.target

[Service]
User=ubuntu
Group=www-data
WorkingDirectory=/home/ubuntu/{app_folder}
ExecStart=/home/ubuntu/{app_folder}/venv/bin/gunicorn \\
    --access-logfile - \\
    --workers {workers} \\
    --bind unix:/run/gunicorn.sock \\
    {wsgi_module}

[Install]
WantedBy=multi-user.target
"""


@command(CommandMeta(
    name="write_gunicorn_socket",
    description="Write Gunicorn socket systemd unit file",
    category="python",
    scenarios=["django_fresh"],
))
def write_gunicorn_socket(config):
    """Returns the Gunicorn socket unit content (written via SFTP)."""
    return GUNICORN_SOCKET_TEMPLATE


@command(CommandMeta(
    name="write_gunicorn_service",
    description="Write Gunicorn service systemd unit file",
    category="python",
    scenarios=["django_fresh"],
))
def write_gunicorn_service(config):
    """Returns the Gunicorn service unit content (written via SFTP)."""
    return GUNICORN_SERVICE_TEMPLATE.format(
        app_folder=config.folder_name,
        workers=config.gunicorn_workers,
        wsgi_module=config.wsgi_module,
    )


@command(CommandMeta(
    name="start_gunicorn_socket",
    description="Start Gunicorn socket",
    category="python",
    scenarios=["django_fresh"],
))
def start_gunicorn_socket(config):
    return "sudo systemctl start gunicorn.socket"


@command(CommandMeta(
    name="enable_gunicorn_socket",
    description="Enable Gunicorn socket on boot",
    category="python",
    scenarios=["django_fresh"],
))
def enable_gunicorn_socket(config):
    return "sudo systemctl enable gunicorn.socket"


@command(CommandMeta(
    name="check_gunicorn_socket",
    description="Check Gunicorn socket status",
    category="python",
    scenarios=["django_fresh"],
))
def check_gunicorn_socket(config):
    return "sudo systemctl status gunicorn.socket"


@command(CommandMeta(
    name="verify_gunicorn_socket_file",
    description="Verify Gunicorn socket file exists",
    category="python",
    scenarios=["django_fresh"],
))
def verify_gunicorn_socket_file(config):
    return "file /run/gunicorn.sock"


@command(CommandMeta(
    name="restart_gunicorn_socket",
    description="Restart Gunicorn socket",
    category="python",
    scenarios=["django_update"],
))
def restart_gunicorn_socket(config):
    return "sudo systemctl restart gunicorn.socket"


@command(CommandMeta(
    name="restart_gunicorn_service",
    description="Restart Gunicorn service",
    category="python",
    scenarios=["django_update"],
))
def restart_gunicorn_service(config):
    return "sudo systemctl restart gunicorn"


@command(CommandMeta(
    name="stop_gunicorn",
    description="Stop Gunicorn service",
    category="python",
    scenarios=["django_update"],
))
def stop_gunicorn(config):
    return "sudo systemctl stop gunicorn"