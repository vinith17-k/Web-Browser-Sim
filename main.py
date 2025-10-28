#!/usr/bin/env python3
"""
Entry point for the Web Browser Navigation Simulator.
This script initializes and runs the Tkinter-based GUI application.
"""

import tkinter as tk
from ui import BrowserSimulator

def main():
    """Main function to start the application."""
    root = tk.Tk()
    app = BrowserSimulator(root)
    root.mainloop()

if __name__ == "__main__":
    main()