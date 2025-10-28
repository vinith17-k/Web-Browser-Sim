from flask import Flask, render_template, request, jsonify, session
import json
import os
from stack import Stack

app = Flask(__name__)
app.secret_key = 'web_browser_simulator_secret_key'

class WebBrowserSimulator:
    def __init__(self):
        self.history_stack = Stack()
        self.forward_stack = Stack()
        self.bookmarks = []
        self.current_page = "No pages visited yet."
        self.load_bookmarks()

    def visit_page(self, url):
        if not url:
            return {"error": "Please enter a URL."}

        self.forward_stack = Stack()
        self.history_stack.push(url)
        self.current_page = url
        return {"success": True, "current_page": self.current_page}

    def go_back(self):
        if self.history_stack.is_empty():
            return {"error": "No pages to go back to."}

        current = self.history_stack.pop()
        self.forward_stack.push(current)

        if self.history_stack.is_empty():
            self.current_page = "No pages visited yet."
        else:
            self.current_page = self.history_stack.peek()

        return {"success": True, "current_page": self.current_page}

    def go_forward(self):
        if self.forward_stack.is_empty():
            return {"error": "No pages to go forward to."}

        nxt = self.forward_stack.pop()
        self.history_stack.push(nxt)
        self.current_page = nxt
        return {"success": True, "current_page": self.current_page}

    def refresh_page(self):
        if not self.current_page or self.current_page.startswith('No pages'):
            return {"error": "Nothing to refresh."}
        return {"success": True, "message": "Page refreshed"}

    def add_bookmark(self, url=None):
        if not url:
            url = self.current_page
        if not url or url.startswith('No pages'):
            return {"error": "No page to bookmark."}
        if url in self.bookmarks:
            return {"error": "Already bookmarked."}
        self.bookmarks.append(url)
        self.save_bookmarks()
        return {"success": True, "message": "Bookmark added"}

    def remove_bookmark(self, url):
        if url not in self.bookmarks:
            return {"error": "Bookmark not found."}
        self.bookmarks.remove(url)
        self.save_bookmarks()
        return {"success": True, "message": "Bookmark removed"}

    def get_history(self):
        return self.history_stack.get_all()

    def load_bookmarks(self):
        try:
            if os.path.exists('bookmarks.json'):
                with open('bookmarks.json', 'r', encoding='utf-8') as f:
                    data = json.load(f)
                if isinstance(data, list):
                    self.bookmarks = data
        except Exception as e:
            print('Failed to load bookmarks:', e)

    def save_bookmarks(self):
        try:
            with open('bookmarks.json', 'w', encoding='utf-8') as f:
                json.dump(self.bookmarks, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print('Failed to save bookmarks:', e)

# Global simulator instance
simulator = WebBrowserSimulator()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/visit', methods=['POST'])
def visit():
    data = request.get_json()
    url = data.get('url', '').strip()
    result = simulator.visit_page(url)
    return jsonify(result)

@app.route('/api/back', methods=['POST'])
def back():
    result = simulator.go_back()
    return jsonify(result)

@app.route('/api/forward', methods=['POST'])
def forward():
    result = simulator.go_forward()
    return jsonify(result)

@app.route('/api/refresh', methods=['POST'])
def refresh():
    result = simulator.refresh_page()
    return jsonify(result)

@app.route('/api/bookmark/add', methods=['POST'])
def add_bookmark():
    data = request.get_json()
    url = data.get('url', '').strip()
    result = simulator.add_bookmark(url)
    return jsonify(result)

@app.route('/api/bookmark/remove', methods=['POST'])
def remove_bookmark():
    data = request.get_json()
    url = data.get('url', '').strip()
    result = simulator.remove_bookmark(url)
    return jsonify(result)

@app.route('/api/bookmarks', methods=['GET'])
def get_bookmarks():
    return jsonify({"bookmarks": simulator.bookmarks})

@app.route('/api/history', methods=['GET'])
def get_history():
    return jsonify({"history": simulator.get_history()})

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify({
        "current_page": simulator.current_page,
        "can_go_back": not simulator.history_stack.is_empty(),
        "can_go_forward": not simulator.forward_stack.is_empty()
    })

if __name__ == '__main__':
    app.run(debug=True)