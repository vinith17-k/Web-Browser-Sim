// Web Browser Navigation Simulator - JavaScript
class BrowserSimulator {
    constructor() {
        this.currentPage = "No pages visited yet.";
        this.canGoBack = false;
        this.canGoForward = false;
        this.isDarkMode = false;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadInitialData();
        this.setupKeyboardShortcuts();
        this.loadThemePreference();
    }

    bindEvents() {
        // Navigation buttons
        document.getElementById('backBtn').addEventListener('click', () => this.goBack());
        document.getElementById('forwardBtn').addEventListener('click', () => this.goForward());
        document.getElementById('refreshBtn').addEventListener('click', () => this.refresh());

        // URL input
        document.getElementById('urlInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.visitPage();
            }
        });

        // Visit button
        document.getElementById('visitBtn').addEventListener('click', () => this.visitPage());

        // Bookmark button
        document.getElementById('bookmarkBtn').addEventListener('click', () => this.addBookmark());

        // Theme toggle
        document.getElementById('themeToggle').addEventListener('click', () => this.toggleTheme());
    }

    setupKeyboardShortcuts() {
        document.addEventListener('keydown', (e) => {
            // Ctrl+L: Focus URL bar
            if (e.ctrlKey && e.key === 'l') {
                e.preventDefault();
                document.getElementById('urlInput').focus();
                document.getElementById('urlInput').select();
            }

            // Alt+Left: Go back
            if (e.altKey && e.key === 'ArrowLeft') {
                e.preventDefault();
                this.goBack();
            }

            // Alt+Right: Go forward
            if (e.altKey && e.key === 'ArrowRight') {
                e.preventDefault();
                this.goForward();
            }

            // F5 or Ctrl+R: Refresh
            if (e.key === 'F5' || (e.ctrlKey && e.key === 'r')) {
                e.preventDefault();
                this.refresh();
            }

            // Ctrl+B: Add bookmark
            if (e.ctrlKey && e.key === 'b') {
                e.preventDefault();
                this.addBookmark();
            }

            // Ctrl+D: Toggle theme
            if (e.ctrlKey && e.key === 'd') {
                e.preventDefault();
                this.toggleTheme();
            }
        });
    }

    async visitPage() {
        const urlInput = document.getElementById('urlInput');
        const url = urlInput.value.trim();

        if (!url) {
            this.showToast('Please enter a URL', 'error');
            return;
        }

        this.setLoading(true, `Visiting ${url}...`);

        try {
            const response = await fetch('/api/visit', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ url: url })
            });

            const result = await response.json();

            if (result.success) {
                this.currentPage = result.current_page;
                this.updateUI();
                urlInput.value = '';
                this.showToast('Page loaded successfully!', 'success');
                await this.loadHistory();
            } else {
                this.showToast(result.error, 'error');
            }
        } catch (error) {
            console.error('Error visiting page:', error);
            this.showToast('Failed to visit page', 'error');
        }

        this.setLoading(false, 'Ready');
    }

    async goBack() {
        if (!this.canGoBack) return;

        this.setLoading(true, 'Going back...');

        try {
            const response = await fetch('/api/back', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });

            const result = await response.json();

            if (result.success) {
                this.currentPage = result.current_page;
                this.updateUI();
                this.showToast('Went back', 'success');
                await this.loadHistory();
            } else {
                this.showToast(result.error, 'error');
            }
        } catch (error) {
            console.error('Error going back:', error);
            this.showToast('Failed to go back', 'error');
        }

        this.setLoading(false, 'Ready');
    }

    async goForward() {
        if (!this.canGoForward) return;

        this.setLoading(true, 'Going forward...');

        try {
            const response = await fetch('/api/forward', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });

            const result = await response.json();

            if (result.success) {
                this.currentPage = result.current_page;
                this.updateUI();
                this.showToast('Went forward', 'success');
                await this.loadHistory();
            } else {
                this.showToast(result.error, 'error');
            }
        } catch (error) {
            console.error('Error going forward:', error);
            this.showToast('Failed to go forward', 'error');
        }

        this.setLoading(false, 'Ready');
    }

    async refresh() {
        this.setLoading(true, 'Refreshing...');

        try {
            const response = await fetch('/api/refresh', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });

            const result = await response.json();

            if (result.success) {
                this.showToast('Page refreshed', 'success');
            } else {
                this.showToast(result.error, 'error');
            }
        } catch (error) {
            console.error('Error refreshing:', error);
            this.showToast('Failed to refresh', 'error');
        }

        this.setLoading(false, 'Ready');
    }

    async addBookmark() {
        const url = this.currentPage;
        if (!url || url.startsWith('No pages')) {
            this.showToast('No page to bookmark', 'warning');
            return;
        }

        try {
            const response = await fetch('/api/bookmark/add', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ url: url })
            });

            const result = await response.json();

            if (result.success) {
                this.showToast('Bookmark added!', 'success');
                await this.loadBookmarks();
            } else {
                this.showToast(result.error, 'error');
            }
        } catch (error) {
            console.error('Error adding bookmark:', error);
            this.showToast('Failed to add bookmark', 'error');
        }
    }

    async removeBookmark(url) {
        try {
            const response = await fetch('/api/bookmark/remove', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ url: url })
            });

            const result = await response.json();

            if (result.success) {
                this.showToast('Bookmark removed', 'success');
                await this.loadBookmarks();
            } else {
                this.showToast(result.error, 'error');
            }
        } catch (error) {
            console.error('Error removing bookmark:', error);
            this.showToast('Failed to remove bookmark', 'error');
        }
    }

    async loadBookmarks() {
        try {
            const response = await fetch('/api/bookmarks');
            const data = await response.json();

            const bookmarksList = document.getElementById('bookmarksList');
            bookmarksList.innerHTML = '';

            if (data.bookmarks.length === 0) {
                bookmarksList.innerHTML = `
                    <div class="empty-state">
                        <i class="fas fa-bookmark"></i>
                        <p>No bookmarks yet</p>
                    </div>
                `;
                return;
            }

            data.bookmarks.forEach(url => {
                const bookmarkItem = document.createElement('div');
                bookmarkItem.className = 'bookmark-item fade-in';
                bookmarkItem.innerHTML = `
                    <span class="bookmark-url">${url}</span>
                    <div class="bookmark-actions">
                        <button class="btn btn-small btn-primary" onclick="app.visitBookmark('${url}')">
                            <i class="fas fa-external-link-alt"></i>
                        </button>
                        <button class="btn btn-small btn-secondary" onclick="app.removeBookmark('${url}')">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                `;
                bookmarksList.appendChild(bookmarkItem);
            });
        } catch (error) {
            console.error('Error loading bookmarks:', error);
        }
    }

    async loadHistory() {
        try {
            const response = await fetch('/api/history');
            const data = await response.json();

            const historyList = document.getElementById('historyList');
            historyList.innerHTML = '';

            if (data.history.length === 0) {
                historyList.innerHTML = `
                    <div class="empty-state">
                        <i class="fas fa-history"></i>
                        <p>No pages visited yet</p>
                    </div>
                `;
                return;
            }

            data.history.forEach((url, index) => {
                const historyItem = document.createElement('div');
                historyItem.className = 'history-item fade-in';
                historyItem.innerHTML = `
                    <span class="history-number">${index + 1}</span>
                    <span class="history-url">${url}</span>
                `;
                historyList.appendChild(historyItem);
            });
        } catch (error) {
            console.error('Error loading history:', error);
        }
    }

    visitBookmark(url) {
        document.getElementById('urlInput').value = url;
        this.visitPage();
    }

    async loadInitialData() {
        await this.loadStatus();
        await this.loadBookmarks();
        await this.loadHistory();
    }

    async loadStatus() {
        try {
            const response = await fetch('/api/status');
            const data = await response.json();

            this.currentPage = data.current_page;
            this.canGoBack = data.can_go_back;
            this.canGoForward = data.can_go_forward;
            this.updateUI();
        } catch (error) {
            console.error('Error loading status:', error);
        }
    }

    updateUI() {
        document.getElementById('currentPageText').textContent = this.currentPage;
        document.getElementById('backBtn').disabled = !this.canGoBack;
        document.getElementById('forwardBtn').disabled = !this.canGoForward;
    }

    setLoading(isLoading, statusText) {
        const spinner = document.getElementById('loadingSpinner');
        const statusElement = document.getElementById('statusText');

        if (isLoading) {
            spinner.classList.remove('hidden');
            statusElement.textContent = statusText;
        } else {
            spinner.classList.add('hidden');
            statusElement.textContent = statusText;
        }
    }

    toggleTheme() {
        this.isDarkMode = !this.isDarkMode;
        document.documentElement.setAttribute('data-theme', this.isDarkMode ? 'dark' : 'light');

        const themeBtn = document.getElementById('themeToggle');
        const icon = themeBtn.querySelector('i');
        const text = themeBtn.querySelector('span') || themeBtn;

        if (this.isDarkMode) {
            icon.className = 'fas fa-sun';
            text.textContent = 'Light Mode';
            this.showToast('Switched to dark theme', 'success');
        } else {
            icon.className = 'fas fa-moon';
            text.textContent = 'Dark Mode';
            this.showToast('Switched to light theme', 'success');
        }

        localStorage.setItem('theme', this.isDarkMode ? 'dark' : 'light');
    }

    loadThemePreference() {
        const savedTheme = localStorage.getItem('theme');
        if (savedTheme === 'dark') {
            this.isDarkMode = true;
            document.documentElement.setAttribute('data-theme', 'dark');
            const themeBtn = document.getElementById('themeToggle');
            const icon = themeBtn.querySelector('i');
            icon.className = 'fas fa-sun';
        }
    }

    showToast(message, type = 'info') {
        const toast = document.getElementById('toast');
        const toastMessage = document.getElementById('toastMessage');
        const toastIcon = toast.querySelector('i');

        toastMessage.textContent = message;

        // Set icon based on type
        switch (type) {
            case 'success':
                toastIcon.className = 'fas fa-check-circle';
                toastIcon.style.color = 'var(--success)';
                break;
            case 'error':
                toastIcon.className = 'fas fa-exclamation-circle';
                toastIcon.style.color = 'var(--error)';
                break;
            case 'warning':
                toastIcon.className = 'fas fa-exclamation-triangle';
                toastIcon.style.color = 'var(--warning)';
                break;
            default:
                toastIcon.className = 'fas fa-info-circle';
                toastIcon.style.color = 'var(--text-accent)';
        }

        toast.classList.remove('hidden');
        toast.classList.add('show');

        setTimeout(() => {
            toast.classList.remove('show');
            setTimeout(() => {
                toast.classList.add('hidden');
            }, 300);
        }, 3000);
    }
}

// Initialize the application
const app = new BrowserSimulator();