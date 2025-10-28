import json
import os
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from stack import Stack


class Tooltip:
    """Simple tooltip class for Tkinter widgets."""
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tooltip = None
        widget.bind('<Enter>', self.show_tooltip)
        widget.bind('<Leave>', self.hide_tooltip)

    def show_tooltip(self, event=None):
        x, y, _, _ = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 25
        self.tooltip = tk.Toplevel(self.widget)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")
        label = tk.Label(self.tooltip, text=self.text, background="#ffffe0", relief="solid", borderwidth=1)
        label.pack()

    def hide_tooltip(self, event=None):
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None


class BrowserSimulator:
    """
    Enhanced GUI for the Web Browser Navigation Simulator.
    Adds forward/refresh, bookmarks panel, loading indicator, keyboard shortcuts,
    hover feedback, themes and a responsive layout.
    """

    def __init__(self, root):
        self.root = root
        self.root.title("🕸️ Web Browser Navigation Simulator")
        self.root.geometry("1000x650")
        self.root.minsize(700, 450)

        # Navigation stacks
        self.history_stack = Stack()
        self.forward_stack = Stack()

        # Bookmarks list
        self.bookmarks = []

        # State
        self.current_page = tk.StringVar(value="No pages visited yet.")
        self.status_text = tk.StringVar(value="Ready")
        self.dark_mode = False

        # Apply a modern style
        self.style = ttk.Style(self.root)
        try:
            self.style.theme_use('clam')
        except Exception:
            pass
        # Tweak default fonts and padding for a cleaner look
        default_font = ("Segoe UI", 10)
        bold_font = ("Segoe UI", 10, 'bold')
        self.style.configure('TLabel', font=default_font)
        self.style.configure('TButton', font=default_font, padding=6)
        self.style.configure('TEntry', padding=6)
        self.style.configure('TLabelframe', font=bold_font)
        # Gentle active background for buttons (platform dependent)
        try:
            self.style.map('TButton', background=[('active', '#e6e6e6')])
        except Exception:
            pass

        # Enhanced colors and themes
        self.light_theme = {
            'bg': '#ffffff',
            'fg': '#000000',
            'button_bg': '#f0f0f0',
            'button_fg': '#000000',
            'entry_bg': '#ffffff',
            'entry_fg': '#000000',
            'accent': '#0078d4',
            'hover': '#e6f3ff'
        }
        self.dark_theme = {
            'bg': '#1e1e1e',
            'fg': '#ffffff',
            'button_bg': '#3c3c3c',
            'button_fg': '#ffffff',
            'entry_bg': '#2d2d2d',
            'entry_fg': '#ffffff',
            'accent': '#4fc3f7',
            'hover': '#424242'
        }
        self.current_theme = self.light_theme

        # Build UI
        self.setup_ui()

        # Apply initial theme
        self._apply_theme()

        # Keyboard shortcuts
        self.bind_shortcuts()

    def setup_ui(self):
        # Use a horizontal paned window: left = bookmarks, right = main content
        paned = ttk.Panedwindow(self.root, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)

        # Left: Bookmarks panel with responsive width
        screen_width = self.root.winfo_screenwidth()
        bookmark_width = min(250, max(200, int(screen_width * 0.2)))
        bookmarks_frame = ttk.Frame(paned, width=bookmark_width, padding=(8, 8))
        paned.add(bookmarks_frame, weight=0)

        ttk.Label(bookmarks_frame, text="★ Bookmarks", font=("Segoe UI", 11, 'bold')).pack(anchor=tk.W)
        self.bookmark_listbox = tk.Listbox(bookmarks_frame, activestyle='none', height=20, selectmode=tk.SINGLE,
                                          font=("Segoe UI", 9), relief=tk.FLAT, borderwidth=1)
        self.bookmark_listbox.pack(fill=tk.BOTH, expand=True, pady=(6, 6))
        self.bookmark_listbox.bind('<Double-Button-1>', lambda e: self.open_selected_bookmark())
        self.bookmark_listbox.bind('<Return>', lambda e: self.open_selected_bookmark())
        Tooltip(self.bookmark_listbox, "Double-click or press Enter to open bookmark")

        bookmark_btn_frame = ttk.Frame(bookmarks_frame)
        bookmark_btn_frame.pack(fill=tk.X)
        add_bm = ttk.Button(bookmark_btn_frame, text='➕ Add', command=self.add_bookmark)
        add_bm.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 4))
        Tooltip(add_bm, "Add current page to bookmarks")

        remove_bm = ttk.Button(bookmark_btn_frame, text='➖ Remove', command=self.remove_bookmark)
        remove_bm.pack(side=tk.LEFT, expand=True, fill=tk.X)
        Tooltip(remove_bm, "Remove selected bookmark")

        # Right: Main content
        main_frame = ttk.Frame(paned, padding=(10, 10))
        paned.add(main_frame, weight=1)

        # Top toolbar
        toolbar = ttk.Frame(main_frame)
        toolbar.pack(fill=tk.X, pady=(0, 8))

        # Back/Forward/Refresh with better icons
        self.back_button = ttk.Button(toolbar, text='← Back', command=self.go_back, state=tk.DISABLED)
        self.back_button.pack(side=tk.LEFT, padx=(0, 4))
        Tooltip(self.back_button, "Go back to previous page (Alt+Left)")

        self.forward_button = ttk.Button(toolbar, text='→ Forward', command=self.go_forward, state=tk.DISABLED)
        self.forward_button.pack(side=tk.LEFT, padx=(0, 8))
        Tooltip(self.forward_button, "Go forward to next page (Alt+Right)")

        self.refresh_button = ttk.Button(toolbar, text='🔄 Refresh', command=self.refresh_page)
        self.refresh_button.pack(side=tk.LEFT, padx=(0, 8))
        Tooltip(self.refresh_button, "Refresh current page (Ctrl+R)")

        # URL entry with placeholder
        self.url_entry = ttk.Entry(toolbar, font=("Segoe UI", 10))
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        self.url_entry.bind('<Return>', lambda e: self.visit_page())
        self.url_entry.insert(0, "Enter URL here...")
        self.url_entry.bind('<FocusIn>', self._on_url_focus_in)
        self.url_entry.bind('<FocusOut>', self._on_url_focus_out)
        Tooltip(self.url_entry, "Enter a URL and press Enter to visit (Ctrl+L to focus)")

        visit_btn = ttk.Button(toolbar, text='🌐 Visit', command=self.visit_page)
        visit_btn.pack(side=tk.LEFT, padx=(0, 6))
        Tooltip(visit_btn, "Visit the entered URL (Enter)")

        fav_btn = ttk.Button(toolbar, text='⭐ Add Bookmark', command=self.add_bookmark)
        fav_btn.pack(side=tk.LEFT)
        Tooltip(fav_btn, "Add current page to bookmarks (Ctrl+B)")

        # Loading indicator and status with enhanced styling
        status_frame = ttk.Frame(main_frame, style='Status.TFrame')
        status_frame.pack(fill=tk.X, pady=(4, 0))
        self.progress = ttk.Progressbar(status_frame, mode='indeterminate', length=200)
        self.progress.pack(side=tk.LEFT, padx=(0, 8))
        self.status_label = ttk.Label(status_frame, textvariable=self.status_text, style='Status.TLabel')
        self.status_label.pack(side=tk.LEFT)

        # Current page display with enhanced styling
        current_frame = ttk.Frame(main_frame, style='CurrentPage.TFrame')
        current_frame.pack(fill=tk.X, pady=(8, 6))
        ttk.Label(current_frame, text='📍 Current Page:', font=("Segoe UI", 10, 'bold')).pack(side=tk.LEFT)
        self.current_page_label = ttk.Label(current_frame, textvariable=self.current_page,
                                           font=("Segoe UI", 10, 'bold'), style='CurrentPage.TLabel')
        self.current_page_label.pack(side=tk.LEFT, padx=(8, 0))

        # Main content area with history
        content_frame = ttk.LabelFrame(main_frame, text='📚 Navigation History', padding=8, style='History.TLabelframe')
        content_frame.pack(fill=tk.BOTH, expand=True)

        self.history_text = scrolledtext.ScrolledText(content_frame, wrap=tk.WORD, font=("Consolas", 9),
                                                     relief=tk.FLAT, borderwidth=1)
        self.history_text.pack(fill=tk.BOTH, expand=True)
        self.history_text.insert(tk.END, "No pages visited yet.")
        self.history_text.config(state=tk.DISABLED)
        Tooltip(self.history_text, "View your browsing history")

        # Footer: author and theme toggle with enhanced layout
        footer = ttk.Frame(main_frame, style='Footer.TFrame')
        footer.pack(fill=tk.X, pady=(8, 0))
        author = "👨‍💻 Developed by: Vinit, Haridas, Dharmraj — Roll No: 45"
        ttk.Label(footer, text=author, font=("Segoe UI", 9), style='Footer.TLabel').pack(side=tk.LEFT)
        theme_btn = ttk.Button(footer, text='🌙 Toggle Theme', command=self.toggle_dark_mode, style='Footer.TButton')
        theme_btn.pack(side=tk.RIGHT)
        Tooltip(theme_btn, "Switch between light and dark themes (Ctrl+D)")

        # Hover cues (cursor change and visual feedback)
        widgets_with_hover = [self.back_button, self.forward_button, self.refresh_button, visit_btn, fav_btn, add_bm, remove_bm, theme_btn]
        for w in widgets_with_hover:
            w.bind('<Enter>', lambda e: self._on_hover_enter(e.widget))
            w.bind('<Leave>', lambda e: self._on_hover_leave(e.widget))

        # Add hover effect for URL entry
        self.url_entry.bind('<Enter>', lambda e: self._on_hover_enter(self.url_entry))
        self.url_entry.bind('<Leave>', lambda e: self._on_hover_leave(self.url_entry))

        # Make sure buttons reflect stacks
        self.update_buttons()
        # Prepare bookmarks persistence file and load saved bookmarks
        self._bookmarks_file = os.path.join(os.path.dirname(__file__), 'bookmarks.json')
        self.load_bookmarks()

    # ---------------------- Navigation ----------------------
    def visit_page(self):
        url = self.url_entry.get().strip()
        if not url or url == "Enter URL here...":
            messagebox.showwarning('Warning', 'Please enter a URL.')
            return

        # Simulate navigation: clear forward stack
        self.forward_stack = Stack()

        # Start loading with animation
        self._start_loading(f'🌐 Visiting {url}...')

        # Animate the current page label
        self._animate_page_load()

        # After a short simulated delay, complete navigation
        self.root.after(800, lambda: self._complete_visit(url))

    def _complete_visit(self, url):
        self.history_stack.push(url)
        self.current_page.set(url)
        self.update_history()
        self.update_buttons()
        self.url_entry.delete(0, tk.END)
        self.url_entry.insert(0, "Enter URL here...")
        self._stop_loading('✅ Loaded successfully')
        self._animate_page_complete()

    def go_back(self):
        if self.history_stack.is_empty():
            return

        current = self.history_stack.pop()
        # push current to forward
        self.forward_stack.push(current)

        if self.history_stack.is_empty():
            self.current_page.set('No pages visited yet.')
        else:
            self.current_page.set(self.history_stack.peek())

        self.update_history()
        self.update_buttons()

    def go_forward(self):
        if self.forward_stack.is_empty():
            return
        nxt = self.forward_stack.pop()
        self.history_stack.push(nxt)
        self.current_page.set(nxt)
        self.update_history()
        self.update_buttons()

    def refresh_page(self):
        cur = self.current_page.get()
        if not cur or cur.startswith('No pages'):
            messagebox.showinfo('Info', 'Nothing to refresh.')
            return
        self._start_loading(f'🔄 Refreshing {cur}...')
        self._animate_refresh()
        self.root.after(650, lambda: self._stop_loading('🔄 Refreshed'))

    # ---------------------- History & UI updates ----------------------
    def update_history(self):
        self.history_text.config(state=tk.NORMAL)
        self.history_text.delete(1.0, tk.END)
        if self.history_stack.is_empty():
            self.history_text.insert(tk.END, 'No pages visited yet.')
        else:
            history = self.history_stack.get_all()
            for i, url in enumerate(history, 1):
                self.history_text.insert(tk.END, f'{i}. {url}\n')
        self.history_text.config(state=tk.DISABLED)

    def update_buttons(self):
        # Back button
        if self.history_stack.size() > 0:
            self.back_button.config(state=tk.NORMAL)
        else:
            self.back_button.config(state=tk.DISABLED)

        # Forward button
        if self.forward_stack.size() > 0:
            self.forward_button.config(state=tk.NORMAL)
        else:
            self.forward_button.config(state=tk.DISABLED)

    # ---------------------- Bookmarks ----------------------
    def add_bookmark(self):
        cur = self.current_page.get()
        if not cur or cur.startswith('No pages'):
            # if no current, try url entry
            cur = self.url_entry.get().strip()
        if not cur:
            messagebox.showwarning('Warning', 'No page to bookmark.')
            return
        if cur in self.bookmarks:
            messagebox.showinfo('Info', 'Already bookmarked.')
            return
        self.bookmarks.append(cur)
        self.bookmark_listbox.insert(tk.END, cur)
        self.status_text.set('Bookmark added')
        # persist bookmarks
        try:
            self.save_bookmarks()
        except Exception:
            pass

    def remove_bookmark(self):
        sel = self.bookmark_listbox.curselection()
        if not sel:
            messagebox.showinfo('Info', 'Select a bookmark to remove.')
            return
        idx = sel[0]
        val = self.bookmark_listbox.get(idx)
        self.bookmark_listbox.delete(idx)
        self.bookmarks.remove(val)
        self.status_text.set('Bookmark removed')
        # persist bookmarks
        try:
            self.save_bookmarks()
        except Exception:
            pass

    def open_selected_bookmark(self):
        sel = self.bookmark_listbox.curselection()
        if not sel:
            return
        url = self.bookmark_listbox.get(sel[0])
        # Simulate visiting the bookmark
        self.url_entry.delete(0, tk.END)
        self.url_entry.insert(0, url)
        self.visit_page()

    # ---------------------- Bookmark persistence ----------------------
    def load_bookmarks(self):
        """Load bookmarks from a JSON file (if present)."""
        try:
            if os.path.exists(self._bookmarks_file):
                with open(self._bookmarks_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                if isinstance(data, list):
                    self.bookmarks = data
                    self.bookmark_listbox.delete(0, tk.END)
                    for b in self.bookmarks:
                        self.bookmark_listbox.insert(tk.END, b)
        except Exception as e:
            # Non-fatal: just print the issue to console
            print('Failed to load bookmarks:', e)

    def save_bookmarks(self):
        """Save bookmarks to a JSON file."""
        try:
            with open(self._bookmarks_file, 'w', encoding='utf-8') as f:
                json.dump(self.bookmarks, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print('Failed to save bookmarks:', e)

    # ---------------------- Loading helpers ----------------------
    def _start_loading(self, text='Loading...'):
        self.status_text.set(text)
        try:
            self.progress.start(10)
        except Exception:
            pass

    def _stop_loading(self, text='Ready'):
        try:
            self.progress.stop()
        except Exception:
            pass
        self.status_text.set(text)

    # ---------------------- Shortcuts & Theme ----------------------
    def bind_shortcuts(self):
        root = self.root
        # Focus URL bar
        root.bind('<Control-l>', lambda e: self.url_entry.focus_set())
        root.bind('<Control-L>', lambda e: self.url_entry.focus_set())
        # Navigation
        root.bind('<Control-r>', lambda e: self.refresh_page())
        root.bind('<F5>', lambda e: self.refresh_page())
        root.bind('<Alt-Left>', lambda e: self.go_back())
        root.bind('<Alt-Right>', lambda e: self.go_forward())
        # Bookmarks
        root.bind('<Control-b>', lambda e: self.add_bookmark())
        root.bind('<Control-d>', lambda e: self.toggle_dark_mode())
        # Additional shortcuts
        root.bind('<Control-n>', lambda e: self.url_entry.focus_set())  # New tab simulation
        root.bind('<Control-w>', lambda e: self.root.quit())  # Close window
        root.bind('<Control-q>', lambda e: self.root.quit())  # Quit
        # History navigation with arrow keys
        root.bind('<KeyPress-Left>', lambda e: self._handle_arrow_keys(e, 'left'))
        root.bind('<KeyPress-Right>', lambda e: self._handle_arrow_keys(e, 'right'))
        # Enter key for URL entry
        self.url_entry.bind('<Return>', lambda e: self.visit_page())
        # Escape to clear URL
        root.bind('<Escape>', lambda e: self._clear_url_if_placeholder())

    def toggle_dark_mode(self):
        if self.dark_mode:
            self.current_theme = self.light_theme
            self.dark_mode = False
            self.status_text.set('Switched to light theme')
        else:
            self.current_theme = self.dark_theme
            self.dark_mode = True
            self.status_text.set('Switched to dark theme')
        self._apply_theme()

    def _apply_theme(self):
        # Apply theme to root window
        self.root.configure(bg=self.current_theme['bg'])

        # Configure styles
        self.style.configure('TLabel', background=self.current_theme['bg'], foreground=self.current_theme['fg'])
        self.style.configure('TButton', background=self.current_theme['button_bg'], foreground=self.current_theme['button_fg'])
        self.style.configure('TEntry', fieldbackground=self.current_theme['entry_bg'], foreground=self.current_theme['entry_fg'])
        self.style.configure('TLabelframe', background=self.current_theme['bg'], foreground=self.current_theme['fg'])
        self.style.configure('TLabelframe.Label', background=self.current_theme['bg'], foreground=self.current_theme['fg'])

        # Configure specific widgets
        self.bookmark_listbox.configure(bg=self.current_theme['entry_bg'], fg=self.current_theme['entry_fg'],
                                       selectbackground=self.current_theme['accent'])
        self.history_text.configure(bg=self.current_theme['entry_bg'], fg=self.current_theme['entry_fg'])

        # Configure additional styles for better theme support
        self.style.configure('Status.TLabel', background=self.current_theme['bg'], foreground=self.current_theme['accent'])
        self.style.configure('CurrentPage.TLabel', background=self.current_theme['bg'], foreground=self.current_theme['accent'])
        self.style.configure('Footer.TLabel', background=self.current_theme['bg'], foreground=self.current_theme['fg'])
        self.style.configure('History.TLabelframe', background=self.current_theme['bg'], foreground=self.current_theme['fg'])
        self.style.configure('History.TLabelframe.Label', background=self.current_theme['bg'], foreground=self.current_theme['fg'])

        # Update progress bar colors
        try:
            self.progress.configure(style='TProgressbar')
        except:
            pass

    def _on_hover_enter(self, widget):
        widget.config(cursor='hand2')
        if hasattr(widget, 'configure'):
            try:
                if self.dark_mode:
                    widget.configure(style='Hover.TButton')
                else:
                    widget.configure(style='Hover.TButton')
            except:
                pass

    def _on_hover_leave(self, widget):
        widget.config(cursor='')
        if hasattr(widget, 'configure'):
            try:
                widget.configure(style='TButton')
            except:
                pass

    def _on_url_focus_in(self, event):
        if self.url_entry.get() == "Enter URL here...":
            self.url_entry.delete(0, tk.END)

    def _on_url_focus_out(self, event):
        if not self.url_entry.get():
            self.url_entry.insert(0, "Enter URL here...")

    def _animate_page_load(self):
        """Simple animation for page loading"""
        original_color = self.current_page_label.cget('foreground')
        self.current_page_label.configure(foreground=self.current_theme['accent'])
        self.root.after(400, lambda: self.current_page_label.configure(foreground=original_color))

    def _animate_page_complete(self):
        """Animation when page load completes"""
        original_font = self.current_page_label.cget('font')
        self.current_page_label.configure(font=("Segoe UI", 11, 'bold'))
        self.root.after(300, lambda: self.current_page_label.configure(font=original_font))

    def _animate_refresh(self):
        """Animation for refresh action"""
        original_text = self.refresh_button.cget('text')
        self.refresh_button.configure(text='🔄')
        self.root.after(300, lambda: self.refresh_button.configure(text=original_text))

    def _handle_arrow_keys(self, event, direction):
        """Handle arrow key navigation when URL entry is focused"""
        if self.url_entry.focus_get() == self.url_entry:
            if direction == 'left' and self.history_stack.size() > 0:
                self.go_back()
            elif direction == 'right' and self.forward_stack.size() > 0:
                self.go_forward()
            return 'break'  # Prevent default behavior

    def _clear_url_if_placeholder(self):
        """Clear URL entry if it contains placeholder text"""
        if self.url_entry.get() == "Enter URL here...":
            self.url_entry.delete(0, tk.END)


if __name__ == "__main__":
    root = tk.Tk()
    app = BrowserSimulator(root)
    root.mainloop()