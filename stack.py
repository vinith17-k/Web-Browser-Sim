class Stack:
    """
    A simple stack implementation using a list to manage navigation history.
    Supports push (add URL), pop (remove last URL), peek (view top URL), and check if empty.
    """
    def __init__(self):
        self.items = []

    def push(self, item):
        """Add an item to the top of the stack."""
        self.items.append(item)

    def pop(self):
        """Remove and return the top item from the stack. Returns None if empty."""
        if not self.is_empty():
            return self.items.pop()
        return None

    def peek(self):
        """Return the top item without removing it. Returns None if empty."""
        if not self.is_empty():
            return self.items[-1]
        return None

    def is_empty(self):
        """Check if the stack is empty."""
        return len(self.items) == 0

    def size(self):
        """Return the number of items in the stack."""
        return len(self.items)

    def get_all(self):
        """Return a list of all items in the stack (for history display)."""
        return self.items.copy()