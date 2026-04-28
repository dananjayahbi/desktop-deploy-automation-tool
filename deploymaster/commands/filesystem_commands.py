"""Filesystem commands: mkdir, chown, chmod, tar extract, rm."""

from .base_command import command, CommandMeta


@command(CommandMeta(
    name="create_app_directory",
    description="Create application directory on server",
    category="filesystem",
    scenarios=["nextjs_fresh", "django_fresh"],
))
def create_app_directory(config):
    return f"sudo mkdir -p /home/ubuntu/{config.folder_name}"


@command(CommandMeta(
    name="set_directory_ownership",
    description="Set directory ownership to ubuntu user",
    category="filesystem",
    scenarios=["nextjs_fresh", "django_fresh"],
))
def set_directory_ownership(config):
    return f"sudo chown -R ubuntu:ubuntu /home/ubuntu/{config.folder_name}"


@command(CommandMeta(
    name="set_django_ownership",
    description="Set Django app ownership to ubuntu:www-data",
    category="filesystem",
    scenarios=["django_fresh"],
))
def set_django_ownership(config):
    return f"sudo chown -R ubuntu:www-data /home/ubuntu/{config.folder_name}"


@command(CommandMeta(
    name="set_directory_permissions",
    description="Set directory permissions to 755",
    category="filesystem",
    scenarios=["django_fresh"],
))
def set_directory_permissions(config):
    return f"sudo chmod -R 755 /home/ubuntu/{config.folder_name}"


@command(CommandMeta(
    name="extract_archive",
    description="Extract tar.gz archive",
    category="filesystem",
    scenarios=["nextjs_fresh", "django_fresh", "nextjs_update", "django_update"],
))
def extract_archive(config):
    return (
        f"cd /home/ubuntu/{config.folder_name} && "
        f"tar -xzvf /home/ubuntu/{config.folder_name}/archive.tar.gz"
    )


@command(CommandMeta(
    name="delete_archive",
    description="Delete uploaded archive file",
    category="filesystem",
    scenarios=["nextjs_fresh", "django_fresh", "nextjs_update", "django_update"],
))
def delete_archive(config):
    return f"rm /home/ubuntu/{config.folder_name}/archive.tar.gz"


@command(CommandMeta(
    name="clear_app_directory",
    description="Remove all files from app directory",
    category="filesystem",
    scenarios=["nextjs_update", "django_update"],
))
def clear_app_directory(config):
    return f"rm -rf /home/ubuntu/{config.folder_name}/{{*,.*}}"


@command(CommandMeta(
    name="set_home_permission",
    description="Set home directory executable permission",
    category="filesystem",
    scenarios=["nextjs_fresh"],
))
def set_home_permission(config):
    return "sudo chmod +x /home/ubuntu"


@command(CommandMeta(
    name="set_app_dir_permission",
    description="Set app directory executable permission",
    category="filesystem",
    scenarios=["nextjs_fresh"],
))
def set_app_dir_permission(config):
    return f"sudo chmod +x /home/ubuntu/{config.folder_name}"


@command(CommandMeta(
    name="set_next_static_permission",
    description="Set .next directory permissions to 755",
    category="filesystem",
    scenarios=["nextjs_fresh"],
))
def set_next_static_permission(config):
    return f"sudo chmod -R 755 /home/ubuntu/{config.folder_name}/.next"