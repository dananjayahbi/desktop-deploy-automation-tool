# DeployMaster — Architecture Document

**Tool Name:** DeployMaster  
**Version:** 1.0.0  
**Document Type:** System Architecture Specification  
**Purpose:** Desktop Deployment Automation Tool for NextJS and Django Applications  
**Target Platform:** Windows (primary), Ubuntu/macOS (secondary)  
**UI Framework:** Tkinter + CustomTkinter  

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [System Overview](#2-system-overview)
3. [High-Level Architecture](#3-high-level-architecture)
4. [Folder Structure](#4-folder-structure)
5. [Module Descriptions](#5-module-descriptions)
6. [UI Architecture](#6-ui-architecture)
7. [Workflow Definitions](#7-workflow-definitions)
8. [SSH & Remote Execution Engine](#8-ssh--remote-execution-engine)
9. [Command Pipeline System](#9-command-pipeline-system)
10. [Auto-Troubleshoot Engine](#10-auto-troubleshoot-engine)
11. [Archive & Packaging Utility](#11-archive--packaging-utility)
12. [Credential & Session Management](#12-credential--session-management)
13. [Logging System](#13-logging-system)
14. [Error Handling Strategy](#14-error-handling-strategy)
15. [Configuration Management](#15-configuration-management)
16. [Data Flow Diagrams](#16-data-flow-diagrams)
17. [State Machine Definitions](#17-state-machine-definitions)
18. [Security Considerations](#18-security-considerations)
19. [Extensibility Design](#19-extensibility-design)
20. [Deployment Scenarios — Step-by-Step Pipelines](#20-deployment-scenarios--step-by-step-pipelines)
21. [Testing Strategy](#21-testing-strategy)
22. [Dependencies & Third-Party Libraries](#22-dependencies--third-party-libraries)
23. [Known Constraints & Assumptions](#23-known-constraints--assumptions)

---

## 1. Executive Summary

DeployMaster is a desktop-based deployment automation tool designed to eliminate the manual, repetitive burden of provisioning and updating remote Linux servers for NextJS and Django web applications. The tool provides a guided, form-driven interface through which an engineer provides server credentials and application-specific parameters. It then autonomously executes a pre-configured, ordered sequence of shell commands over SSH, monitors responses in real time, and applies intelligent auto-troubleshooting logic when errors are detected.

The tool is built entirely in Python using the Tkinter and CustomTkinter libraries for the graphical interface, ensuring a lightweight, portable, and professional-looking desktop application that requires no browser, no cloud dependency, and no external service to function.

The primary value proposition is the reduction of a 30–60 minute manual deployment procedure into a monitored, automated process that runs in the background while the engineer focuses on other tasks.

---

## 2. System Overview

### 2.1 Purpose & Scope

DeployMaster handles four core deployment scenarios:

| Scenario ID | Name | Description |
|---|---|---|
| SCENARIO-01 | Fresh NextJS Deploy | Full server provisioning and deployment of a NextJS application from scratch on a new Ubuntu server |
| SCENARIO-02 | Fresh Django Deploy | Full server provisioning and deployment of a Django application from scratch on a new Ubuntu server |
| SCENARIO-03 | NextJS App Update | Stopping the existing PM2 service, replacing application files, re-installing dependencies, and restarting |
| SCENARIO-04 | Django App Update | Stopping the Gunicorn service, replacing application files, running migrations, and restarting |

### 2.2 Operational Context

The tool operates on the engineer's local Windows workstation. It connects to a remote Ubuntu server (typically an AWS EC2 instance or similar VPS) via SSH using a `.ppk` private key file. All command execution is remote. The only local operations are file archiving (creating the `.tar.gz` package) and file transfer (uploading the archive to the remote server via SFTP).

### 2.3 Key Capabilities

- SSH authentication using `.ppk` private key files (Pageant-style PuTTY keys)
- SFTP-based file upload of application archives
- Sequential, ordered command execution over SSH with real-time output streaming
- Per-step response validation and error detection
- Automatic error recovery using a rule-based troubleshoot engine
- Local directory archiving to `.tar.gz` with configurable exclusion rules
- Session state persistence (last-used credentials and folder names)
- Full execution log written to a local timestamped log file
- Clean, professional, non-distracting UI with a real-time terminal-style output panel

---

## 3. High-Level Architecture

DeployMaster is organized into five major architectural layers:

```
┌─────────────────────────────────────────────────────────────────┐
│                        Presentation Layer                        │
│          (CustomTkinter Windows, Frames, Widgets, Forms)         │
├─────────────────────────────────────────────────────────────────┤
│                        Orchestration Layer                        │
│       (Workflow Manager, Scenario Runner, Pipeline Controller)    │
├─────────────────────────────────────────────────────────────────┤
│                         Execution Layer                           │
│      (SSH Engine, SFTP Transfer, Command Builder, Step Runner)    │
├─────────────────────────────────────────────────────────────────┤
│                        Intelligence Layer                         │
│       (Auto-Troubleshoot Engine, Response Parser, Error Map)      │
├─────────────────────────────────────────────────────────────────┤
│                        Infrastructure Layer                       │
│      (Logger, Config Store, Credential Manager, Archive Utility)  │
└─────────────────────────────────────────────────────────────────┘
```

Each layer communicates only with the layer directly above or below it. The Presentation Layer never directly calls the Execution Layer — all calls are mediated through the Orchestration Layer.

---

## 4. Folder Structure

The project follows a strictly modular folder structure where each directory has a single, clearly defined responsibility.

```
deploymaster/
│
├── main.py                         # Application entry point
├── app.py                          # Root application class, window manager
├── requirements.txt                # Python dependencies
├── config.json                     # User-persisted application config (auto-generated)
│
├── core/                           # Core business logic, no UI code allowed here
│   ├── __init__.py
│   ├── session.py                  # Holds runtime deployment session state
│   ├── workflow_manager.py         # Selects and dispatches the correct scenario
│   ├── pipeline_controller.py      # Runs the ordered list of steps for a scenario
│   └── result.py                   # Standardized result/response objects
│
├── ssh/                            # All SSH and SFTP functionality
│   ├── __init__.py
│   ├── ssh_client.py               # SSH connection lifecycle (connect, disconnect, execute)
│   ├── sftp_client.py              # File upload and download via SFTP
│   └── key_converter.py            # Converts .ppk keys to Paramiko-compatible PKey objects
│
├── scenarios/                      # One file per deployment scenario
│   ├── __init__.py
│   ├── base_scenario.py            # Abstract base class all scenarios inherit from
│   ├── nextjs_fresh_deploy.py      # SCENARIO-01: Full NextJS provisioning pipeline
│   ├── django_fresh_deploy.py      # SCENARIO-02: Full Django provisioning pipeline
│   ├── nextjs_update.py            # SCENARIO-03: NextJS update pipeline
│   └── django_update.py            # SCENARIO-04: Django update pipeline
│
├── commands/                       # Command template definitions
│   ├── __init__.py
│   ├── base_command.py             # Abstract command class with metadata
│   ├── system_commands.py          # apt update, apt upgrade, etc.
│   ├── nginx_commands.py           # Nginx install, config write, restart, symlink
│   ├── nodejs_commands.py          # Node.js, npm, yarn, PM2 commands
│   ├── python_commands.py          # Python, pip, venv, gunicorn commands
│   ├── django_commands.py          # manage.py migrate, createsuperuser, collectstatic
│   ├── firewall_commands.py        # UFW configuration commands
│   ├── filesystem_commands.py      # mkdir, chown, chmod, tar extract, rm commands
│   └── transfer_commands.py        # SFTP upload trigger wrappers
│
├── troubleshoot/                   # Auto-recovery engine
│   ├── __init__.py
│   ├── troubleshoot_engine.py      # Main entry point for error analysis
│   ├── error_classifier.py         # Classifies error type from command output
│   ├── fix_registry.py             # Maps error types to fix strategies
│   └── fixes/                      # Individual fix strategy implementations
│       ├── __init__.py
│       ├── apt_lock_fix.py
│       ├── port_in_use_fix.py
│       ├── nginx_config_fix.py
│       ├── permission_fix.py
│       ├── dependency_conflict_fix.py
│       ├── pm2_process_fix.py
│       ├── gunicorn_socket_fix.py
│       └── generic_retry_fix.py
│
├── archive/                        # Local file packaging utility
│   ├── __init__.py
│   ├── archiver.py                 # Creates .tar.gz from a local directory
│   └── exclusion_profiles.py       # Default and custom exclusion rule sets
│
├── ui/                             # All UI code
│   ├── __init__.py
│   ├── theme.py                    # Color palette, fonts, spacing constants
│   ├── components/                 # Reusable custom widgets
│   │   ├── __init__.py
│   │   ├── labeled_entry.py        # Label + Entry field combo widget
│   │   ├── file_picker.py          # Label + Entry + Browse button widget
│   │   ├── scenario_card.py        # Clickable scenario selection card
│   │   ├── step_indicator.py       # Visual step progress tracker
│   │   ├── terminal_output.py      # Scrollable terminal-style log panel
│   │   ├── status_badge.py         # Colored status indicator (Running/Done/Error)
│   │   └── confirm_dialog.py       # Reusable modal confirmation dialog
│   ├── windows/                    # Top-level windows
│   │   ├── __init__.py
│   │   ├── main_window.py          # Root window, navigation controller
│   │   ├── archive_window.py       # Standalone archive/zip utility window
│   │   └── log_viewer_window.py    # View past execution logs
│   └── views/                      # Content frames shown inside main_window
│       ├── __init__.py
│       ├── home_view.py            # Scenario selection landing screen
│       ├── credentials_view.py     # SSH credential input form
│       ├── app_config_view.py      # App-specific settings form (app name, WSGI path, etc.)
│       ├── pre_deploy_review_view.py  # Summary before execution starts
│       ├── execution_view.py       # Live execution panel with terminal and step tracker
│       └── completion_view.py      # Success/failure summary after execution
│
├── config/                         # Configuration loaders and defaults
│   ├── __init__.py
│   ├── config_manager.py           # Read/write config.json
│   └── defaults.py                 # Default values for all configurable fields
│
├── logger/                         # Logging infrastructure
│   ├── __init__.py
│   ├── app_logger.py               # Application-level logger (debug, info, warning)
│   └── execution_logger.py         # Per-deployment log file writer
│
└── logs/                           # Auto-created at runtime, stores execution logs
    └── (timestamped .log files)
```

---

## 5. Module Descriptions

### 5.1 `main.py`

The single entry point for the application. It initializes the root Tkinter window geometry, applies the CustomTkinter appearance mode and color theme, instantiates the `App` class, and calls the Tkinter main event loop. No business logic lives here.

### 5.2 `app.py`

The `App` class inherits from `customtkinter.CTk`. It is responsible for:
- Holding the single instance of `ConfigManager` and `AppLogger`
- Creating the `MainWindow` and passing shared services into it
- Handling application-level events such as window close (cleanup SSH connections gracefully)

### 5.3 `core/session.py`

A `DeploymentSession` dataclass that holds the complete runtime state for a single deployment operation. It is created fresh when the user begins a new deployment and destroyed when the deployment completes or is cancelled. Fields include:

- `scenario_id` — Which scenario is being run
- `credentials` — SSH host, username, port, ppk_path, password (optional)
- `app_config` — app_name, folder_name, wsgi_module (Django only), tar_gz_local_path
- `steps` — Ordered list of `Step` objects for this scenario
- `current_step_index` — Pointer to the currently executing step
- `execution_log` — In-memory list of log entries built during execution
- `status` — Overall session status: IDLE / RUNNING / PAUSED / COMPLETED / FAILED
- `start_time`, `end_time` — Timestamps

### 5.4 `core/workflow_manager.py`

The `WorkflowManager` class is the decision-making bridge between the UI and the execution engine. It receives the user-selected scenario ID and a populated `DeploymentSession`, then:
1. Instantiates the correct scenario class (e.g., `NextJSFreshDeploy`)
2. Asks the scenario to generate its ordered step list given the session's `app_config`
3. Populates `session.steps`
4. Hands the session to `PipelineController` to begin execution

### 5.5 `core/pipeline_controller.py`

The `PipelineController` is the execution coordinator. It runs in a background thread to avoid blocking the UI event loop. Its responsibilities are:

- Iterating through `session.steps` one by one
- For each step: calling `SSHClient.execute()` and streaming output back to the UI via a thread-safe callback
- Passing step output to `TroubleshootEngine.analyze()` to detect errors
- If an error is detected: pausing execution, asking the engine for a fix, applying the fix, and retrying the step
- Updating step status (PENDING / RUNNING / SUCCESS / FAILED / RETRYING) and notifying the UI
- On successful completion or fatal failure: updating session status and notifying the UI

### 5.6 `core/result.py`

A `StepResult` dataclass returned by every SSH execution call. Contains:
- `stdout` — Full standard output string
- `stderr` — Full standard error string
- `exit_code` — Integer exit code (0 = success)
- `duration_seconds` — How long the command took
- `timed_out` — Boolean, true if the step exceeded its timeout threshold

---

## 6. UI Architecture

### 6.1 Design Philosophy

The UI is professional, minimal, and functional. It avoids unnecessary decoration, animations, or color overuse. The color palette is a neutral dark-gray base with accent colors reserved only for status indicators (green = success, amber = running/warning, red = error). Typography is consistent and readable. The layout is structured and predictable across all views.

### 6.2 Navigation Model

The application uses a single-window, single-frame-stack navigation model. There is no multi-window navigation except for standalone utilities (archive tool, log viewer). The `MainWindow` contains a single "content frame" area. Views are loaded into and removed from this area as the user progresses through the deployment wizard. This prevents window proliferation and keeps the user focused.

Navigation flow:

```
HomeView → CredentialsView → AppConfigView → PreDeployReviewView → ExecutionView → CompletionView
                                                          ↑
                                               (Archive Window is a separate top-level)
```

### 6.3 Theme System (`ui/theme.py`)

All colors, fonts, padding values, and border radii are defined as constants in `theme.py`. No hardcoded styling values exist anywhere else in the UI code. This allows the entire visual language to be changed from a single file.

Key constants defined:

| Constant | Description |
|---|---|
| `COLOR_BG_PRIMARY` | Main window background |
| `COLOR_BG_SECONDARY` | Card/panel background |
| `COLOR_BG_TERTIARY` | Input field background |
| `COLOR_ACCENT` | Primary action button color |
| `COLOR_SUCCESS` | Step success / green |
| `COLOR_WARNING` | Running / amber |
| `COLOR_ERROR` | Failure / red |
| `COLOR_TEXT_PRIMARY` | Main text |
| `COLOR_TEXT_SECONDARY` | Subdued labels |
| `COLOR_TEXT_MUTED` | Placeholder / disabled |
| `FONT_HEADING` | Section heading font tuple |
| `FONT_BODY` | Standard label font tuple |
| `FONT_MONO` | Monospace font for terminal output |
| `PADDING_SM`, `PADDING_MD`, `PADDING_LG` | Standard spacing values |
| `BORDER_RADIUS` | Widget corner radius |

### 6.4 View Descriptions

#### `home_view.py`
Displays four `ScenarioCard` widgets arranged in a 2×2 grid. Each card shows a scenario icon (simple Unicode or small image), a title, and a one-line description. Clicking a card stores the selected scenario in the session and navigates to `CredentialsView`. There is also a toolbar row at the top with buttons for "Open Archive Tool" and "View Logs".

#### `credentials_view.py`
A form with the following fields:
- Server Host / IP Address (LabeledEntry, required)
- SSH Port (LabeledEntry, default 22)
- Server Username (LabeledEntry, default "ubuntu")
- Private Key File (.ppk) (FilePicker widget with browse button, required)
- Password (LabeledEntry, optional, shown as asterisks — for servers that require sudo password)

Includes a "Test Connection" button that attempts an SSH handshake in a background thread and reports success or failure inline without navigating away. Previous values are pre-filled from `ConfigManager` if they exist.

#### `app_config_view.py`
Fields vary slightly by scenario but the core set is:
- Application Folder Name (LabeledEntry — used as the directory name on the server and in Nginx config)
- Application Display Name for PM2 (LabeledEntry — NextJS only)
- Server IP / Domain for Nginx `server_name` (LabeledEntry)
- WSGI Module Path (LabeledEntry — Django only, e.g., `myproject.wsgi:application`)
- Number of Gunicorn Workers (LabeledEntry with default 3 — Django only)
- Upload Application Archive (.tar.gz) (FilePicker — for Fresh Deploy scenarios)
- Exclude Patterns Override (optional multi-line text — advanced, collapsed by default)

Fields irrelevant to the selected scenario are hidden automatically.

#### `pre_deploy_review_view.py`
A read-only summary panel showing all collected configuration values. The user reviews before committing. A "Begin Deployment" button starts the process. A "Back" button returns to `AppConfigView`.

#### `execution_view.py`
This is the most complex view. It contains:
- A `StepIndicator` sidebar on the left listing all steps with their current status icons
- A `TerminalOutput` panel on the right showing real-time streaming command output
- A status bar at the bottom showing: current step name, elapsed time, overall progress
- A "Cancel" button (enabled only while running, triggers graceful SSH session termination)
- If an auto-troubleshoot fix is being applied, a non-modal inline notification banner is shown: "Error detected on step X — applying automatic fix..."

The `TerminalOutput` panel uses a `Text` widget in disabled mode. Output is appended via a thread-safe queue-polling mechanism on the Tkinter main thread (using `after()` callbacks) to avoid thread-safety violations.

#### `completion_view.py`
Shows the final outcome: a large status icon (checkmark or X), a summary sentence, total duration, and a list of all steps with their final statuses. Provides buttons to "View Full Log", "Deploy Another App", and "Close".

### 6.5 Reusable Component Descriptions

**`LabeledEntry`**: A compound widget with a label above and an input field below. Supports placeholder text, required-field marking (asterisk), and validation state (red border on invalid).

**`FilePicker`**: A row with a label, a read-only entry field showing the selected path, and a "Browse" button that opens a system file dialog filtered by the required file type.

**`ScenarioCard`**: A rounded rectangle frame with hover effect (background lightens slightly on mouse-enter). Contains icon, title, and description labels. Binds `<Button-1>` on all child widgets to propagate the click event.

**`StepIndicator`**: A vertical list of step rows. Each row has a status icon (pending circle, spinning indicator for running, checkmark, or X) and the step name. Completed steps are visually de-emphasized. The currently running step is highlighted.

**`TerminalOutput`**: A `CTkTextbox` configured with monospace font and a dark background. Supports color-coded lines: white for stdout, amber for warnings detected in output, red for error lines. Provides an `append(text, tag)` method and auto-scrolls to the bottom on each append.

**`StatusBadge`**: A small pill-shaped label widget with a colored background. Used inline to show statuses in the completion view.

**`ConfirmDialog`**: A `CTkToplevel` modal dialog with a message and two buttons (Confirm / Cancel). Returns a boolean result. Used before starting a destructive update (e.g., wiping the app directory).

---

## 7. Workflow Definitions

Each scenario is defined as an ordered list of `Step` objects. A `Step` contains:

- `step_id` — Unique string identifier
- `name` — Human-readable name shown in the UI
- `command_builder` — A callable that receives the `AppConfig` and returns the shell command string
- `expected_exit_codes` — List of acceptable exit codes (usually `[0]`)
- `timeout_seconds` — Maximum time to wait before treating as a hung process
- `retry_allowed` — Boolean, whether the troubleshoot engine may attempt a fix and retry
- `max_retries` — Maximum number of retry attempts
- `success_keywords` — Optional list of strings that must appear in stdout for the step to be considered succeeded (in addition to exit code)
- `failure_keywords` — Optional list of strings whose presence in output immediately classifies the step as failed, regardless of exit code
- `pre_step_delay_seconds` — Optional pause before executing (for steps that follow service restarts)

---

## 8. SSH & Remote Execution Engine

### 8.1 Overview

The SSH layer is built on the **Paramiko** library. PuTTY `.ppk` files are not natively supported by Paramiko, so they are first converted to Paramiko `RSAKey` or `Ed25519Key` objects using the **puttygen** conversion logic (via the `paramiko-ppk` or `ppk` utility library, or a custom converter in `ssh/key_converter.py`).

### 8.2 `ssh/ssh_client.py` — SSHClient

**Connection lifecycle:**
- `connect(credentials)` — Opens an SSH transport, authenticates with private key (or key + passphrase), and stores the connected transport object. Raises `SSHAuthError`, `SSHHostUnreachableError`, or `SSHKeyError` on failure.
- `execute(command, timeout)` — Opens a new channel on the existing transport, sends the command, reads stdout and stderr in separate non-blocking read loops, captures the exit status, and returns a `StepResult`. Output is streamed chunk by chunk and each chunk is sent to the registered output callback immediately rather than waiting for command completion.
- `test_connection()` — Executes `echo "ping"` and verifies the response. Returns a boolean.
- `disconnect()` — Closes the transport cleanly. Called on completion, cancellation, or error.

**Output streaming mechanism:**
The `execute()` method reads from the channel's `recv()` buffer in a loop with small sleep intervals. Each chunk of output received is immediately forwarded to the `PipelineController` via a registered callable callback. The `PipelineController` puts this into a thread-safe queue. The UI polls this queue via `root.after(50, poll_output_queue)` on the main Tkinter thread and appends to the `TerminalOutput` widget.

### 8.3 `ssh/sftp_client.py` — SFTPClient

Built on top of the same Paramiko transport used by `SSHClient` (shares the transport session, does not open a second connection).

- `upload_file(local_path, remote_path, progress_callback)` — Uploads a local file to the remote server via SFTP. Calls `progress_callback(bytes_transferred, total_bytes)` periodically so the UI can update an upload progress bar.
- `upload_complete_callback` — Fires when the upload finishes.

### 8.4 `ssh/key_converter.py` — KeyConverter

Handles the conversion from PuTTY `.ppk` format to Paramiko-compatible key objects.

- Detects PPK version (version 2 or version 3)
- Decrypts the key if it is passphrase-protected
- Returns a `paramiko.RSAKey`, `paramiko.Ed25519Key`, or `paramiko.ECDSAKey` depending on the key type

If conversion fails, raises `PPKConversionError` with a descriptive message shown to the user.

---

## 9. Command Pipeline System

### 9.1 Command Template Architecture

All commands are defined as **template functions** rather than hardcoded strings. Each template function accepts an `AppConfig` dataclass and returns a complete, interpolated shell command string. This means the same command library is used for all deployments, with app-specific names injected at runtime.

Every command function is decorated with metadata: a human-readable name, the scenario(s) it belongs to, and a category tag. This metadata is used by the scenario classes to compose their step lists declaratively.

### 9.2 Command Categories

**System Commands:**
- Update package lists
- Upgrade all packages
- Install specific packages (nginx, python3-pip, libpq-dev, etc.)
- Start and enable systemd services
- Daemon reload

**Filesystem Commands:**
- Create application directory (`mkdir -p`)
- Change ownership (`chown -R`)
- Set permissions (`chmod`)
- Extract archive (`tar -xzvf`)
- Delete archive file
- Remove all files from a directory (`rm -rf dir/{*,.*}`)

**Node.js Commands:**
- Install curl
- Add NodeSource repository for Node 20 LTS
- Install Node.js
- Verify node version
- Verify npm version
- Install PM2 globally

**Yarn Commands:**
- Add Yarn GPG key
- Add Yarn APT repository
- APT update after adding Yarn source
- Install Yarn
- Run `yarn install` inside app directory

**PM2 Commands:**
- Start application with PM2
- Check PM2 process list
- Generate PM2 startup script
- Save PM2 process list
- Stop a named PM2 process
- Restart a named PM2 process

**Nginx Commands:**
- Write NextJS site configuration file (template with `server_name` and `.next/static` path substituted)
- Write Django site configuration file (template with `server_name`, `staticfiles` path, and gunicorn socket path substituted)
- Create symlink to `sites-enabled`
- Remove default site symlink
- Test Nginx configuration
- Restart Nginx

**Python/Django Commands:**
- Install Python3, pip, dev headers, venv
- Create virtual environment
- Activate virtual environment and install wheel + gunicorn
- Install `requirements.txt`
- Run `manage.py makemigrations`
- Run `manage.py migrate`
- Run `manage.py collectstatic`
- Write Gunicorn socket unit file
- Write Gunicorn service unit file
- Enable and start Gunicorn socket
- Check Gunicorn socket status
- Restart Gunicorn service

**Firewall Commands:**
- Allow Nginx HTTP
- Allow Nginx Full (HTTP + HTTPS)
- Allow OpenSSH
- Enable UFW
- Check UFW status

**Permissions Commands:**
- `chmod +x /home/<user>`
- `chmod +x /home/<user>/<app>`
- `chmod -R 755 /home/<user>/<app>/.next` (NextJS only)
- `chown -R ubuntu:www-data` (Django only)

### 9.3 Nginx Configuration Template Engine

The Nginx configuration is not generated by a shell command but is written as a file by the tool itself over SFTP, then moved into place. The configuration templates for NextJS and Django are stored as Python string templates in `commands/nginx_commands.py`. At runtime, the template variables (`{server_name}`, `{app_folder_name}`, `{static_path}`, `{wsgi_socket_path}`) are substituted from `AppConfig` before the file is written to the server. This approach is more reliable than trying to construct Nginx config via `echo` commands in the shell.

---

## 10. Auto-Troubleshoot Engine

### 10.1 Design Philosophy

The troubleshoot engine operates on a **classify → match → apply → verify** cycle. It does not use AI or inference — it uses a deterministic rule registry. Every known error type has an explicitly defined fix strategy. If an error is not in the registry, the engine escalates to a generic retry with an increasing delay, and after exhausting retries, it marks the step as permanently failed and halts.

### 10.2 `troubleshoot/error_classifier.py` — ErrorClassifier

After a step fails, the `PipelineController` passes the `StepResult` (stdout + stderr + exit_code) to `ErrorClassifier.classify()`. The classifier scans the output text using substring matching and regex patterns to return an `ErrorType` enum value. If no pattern matches, it returns `ErrorType.UNKNOWN`.

### 10.3 Error Type Registry

| Error Type | Detection Pattern | Meaning |
|---|---|---|
| `APT_LOCK` | "Could not get lock /var/lib/dpkg/lock" | Another apt process is running |
| `APT_DPKG_INTERRUPTED` | "dpkg was interrupted" | Previous dpkg run was not completed |
| `PORT_IN_USE` | "Address already in use" | Port 80 or 3000 already occupied |
| `PM2_PROCESS_NOT_FOUND` | "Process not found" (on pm2 stop/start) | PM2 process name mismatch |
| `PM2_PORT_CONFLICT` | PM2 shows "errored" with port in use | Next.js port 3000 already taken |
| `NGINX_CONFIG_SYNTAX_ERROR` | "nginx: [emerg]" | Nginx config has a syntax problem |
| `NGINX_SYMLINK_EXISTS` | "File exists" on `ln -s` | Symlink already created from a previous run |
| `YARN_INSTALL_NETWORK` | "error An unexpected error occurred" with network mention | Network issue during yarn install |
| `PERMISSION_DENIED` | "Permission denied" | File system permission error |
| `SYSTEMD_UNIT_NOT_FOUND` | "Unit not found" | Gunicorn socket/service unit not loaded |
| `GUNICORN_SOCKET_FAILED` | "Active: failed" in socket status | Gunicorn socket did not start |
| `PYTHON_VENV_EXISTS` | "File exists: venv" | Virtual environment already created |
| `DJANGO_MIGRATION_CONFLICT` | "CommandError: Conflicting migrations" | Migration history mismatch |
| `TAR_FILE_NOT_FOUND` | "Cannot open: No such file or directory" | Archive not uploaded before extract |
| `NODE_NOT_FOUND` | "node: not found" | Node.js not installed or PATH issue |
| `PACKAGE_NOT_FOUND` | "Unable to locate package" | Package name invalid or repo not updated |
| `UNKNOWN` | (no pattern matched) | Unclassified error |

### 10.4 Fix Registry (`troubleshoot/fix_registry.py`)

Maps each `ErrorType` to one or more `FixStrategy` objects. A `FixStrategy` contains:
- `fix_commands` — List of commands to run before retrying the failed step
- `description` — Human-readable description of what the fix is doing (shown in the UI)
- `retry_original_step` — Boolean, whether to re-run the original step after the fix
- `requires_delay_after_fix` — Boolean, add a short pause after the fix commands

### 10.5 Fix Strategy Implementations

**`apt_lock_fix.py`:**
Waits 15 seconds, then removes the lock file at `/var/lib/dpkg/lock-frontend` and runs `dpkg --configure -a`. Retry: yes.

**`apt_dpkg_interrupted_fix.py`:**
Runs `dpkg --configure -a` to repair interrupted dpkg state. Retry: yes.

**`port_in_use_fix.py`:**
Identifies the process using the port via `lsof -i :PORT` or `ss -tlnp`, extracts the PID, kills it, and waits 3 seconds. Retry: yes.

**`nginx_config_fix.py`:**
Runs `nginx -t` to get full syntax error output, logs it prominently, and marks the step as permanently failed (a syntax error in the generated config requires user intervention — it cannot be auto-fixed). The UI surfaces the exact nginx error message to the user.

**`nginx_symlink_exists_fix.py`:**
Removes the existing symlink with `rm -f` and retries the `ln -s` command. Retry: yes.

**`permission_fix.py`:**
Runs `sudo chmod -R 755` and `sudo chown -R ubuntu:ubuntu` on the affected path extracted from the error message. Retry: yes.

**`pm2_process_fix.py`:**
Runs `pm2 delete all` followed by `pm2 flush`, then retries the original `pm2 start` command. Retry: yes.

**`gunicorn_socket_fix.py`:**
Runs `systemctl daemon-reload`, `systemctl stop gunicorn.socket`, waits 3 seconds, then retries `systemctl start gunicorn.socket`. Retry: yes.

**`python_venv_exists_fix.py`:**
Deletes the existing `venv` directory and re-runs the `python3 -m venv venv` command. Retry: yes.

**`yarn_network_fix.py`:**
Waits 10 seconds and retries `yarn install`. Up to 3 retries with progressive delays (10s, 20s, 40s). Retry: yes.

**`generic_retry_fix.py`:**
For `UNKNOWN` errors. Waits for an increasing delay (5s, 10s, 20s) and retries the original step up to `max_retries` times. If all retries are exhausted, marks the step as permanently failed.

### 10.6 Escalation Logic

If the engine applies a fix and the retry still fails:
1. It re-classifies the new output. If the error type changed, it attempts the new fix.
2. If the error type is the same and max retries are reached, the step is marked `PERMANENTLY_FAILED`.
3. The `PipelineController` halts the pipeline.
4. The UI displays the failure prominently with the last known error output.
5. The user is shown which step failed and what the last error was.

---

## 11. Archive & Packaging Utility

### 11.1 Purpose

This utility runs on the **local machine** and creates a `.tar.gz` archive from a specified local directory. It is provided as both a standalone window (accessible from the Home view toolbar) and as an integrated pre-upload step in the Fresh Deploy workflows.

### 11.2 `archive/archiver.py` — Archiver

The `Archiver` class accepts:
- `source_dir` — Absolute path to the root of the NextJS or Django project
- `output_path` — Absolute path where the `.tar.gz` should be saved
- `exclusion_profile` — An `ExclusionProfile` object listing paths/patterns to exclude
- `progress_callback` — Callable invoked periodically with `(files_processed, total_files)`

It uses Python's built-in `tarfile` module to create the archive. The creation process runs in a background thread to keep the UI responsive.

### 11.3 Exclusion Profiles (`archive/exclusion_profiles.py`)

**NextJS Default Exclusions:**
- `node_modules/`
- `.git/`
- `.next/` (the build cache — the production build output is included)
- `.env.local`
- `eslint.config.mjs`
- `postcss.config.mjs`
- `dev_docs/`
- `README.md`
- Any existing `.tar.gz` files in the root

**Django Default Exclusions:**
- `.git/`
- `__pycache__/`
- `*.pyc`
- `venv/`
- `.env`
- `db.sqlite3` (local dev database)
- `staticfiles/` (generated by collectstatic on the server)
- `README.md`

Users may add custom exclusion patterns through an "Advanced Options" section in the archive window. These custom patterns are persisted to `config.json` for the selected app folder.

### 11.4 Archive Window UI

The archive utility window (`ui/windows/archive_window.py`) contains:
- Source Directory (FilePicker, directory mode)
- Output Archive Path (FilePicker, save mode)
- Exclusion Profile selector (NextJS default / Django default / Custom)
- Custom Exclusions text area (shown when "Custom" is selected)
- Estimated archive size (calculated before creation)
- Progress bar
- "Create Archive" button
- Completion indicator with final file size and path

---

## 12. Credential & Session Management

### 12.1 Credential Handling

Credentials are never written to disk in plaintext. The `config.json` file stores only:
- Last-used server host
- Last-used SSH port
- Last-used username
- Last-used `.ppk` file path (the path, not the key contents)

The password field (if used) is **never persisted**. It exists only in memory for the duration of the session.

The PPK file contents are read from disk at connection time and held in memory only for the duration of the SSH transport setup. The decrypted private key object is not stored beyond the connection moment.

### 12.2 Session Lifecycle

A `DeploymentSession` is:
- **Created** when the user clicks "Begin Deployment" in `PreDeployReviewView`
- **Populated** by `WorkflowManager` with the ordered step list
- **Passed** to `PipelineController` for execution
- **Read** by the UI views to render step progress and terminal output
- **Destroyed** (all references released) when the `CompletionView` is dismissed or a new deployment begins

Multiple sessions cannot run simultaneously. The "Begin Deployment" button is disabled while a session is active.

### 12.3 Configuration Persistence (`config/config_manager.py`)

Uses Python's `json` module to read and write `config.json` in the application's working directory. Supports:
- `get(key, default)` — Read a config value
- `set(key, value)` — Write a config value
- `get_last_credentials()` — Returns last-used SSH credential fields
- `save_last_credentials(credentials)` — Persists non-sensitive credential fields
- `get_app_profiles()` — Returns a list of previously used `AppConfig` profiles (stored by app folder name)
- `save_app_profile(app_config)` — Saves/updates an app profile

---

## 13. Logging System

### 13.1 Application Logger (`logger/app_logger.py`)

A standard Python `logging.Logger` instance configured with:
- Console handler (DEBUG and above during development)
- File handler writing to `logs/app.log`
- Rotating file handler: max 5MB per file, 3 backups

Used for internal application events, errors, and debug traces that are not deployment-specific.

### 13.2 Execution Logger (`logger/execution_logger.py`)

A separate logger that writes a structured log file for each deployment run. Log files are named with a timestamp and the app name: `logs/2025-08-14_14-32-10_myapp_nextjs_fresh.log`.

Each log file contains:
- Header block: scenario name, server host, app name, start time
- Per-step blocks: step name, command executed, full stdout, full stderr, exit code, duration, status, any troubleshoot actions taken
- Footer block: overall result (success/failure), total duration, list of failed steps

This log file is what users see in the "View Full Log" button in `CompletionView` and in the "View Logs" window accessible from the home toolbar.

---

## 14. Error Handling Strategy

### 14.1 Error Categories

**SSH/Network Errors (non-recoverable by the troubleshoot engine):**
- Host unreachable: Shown as a connection failure in `CredentialsView` on test connection, or at the start of execution.
- Authentication failure (wrong key, wrong passphrase, wrong username): Shown immediately with a clear message.
- Connection dropped mid-session: `PipelineController` detects the dropped transport, attempts one reconnect, and if it fails, halts execution with a connection error state.

**Command Execution Errors (handled by troubleshoot engine):**
- Non-zero exit code
- Known error keywords in output
- Command timeout

**Local Errors:**
- Invalid PPK file: Caught during key conversion, shown in `CredentialsView`.
- Source directory not found (archive): Caught in `Archiver`, shown in archive window.
- File not found for SFTP upload: Caught in `SFTPClient`, shown in execution view.
- Config file corrupt: Caught in `ConfigManager`, resets to defaults with a warning.

### 14.2 User-Facing Error Presentation

All errors shown to the user follow a consistent format:
- A brief, non-technical summary of what went wrong
- The exact error output from the server (in the terminal panel, highlighted in red)
- A suggested action (e.g., "Check that the server host is reachable" or "Review the Nginx config syntax error above")

The application never shows raw Python tracebacks to the user. All unhandled exceptions are caught at the `App` level, logged to `app.log`, and shown as a generic "An unexpected error occurred" dialog with an option to view the log file.

---

## 15. Configuration Management

### 15.1 `config.json` Schema

```
{
  "ui": {
    "appearance_mode": "dark",
    "window_width": 1100,
    "window_height": 700
  },
  "ssh": {
    "last_host": "",
    "last_port": 22,
    "last_username": "ubuntu",
    "last_ppk_path": ""
  },
  "app_profiles": [
    {
      "folder_name": "",
      "pm2_name": "",
      "server_ip": "",
      "wsgi_module": "",
      "gunicorn_workers": 3,
      "scenario": ""
    }
  ],
  "archive": {
    "last_source_dir": "",
    "last_output_dir": "",
    "custom_exclusions_nextjs": [],
    "custom_exclusions_django": []
  }
}
```

### 15.2 Defaults (`config/defaults.py`)

All default values are defined here and used by `ConfigManager` when a key is missing from `config.json`. This ensures the application never crashes due to a missing configuration key.

---

## 16. Data Flow Diagrams

### 16.1 Fresh Deployment Data Flow

```
User Input (CredentialsView + AppConfigView)
        │
        ▼
DeploymentSession created (core/session.py)
        │
        ▼
WorkflowManager selects Scenario class
        │
        ▼
Scenario generates ordered Step list
        │
        ▼
PipelineController begins (background thread)
        │
        ├── For each Step:
        │       │
        │       ├── SSHClient.execute(command)
        │       │       │
        │       │       ├── Output chunks → callback → Queue → UI TerminalOutput
        │       │       │
        │       │       └── Returns StepResult
        │       │
        │       ├── TroubleshootEngine.analyze(StepResult)
        │       │       │
        │       │       ├── ErrorClassifier.classify() → ErrorType
        │       │       │
        │       │       └── FixRegistry.get_fix(ErrorType) → FixStrategy
        │       │
        │       ├── If fix available: apply fix, retry step
        │       │
        │       └── Update step status → UI StepIndicator
        │
        └── Session completed → CompletionView
```

### 16.2 File Upload Data Flow

```
Local .tar.gz File
        │
        ▼
SFTPClient.upload_file(local_path, remote_path)
        │
        ├── Progress bytes → progress_callback → UI upload progress bar
        │
        └── On complete → PipelineController notified → next step begins
```

---

## 17. State Machine Definitions

### 17.1 Step State Machine

Each `Step` object transitions through the following states:

```
PENDING → RUNNING → SUCCESS
                 ↘
                  FAILED → (TroubleshootEngine)
                                 │
                                 ├── RETRYING → RUNNING (loop)
                                 │
                                 └── PERMANENTLY_FAILED (halts pipeline)
```

### 17.2 Session State Machine

```
IDLE → RUNNING → COMPLETED
            ↘
             FAILED
            ↘
             CANCELLED (user pressed Cancel)
```

### 17.3 TroubleshootEngine State Machine

```
ANALYZING → FIX_FOUND → APPLYING_FIX → VERIFYING → (retry step)
         ↘
          NO_FIX_FOUND → ESCALATE → PERMANENTLY_FAILED
```

---

## 18. Security Considerations

### 18.1 Private Key Security

- The `.ppk` file path is stored in config, but the key material is never written to `config.json`
- Key material is read from disk immediately before use and not cached in any persistent object
- If a passphrase is required, it is requested via a modal dialog at connection time and discarded from memory after use

### 18.2 Credentials in Memory

- Passwords and passphrases are stored in Python strings (which may be garbage collected but not securely zeroed due to Python's string immutability). This is an acceptable risk for a local desktop tool.
- No credentials are written to log files. The `ExecutionLogger` explicitly omits the password field from any session metadata it writes.
- No credentials are sent over any network except the SSH connection itself (which is encrypted).

### 18.3 Command Injection Prevention

Since this tool generates shell commands from user-supplied input (app folder name, WSGI path, etc.), inputs are sanitized before interpolation:
- Folder names are validated against a strict pattern: `[a-zA-Z0-9_-]` only, max 64 characters
- WSGI module paths are validated against pattern: `[a-zA-Z0-9_.:]` only
- Server IP / domain is validated against a hostname/IP pattern
- Any input that fails validation is rejected at the form level before the session is created

### 18.4 SFTP Path Traversal

The SFTP upload target path is constructed entirely by the tool from the validated `folder_name` field. It is never constructed from user-supplied free-text path strings, preventing path traversal attacks.

---

## 19. Extensibility Design

### 19.1 Adding a New Scenario

To add a new deployment scenario (e.g., a Nginx static site deploy, or a Docker-based deploy):

1. Create a new file in `scenarios/` that subclasses `BaseScenario`
2. Implement `get_step_list(app_config)` to return the ordered step definitions
3. Add any new command templates to the relevant file in `commands/`
4. Register the scenario in `core/workflow_manager.py`'s scenario registry
5. Add a new `ScenarioCard` entry in `ui/views/home_view.py`
6. Add scenario-specific fields to `ui/views/app_config_view.py` with appropriate show/hide logic

No changes to any other part of the system are required.

### 19.2 Adding a New Auto-Fix

To handle a new type of error automatically:

1. Add a new `ErrorType` enum value in `troubleshoot/error_classifier.py`
2. Add detection patterns for the new error type in `ErrorClassifier.classify()`
3. Create a new fix file in `troubleshoot/fixes/`
4. Register the fix in `troubleshoot/fix_registry.py`

### 19.3 Adding New Command Templates

Command templates in `commands/` are standalone functions with no dependencies on the rest of the system beyond `AppConfig`. New commands can be added freely. The only convention is to decorate them with the metadata decorator so the step list builder can discover them.

---

## 20. Deployment Scenarios — Step-by-Step Pipelines

### 20.1 SCENARIO-01: Fresh NextJS Deploy

| # | Step Name | Description | Auto-Fixable |
|---|---|---|---|
| 1 | System Update | `sudo apt update` | APT lock fix |
| 2 | System Upgrade | `sudo apt upgrade -y` | APT lock fix |
| 3 | Install Nginx | `sudo apt install nginx -y` | APT lock / package not found fix |
| 4 | Start Nginx | `sudo systemctl start nginx` | Port in use fix |
| 5 | Enable Nginx | `sudo systemctl enable nginx` | No |
| 6 | Install Curl | `sudo apt install curl -y` | APT lock fix |
| 7 | Add NodeSource Repo | NodeSource setup_20.x script | Network retry |
| 8 | Install Node.js | `sudo apt install -y nodejs` | APT lock fix |
| 9 | Verify Node | `node -v` | Node PATH fix |
| 10 | Verify NPM | `npm -v` | No |
| 11 | Install PM2 | `sudo npm install pm2@latest -g` | Network retry |
| 12 | Create App Directory | `sudo mkdir -p <app_folder>` | No |
| 13 | Set Directory Ownership | `sudo chown -R ubuntu:ubuntu <app_folder>` | Permission fix |
| 14 | Upload Application Archive | SFTP upload of .tar.gz | Network retry |
| 15 | Extract Archive | `tar -xzvf <archive.tar.gz>` | Archive not found fix |
| 16 | Delete Archive | `rm <archive.tar.gz>` | No |
| 17 | Add Yarn GPG Key | Yarn key import via curl | Network retry |
| 18 | Add Yarn APT Source | Add Yarn to sources list | No |
| 19 | APT Update for Yarn | `sudo apt update` | APT lock fix |
| 20 | Install Yarn | `sudo apt install yarn` | APT lock fix |
| 21 | Install Dependencies | `yarn install` inside app dir | Network retry |
| 22 | Start App via PM2 | `pm2 start npm --name <name> -- start` | PM2 process fix / port conflict fix |
| 23 | Check PM2 Status | `pm2 list` | No |
| 24 | PM2 Startup Script | `pm2 startup systemd` | No |
| 25 | Save PM2 Processes | `pm2 save` | No |
| 26 | Write Nginx Config | SFTP write of Nginx site config file | No |
| 27 | Enable Nginx Site | `sudo ln -s .../sites-available/... .../sites-enabled/` | Symlink exists fix |
| 28 | Remove Default Site | `sudo rm -f .../sites-enabled/default` | No |
| 29 | Test Nginx Config | `sudo nginx -t` | Nginx syntax error (manual escalation) |
| 30 | Restart Nginx | `sudo systemctl restart nginx` | Port in use fix |
| 31 | Allow Nginx HTTP (UFW) | `sudo ufw allow 'Nginx HTTP'` | No |
| 32 | Allow OpenSSH (UFW) | `sudo ufw allow 'OpenSSH'` | No |
| 33 | Enable Firewall | `sudo ufw enable` | No |
| 34 | Check Firewall Status | `sudo ufw status` | No |
| 35 | Set Home Dir Permission | `sudo chmod +x /home/ubuntu` | No |
| 36 | Set App Dir Permission | `sudo chmod +x /home/ubuntu/<app>` | No |
| 37 | Set .next Dir Permission | `sudo chmod -R 755 /home/ubuntu/<app>/.next` | No |

### 20.2 SCENARIO-02: Fresh Django Deploy

| # | Step Name | Description | Auto-Fixable |
|---|---|---|---|
| 1 | System Update | `sudo apt update` | APT lock fix |
| 2 | System Upgrade | `sudo apt upgrade -y` | APT lock fix |
| 3 | Install Python & Dev Tools | python3-pip, python3-dev, python3-venv, libpq-dev | APT lock fix |
| 4 | Create App Directory | `mkdir <app_folder>` | No |
| 5 | Upload Application Archive | SFTP upload of .tar.gz | Network retry |
| 6 | Extract Archive | `tar -xzvf <archive.tar.gz>` | Archive not found fix |
| 7 | Delete Archive | `rm <archive.tar.gz>` | No |
| 8 | Create Virtual Environment | `python3 -m venv venv` | Venv exists fix |
| 9 | Activate Venv & Install Wheel/Gunicorn | `pip install wheel gunicorn` | Network retry |
| 10 | Install Requirements | `pip install -r requirements.txt` | Network retry / dependency conflict fix |
| 11 | Run Makemigrations | `python manage.py makemigrations` | No |
| 12 | Run Migrate | `python manage.py migrate` | Migration conflict fix |
| 13 | Set Ownership | `sudo chown -R ubuntu:www-data ~/< app>` | Permission fix |
| 14 | Set Permissions | `sudo chmod -R 755 ~/<app>` | No |
| 15 | Write Gunicorn Socket Unit | SFTP write of `gunicorn.socket` systemd file | No |
| 16 | Write Gunicorn Service Unit | SFTP write of `gunicorn.service` systemd file | No |
| 17 | Daemon Reload | `sudo systemctl daemon-reload` | No |
| 18 | Start Gunicorn Socket | `sudo systemctl start gunicorn.socket` | Gunicorn socket fix |
| 19 | Enable Gunicorn Socket | `sudo systemctl enable gunicorn.socket` | No |
| 20 | Check Socket Status | `sudo systemctl status gunicorn.socket` | No |
| 21 | Verify Socket File | `file /run/gunicorn.sock` | No |
| 22 | Install Nginx | `sudo apt install nginx -y` | APT lock fix |
| 23 | Write Nginx Config | SFTP write of Nginx site config file | No |
| 24 | Enable Nginx Site | `sudo ln -s` symlink | Symlink exists fix |
| 25 | Remove Default Site | `sudo rm /etc/nginx/sites-enabled/default` | No |
| 26 | Test Nginx Config | `sudo nginx -t` | Nginx syntax error (manual escalation) |
| 27 | Restart Nginx | `sudo systemctl restart nginx` | Port in use fix |
| 28 | Install UFW | `sudo apt install ufw -y` | APT lock fix |
| 29 | Allow OpenSSH | `sudo ufw allow 'OpenSSH'` | No |
| 30 | Allow Nginx Full | `sudo ufw allow 'Nginx Full'` | No |
| 31 | Enable Firewall | `sudo ufw enable` | No |

### 20.3 SCENARIO-03: NextJS App Update

| # | Step Name | Description | Auto-Fixable |
|---|---|---|---|
| 1 | Stop PM2 Process | `pm2 stop <app_name>` | PM2 process not found fix |
| 2 | Clear App Directory | `rm -rf <app_folder>/{*,.*}` | Permission fix |
| 3 | Upload New Archive | SFTP upload of new .tar.gz | Network retry |
| 4 | Extract New Archive | `tar -xzvf <archive.tar.gz>` | Archive not found fix |
| 5 | Delete Archive | `rm <archive.tar.gz>` | No |
| 6 | Install Dependencies | `yarn install` | Network retry |
| 7 | Start PM2 Process | `pm2 start <app_name>` | PM2 process fix |
| 8 | Restart Nginx | `sudo systemctl restart nginx` | No |

### 20.4 SCENARIO-04: Django App Update

| # | Step Name | Description | Auto-Fixable |
|---|---|---|---|
| 1 | Stop Gunicorn Service | `sudo systemctl stop gunicorn` | Systemd unit not found fix |
| 2 | Clear App Directory | `rm -rf <app_folder>/{*,.*}` | Permission fix |
| 3 | Upload New Archive | SFTP upload of new .tar.gz | Network retry |
| 4 | Extract New Archive | `tar -xzvf <archive.tar.gz>` | Archive not found fix |
| 5 | Delete Archive | `rm <archive.tar.gz>` | No |
| 6 | Activate Venv & Install Requirements | `pip install -r requirements.txt` | Network retry |
| 7 | Run Makemigrations | `python manage.py makemigrations` | No |
| 8 | Run Migrate | `python manage.py migrate` | Migration conflict fix |
| 9 | Daemon Reload | `sudo systemctl daemon-reload` | No |
| 10 | Restart Gunicorn Socket | `sudo systemctl restart gunicorn.socket` | Gunicorn socket fix |
| 11 | Restart Gunicorn Service | `sudo systemctl restart gunicorn` | No |
| 12 | Restart Nginx | `sudo systemctl restart nginx` | No |

---

## 21. Testing Strategy

### 21.1 Unit Tests

Unit tests are organized in a `tests/` directory mirroring the `deploymaster/` structure. Key units to test:

- `ErrorClassifier`: Each `ErrorType` has at least one positive test (real output string that should trigger it) and one negative test (similar output that should not)
- `FixRegistry`: Each fix strategy returns a valid `FixStrategy` object for its registered `ErrorType`
- `KeyConverter`: Tests for PPK v2 and v3, encrypted and unencrypted, RSA and Ed25519
- `Archiver`: Creates a valid `.tar.gz`, respects exclusion patterns, runs progress callback
- `CommandBuilder` functions: Each template function produces the correct interpolated string for a given `AppConfig`
- `ConfigManager`: Read/write/reset operations on a temp config file

### 21.2 Integration Tests

Integration tests (skipped in CI unless an SSH test server is available):

- Full scenario dry-run against a local Docker container running Ubuntu 24.04
- Upload a known test archive and verify extraction
- Run Nginx config write and verify the file contents on the remote
- Verify PM2 starts and is listed correctly

### 21.3 UI Manual Test Checklist

- All four scenario selection cards navigate correctly
- Credentials form pre-populates from last-used config
- Test Connection button responds within 10 seconds
- File pickers open correct dialog types (file vs directory)
- Pre-deploy review shows all fields
- Terminal output scrolls automatically
- Step indicator reflects live step status
- Cancel button halts execution and cleans up SSH connection
- Completion view shows correct per-step statuses
- Log file is written and viewable

---

## 22. Dependencies & Third-Party Libraries

| Library | Version (minimum) | Purpose |
|---|---|---|
| `customtkinter` | 5.2.0 | Modern Tkinter widget set for professional UI |
| `paramiko` | 3.4.0 | SSH and SFTP client implementation |
| `bcrypt` | 4.0.0 | Paramiko dependency for key encryption |
| `cryptography` | 42.0.0 | Paramiko dependency for cryptographic operations |
| `ppk-loader` or custom PPK parser | — | PPK-to-Paramiko key conversion |
| `Pillow` | 10.0.0 | Optional: for loading any icon assets in the UI |

All dependencies are pure Python or have pre-built wheels for Windows. No C compilation is required on the target machine. The tool is intended to be distributed as a compiled executable via PyInstaller.

---

## 23. Known Constraints & Assumptions

### 23.1 Server Assumptions

- The target server runs **Ubuntu 22.04 LTS or 24.04 LTS**
- The default user is `ubuntu` (standard for AWS EC2 Ubuntu AMIs), though this is configurable
- The user has `sudo` privileges without a password prompt, or the tool's password field is used for sudo (the tool prepends `echo '<password>' | sudo -S` to sudo commands if a password is supplied)
- The server has outbound internet access for `apt` and `npm`/`yarn` operations
- Only one NextJS application and one Django application are deployed per server in the standard configuration (Nginx is configured for a single site per scenario run)

### 23.2 Local Environment Assumptions

- The tool runs on Windows 10/11 (primary) or Ubuntu/macOS (secondary)
- Python 3.11 or higher is installed (for PyInstaller distribution, this is bundled)
- The `.ppk` file is PuTTY version 2 or version 3 format
- The `.tar.gz` archive is created from the project root directory, with `package.json` (NextJS) or `manage.py` (Django) at the top level after extraction

### 23.3 Scope Exclusions (Not Handled by v1.0)

- SSL/TLS certificate provisioning (Certbot/Let's Encrypt) is not automated in v1.0
- Multi-site (multiple apps on one server) is not supported in v1.0
- Database provisioning (PostgreSQL installation and user creation) is not automated
- Docker-based deployments are out of scope
- Windows Server targets are not supported
- The tool does not manage environment variables (`.env` files must be manually placed on the server before deployment)
- Rollback to a previous deployment version is not supported in v1.0

---

*Document prepared for DeployMaster v1.0.0 — internal engineering reference.*  
*All scenario pipelines, command templates, and troubleshoot strategies are derived from validated, production-tested deployment references.*
