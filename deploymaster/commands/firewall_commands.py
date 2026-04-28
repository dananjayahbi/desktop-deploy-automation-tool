"""UFW firewall configuration commands."""

from .base_command import command, CommandMeta


@command(CommandMeta(
    name="ufw_allow_nginx_http",
    description="Allow Nginx HTTP in UFW",
    category="firewall",
    scenarios=["nextjs_fresh"],
))
def ufw_allow_nginx_http(config):
    return "sudo ufw allow 'Nginx HTTP'"


@command(CommandMeta(
    name="ufw_allow_nginx_full",
    description="Allow Nginx Full (HTTP+HTTPS) in UFW",
    category="firewall",
    scenarios=["django_fresh"],
))
def ufw_allow_nginx_full(config):
    return "sudo ufw allow 'Nginx Full'"


@command(CommandMeta(
    name="ufw_allow_openssh",
    description="Allow OpenSSH in UFW",
    category="firewall",
    scenarios=["nextjs_fresh", "django_fresh"],
))
def ufw_allow_openssh(config):
    return "sudo ufw allow 'OpenSSH'"


@command(CommandMeta(
    name="ufw_enable",
    description="Enable UFW firewall",
    category="firewall",
    scenarios=["nextjs_fresh", "django_fresh"],
))
def ufw_enable(config):
    return "sudo ufw --force enable"


@command(CommandMeta(
    name="ufw_status",
    description="Check UFW firewall status",
    category="firewall",
    scenarios=["nextjs_fresh"],
))
def ufw_status(config):
    return "sudo ufw status"