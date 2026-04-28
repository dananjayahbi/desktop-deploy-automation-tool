"""Root application class and window manager."""

import os
import sys
import customtkinter as ctk
from typing import Optional

from config.config_manager import ConfigManager
from logger.app_logger import AppLogger
from ui.windows.main_window import MainWindow


class App(ctk.CTk):
    """Root application class. Initializes services and main window."""

    def __init__(self):
        super().__init__()

        # Initialize services
        self.config_manager = ConfigManager()
        self.app_logger = AppLogger()

        # Configure window
        ui_settings = self.config_manager.get_ui_settings()
        self.title("DeployMaster - Desktop Deployment Automation")
        self.geometry(f"{ui_settings['window_width']}x{ui_settings['window_height']}")
        self.minsize(900, 600)

        # Set appearance
        ctk.set_appearance_mode(ui_settings.get("appearance_mode", "dark"))
        ctk.set_default_color_theme("dark-blue")

        # Center on screen
        self._center_window()

        # Handle close event
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        # Create main window
        self.main_window = MainWindow(self, config_manager=self.config_manager)
        self.main_window.pack(fill="both", expand=True)

        self.app_logger.info("DeployMaster application started")

    def _center_window(self) -> None:
        """Center the window on the screen."""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.geometry(f"+{x}+{y}")

    def _on_close(self) -> None:
        """Handle application close - cleanup."""
        self.app_logger.info("DeployMaster application shutting down")
        self.destroy()