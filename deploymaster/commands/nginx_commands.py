"""Nginx install, config write, symlink, and restart commands."""

from .base_command import command, CommandMeta


# Nginx configuration template for NextJS
NEXTJS_NGINX_TEMPLATE = """server {{
    listen 80;
    server_name {server_name};

    location / {{
        proxy_pass http://127.0.0.1:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }}

    location /_next/static {{
        alias /home/ubuntu/{app_folder}/.next/static;
        expires 365d;
        access_log off;
    }}
}}
"""

# Nginx configuration template for Django
DJANGO_NGINX_TEMPLATE = """server {{
    listen 80;
    server_name {server_name};

    location = /favicon.ico {{ access_log off; log_not_found off; }}

    location /static/ {{
        root /home/ubuntu/{app_folder};
    }}

    location /media/ {{
        root /home/ubuntu/{app_folder};
    }}

    location / {{
        include proxy_params;
        proxy_pass http://unix:/run/gunicorn.sock;
    }}
}}
"""


@command(CommandMeta(
    name="write_nextjs_nginx_config",
    description="Write Nginx site configuration for NextJS",
    category="nginx",
    scenarios=["nextjs_fresh"],
))
def write_nextjs_nginx_config(config):
    """Returns the Nginx config content for NextJS (written via SFTP)."""
    return NEXTJS_NGINX_TEMPLATE.format(
        server_name=config.server_ip,
        app_folder=config.folder_name,
    )


@command(CommandMeta(
    name="write_django_nginx_config",
    description="Write Nginx site configuration for Django",
    category="nginx",
    scenarios=["django_fresh"],
))
def write_django_nginx_config(config):
    """Returns the Nginx config content for Django (written via SFTP)."""
    return DJANGO_NGINX_TEMPLATE.format(
        server_name=config.server_ip,
        app_folder=config.folder_name,
    )


@command(CommandMeta(
    name="enable_nginx_site",
    description="Enable Nginx site by creating symlink",
    category="nginx",
    scenarios=["nextjs_fresh", "django_fresh"],
))
def enable_nginx_site(config):
    return (
        f"sudo ln -s /etc/nginx/sites-available/{config.folder_name} "
        f"/etc/nginx/sites-enabled/{config.folder_name}"
    )


@command(CommandMeta(
    name="remove_default_nginx_site",
    description="Remove default Nginx site symlink",
    category="nginx",
    scenarios=["nextjs_fresh", "django_fresh"],
))
def remove_default_nginx_site(config):
    return "sudo rm -f /etc/nginx/sites-enabled/default"


@command(CommandMeta(
    name="test_nginx_config",
    description="Test Nginx configuration syntax",
    category="nginx",
    scenarios=["nextjs_fresh", "django_fresh"],
))
def test_nginx_config(config):
    return "sudo nginx -t"