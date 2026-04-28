#!/usr/bin/env python3
"""
DeployMaster - Desktop Deployment Automation Tool

Entry point for the application. Initializes the Tkinter root window,
applies CustomTkinter appearance mode and color theme, instantiates
the App class, and starts the main event loop.
"""

import sys
import os

# Ensure the deploymaster package is importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from app import App


def main():
    """Application entry point."""
    # Set appearance mode and theme
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")

    # Create and run the application
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()