"""SFTP upload trigger wrappers and remote path definitions."""

from .base_command import command, CommandMeta


@command(CommandMeta(
    name="get_remote_archive_path",
    description="Get the remote path for the uploaded archive",
    category="transfer",
    scenarios=["nextjs_fresh", "django_fresh", "nextjs_update", "django_update"],
))
def get_remote_archive_path(config):
    """Returns the remote path where the archive should be uploaded."""
    return f"/home/ubuntu/{config.folder_name}/archive.tar.gz"


@command(CommandMeta(
    name="get_nginx_config_path",
    description="Get the remote path for Nginx site config",
    category="transfer",
    scenarios=["nextjs_fresh", "django_fresh"],
))
def get_nginx_config_path(config):
    """Returns the remote path for the Nginx site config file."""
    return f"/etc/nginx/sites-available/{config.folder_name}"


@command(CommandMeta(
    name="get_gunicorn_socket_path",
    description="Get the remote path for Gunicorn socket unit",
    category="transfer",
    scenarios=["django_fresh"],
))
def get_gunicorn_socket_path(config):
    return "/etc/systemd/system/gunicorn.socket"


@command(CommandMeta(
    name="get_gunicorn_service_path",
    description="Get the remote path for Gunicorn service unit",
    category="transfer",
    scenarios=["django_fresh"],
))
def get_gunicorn_service_path(config):
    return "/etc/systemd/system/gunicorn.service"