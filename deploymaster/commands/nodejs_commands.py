"""Node.js, npm, Yarn, and PM2 commands."""

from .base_command import command, CommandMeta


@command(CommandMeta(
    name="add_nodesource_repo",
    description="Add NodeSource repository for Node.js 20 LTS",
    category="nodejs",
    scenarios=["nextjs_fresh"],
))
def add_nodesource_repo(config):
    return (
        "curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -"
    )


@command(CommandMeta(
    name="install_nodejs",
    description="Install Node.js",
    category="nodejs",
    scenarios=["nextjs_fresh"],
))
def install_nodejs(config):
    return "sudo apt install -y nodejs"


@command(CommandMeta(
    name="verify_node",
    description="Verify Node.js version",
    category="nodejs",
    scenarios=["nextjs_fresh"],
))
def verify_node(config):
    return "node -v"


@command(CommandMeta(
    name="verify_npm",
    description="Verify npm version",
    category="nodejs",
    scenarios=["nextjs_fresh"],
))
def verify_npm(config):
    return "npm -v"


@command(CommandMeta(
    name="install_pm2",
    description="Install PM2 process manager globally",
    category="nodejs",
    scenarios=["nextjs_fresh"],
))
def install_pm2(config):
    return "sudo npm install pm2@latest -g"


@command(CommandMeta(
    name="pm2_start",
    description="Start application with PM2",
    category="nodejs",
    scenarios=["nextjs_fresh", "nextjs_update"],
))
def pm2_start(config):
    return f"cd /home/ubuntu/{config.folder_name} && pm2 start npm --name {config.pm2_name} -- start"


@command(CommandMeta(
    name="pm2_list",
    description="List PM2 processes",
    category="nodejs",
    scenarios=["nextjs_fresh"],
))
def pm2_list(config):
    return "pm2 list"


@command(CommandMeta(
    name="pm2_startup",
    description="Generate PM2 startup script",
    category="nodejs",
    scenarios=["nextjs_fresh"],
))
def pm2_startup(config):
    return "pm2 startup systemd"


@command(CommandMeta(
    name="pm2_save",
    description="Save PM2 process list",
    category="nodejs",
    scenarios=["nextjs_fresh"],
))
def pm2_save(config):
    return "pm2 save"


@command(CommandMeta(
    name="pm2_stop",
    description="Stop a named PM2 process",
    category="nodejs",
    scenarios=["nextjs_update"],
))
def pm2_stop(config):
    return f"pm2 stop {config.pm2_name}"


@command(CommandMeta(
    name="pm2_restart",
    description="Restart a named PM2 process",
    category="nodejs",
    scenarios=["nextjs_update"],
))
def pm2_restart(config):
    return f"pm2 restart {config.pm2_name}"


@command(CommandMeta(
    name="add_yarn_gpg_key",
    description="Add Yarn GPG key",
    category="nodejs",
    scenarios=["nextjs_fresh"],
))
def add_yarn_gpg_key(config):
    return (
        "curl -sS https://dl.yarnpkg.com/debian/pubkey.gpg | sudo apt-key add -"
    )


@command(CommandMeta(
    name="add_yarn_apt_source",
    description="Add Yarn APT repository",
    category="nodejs",
    scenarios=["nextjs_fresh"],
))
def add_yarn_apt_source(config):
    return (
        'echo "deb https://dl.yarnpkg.com/debian/ stable main" | '
        "sudo tee /etc/apt/sources.list.d/yarn.list"
    )


@command(CommandMeta(
    name="apt_update_for_yarn",
    description="Update APT after adding Yarn source",
    category="nodejs",
    scenarios=["nextjs_fresh"],
))
def apt_update_for_yarn(config):
    return "sudo apt update"


@command(CommandMeta(
    name="install_yarn",
    description="Install Yarn package manager",
    category="nodejs",
    scenarios=["nextjs_fresh"],
))
def install_yarn(config):
    return "sudo apt install yarn -y"


@command(CommandMeta(
    name="yarn_install",
    description="Install project dependencies with Yarn",
    category="nodejs",
    scenarios=["nextjs_fresh", "nextjs_update"],
))
def yarn_install(config):
    return f"cd /home/ubuntu/{config.folder_name} && yarn install"