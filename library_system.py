import json
import os
from typing import List
from datetime import datetime

# ------------------------------ FILE PATHS ------------------------------
# All library data is stored inside the /data folder
DATA_FOLDER = "data"
DATA_FILE = os.path.join(DATA_FOLDER, "books.json")
HISTORY_FILE = os.path.join(DATA_FOLDER, "borrow_history.json")
LOANS_FILE = os.path.join(DATA_FOLDER, "loans.json")


# ======================================================================
#                              BOOK CLASS
# ======================================================================
class Book:
    """Represents a single book and its available copies."""

    def __init__(self, book_id: int, title: str, author: str,
                 total_copies: int, available_copies: int = None):

        self.book_id = book_id
        self.title = title
        self.author = author
        self.total_copies = total_copies

        # If available copies not provided, assume all copies are available
        self.available_copies = (
            available_copies if available_copies is not None else total_copies
        )

    def issue(self) -> bool:
        """Decrease available count by 1 if possible."""
        if self.available_copies > 0:
            self.available_copies -= 1
            return True
        return False

    def return_book(self) -> bool:
        """Increase available count by 1 unless already full."""
        if self.available_copies < self.total_copies:
            self.available_copies += 1
            return True
        return False

    def to_dict(self) -> dict:
        """Used when saving book data to JSON."""
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "total_copies": self.total_copies,
            "available_copies": self.available_copies,
        }

    @staticmethod
    def from_dict(data: dict) -> "Book":
        """Convert dictionary back into a Book object."""
        return Book(
            book_id=data["book_id"],
            title=data["title"],
            author=data["author"],
            total_copies=data["total_copies"],
            available_copies=data.get("available_copies", data["total_copies"]),
        )


# ======================================================================
#                           LIBRARY SYSTEM
# ======================================================================
class Library:
    """Main library controller: manages books, loans, and history."""

    def __init__(self):
        self.books: List[Book] = []         # all books stored
        self.current_loans: List[dict] = [] # active borrower → book mapping

        self._ensure_data_folder()
        self.load_data()    # load all books
        self.load_loans()   # load borrower records

    # ------------------------------ SETUP ------------------------------

    def _ensure_data_folder(self):
        """Make sure /data folder exists before saving any files."""
        if not os.path.exists(DATA_FOLDER):
            os.makedirs(DATA_FOLDER)

    def load_data(self):
        """
        Load books from JSON.
        If file doesn't exist, create three sample books.
        """
        if not os.path.exists(DATA_FILE):
            self.books = [
                Book(1, "Clean Code", "Robert C. Martin", 3),
                Book(2, "Introduction to Algorithms", "Cormen et al.", 2),
                Book(3, "Python Crash Course", "Eric Matthes", 4),
            ]
            self.save_data()
            return

        with open(DATA_FILE, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
                self.books = [Book.from_dict(b) for b in data]
            except json.JSONDecodeError:
                # Corrupted or empty file
                self.books = []

    def save_data(self):
        """Save all book records to books.json."""
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump([b.to_dict() for b in self.books], f, indent=4)

    def load_loans(self):
        """Load active borrower-loan data."""
        if not os.path.exists(LOANS_FILE):
            self.current_loans = []
            self.save_loans()
            return

        with open(LOANS_FILE, "r", encoding="utf-8") as f:
            try:
                self.current_loans = json.load(f)
            except json.JSONDecodeError:
                self.current_loans = []

    def save_loans(self):
        """Save active loans back to loans.json."""
        with open(LOANS_FILE, "w", encoding="utf-8") as f:
            json.dump(self.current_loans, f, indent=4)

    def _generate_new_id(self) -> int:
        """Generate next available book ID."""
        if not self.books:
            return 1
        return max(book.book_id for book in self.books) + 1


    # ------------------------------ INTERNAL HELPERS ------------------------------

    def find_book_by_id(self, book_id: int):
        """Return book object with given ID, else None."""
        return next((b for b in self.books if b.book_id == book_id), None)

    def _find_loan(self, book_id: int, borrower: str):
        """
        Find loan entry for this borrower & book.
        This enforces: only the person who borrowed can return.
        """
        borrower_norm = borrower.strip().lower()
        for loan in self.current_loans:
            if loan["book_id"] == book_id and loan["borrower"].lower() == borrower_norm:
                return loan
        return None


    # ======================================================================
    #                        CORE LIBRARY OPERATIONS
    # ======================================================================

    def display_books(self):
        """Print books to console (for CLI mode)."""
        if not self.books:
            print("\nNo books available.")
            return

        print("\n=== Books in Library ===")
        print(f"{'ID':<4} {'Title':<30} {'Author':<20} {'Total':<6} {'Available':<9}")
        print("-" * 75)

        for book in self.books:
            availability = "❌ None" if book.available_copies == 0 else book.available_copies
            print(
                f"{book.book_id:<4} {book.title:<30} {book.author:<20} "
                f"{book.total_copies:<6} {availability:<9}"
            )

        print("-" * 75)

    def add_book(self, title: str, author: str, total_copies: int):
        """Create a new book entry and save it."""
        new_id = self._generate_new_id()
        self.books.append(Book(new_id, title, author, total_copies))
        self.save_data()
        print(f"\nAdded '{title}' (ID {new_id}).")

    def issue_book(self, book_id: int, borrower: str):
        """
        Issue a book if available.
        Also records loan so only that borrower can return it later.
        Returns: (success, message)
        """
        book = self.find_book_by_id(book_id)
        if not book:
            msg = "Book not found."
            print("\n" + msg)
            return False, msg

        if not book.issue():
            msg = "No copies available."
            print("\n" + msg)
            return False, msg

        # Update borrow record
        loan = self._find_loan(book_id, borrower)
        if loan:
            loan["count"] += 1
        else:
            self.current_loans.append(
                {"book_id": book_id, "borrower": borrower.strip(), "count": 1}
            )

        self.save_data()
        self.save_loans()
        self.log_history(f"{borrower} issued '{book.title}' (ID {book_id})")

        msg = f"Issued '{book.title}' to {borrower}."
        print("\n" + msg)
        return True, msg

    def return_book(self, book_id: int, borrower: str):
        """
        Return a book ONLY if this borrower actually borrowed it.
        Prevents others from returning books they did not issue.
        """
        book = self.find_book_by_id(book_id)
        if not book:
            msg = "Book not found."
            print("\n" + msg)
            return False, msg

        loan = self._find_loan(book_id, borrower)
        if not loan or loan["count"] <= 0:
            msg = f"{borrower} has no copy of this book to return."
            print("\n" + msg)
            return False, msg

        if not book.return_book():
            msg = "All copies are already in the library."
            print("\n" + msg)
            return False, msg

        # Reduce loan count
        loan["count"] -= 1
        if loan["count"] <= 0:
            self.current_loans.remove(loan)

        self.save_data()
        self.save_loans()
        self.log_history(f"{borrower} returned '{book.title}' (ID {book_id})")

        msg = f"Book '{book.title}' returned by {borrower}."
        print("\n" + msg)
        return True, msg


    # ------------------------------ SEARCH ------------------------------

    def search_books(self, keyword: str):
        """Find books where keyword appears in title or author."""
        keyword = keyword.lower()
        results = [
            b for b in self.books
            if keyword in b.title.lower() or keyword in b.author.lower()
        ]

        if not results:
            print("\nNo books found.")
            return

        print("\nSearch Results:")
        print(f"{'ID':<4} {'Title':<30} {'Author':<20} {'Available':<9}")
        print("-" * 70)

        for book in results:
            availability = "❌ None" if book.available_copies == 0 else book.available_copies
            print(
                f"{book.book_id:<4} {book.title:<30} {book.author:<20} {availability:<9}"
            )

        print("-" * 70)


    # ------------------------------ DELETE ------------------------------

    def delete_book(self, book_id: int):
        """Delete book and remove all related active loans."""
        book = self.find_book_by_id(book_id)
        if not book:
            print("\nBook not found.")
            return

        self.books.remove(book)
        self.current_loans = [l for l in self.current_loans if l["book_id"] != book_id]

        self.save_data()
        self.save_loans()
        self.log_history(f"Deleted '{book.title}' (ID {book_id})")

        print(f"\nDeleted '{book.title}'.")

    # ------------------------------ SUMMARY ------------------------------

    def show_summary(self):
        """Print overall library statistics."""
        total_titles = len(self.books)
        total_copies = sum(b.total_copies for b in self.books)
        total_available = sum(b.available_copies for b in self.books)
        total_issued = total_copies - total_available

        print("\n===== Summary =====")
        print(f"Titles      : {total_titles}")
        print(f"Total copies: {total_copies}")
        print(f"Available   : {total_available}")
        print(f"Issued      : {total_issued}")
        print("===================")

    # ------------------------------ HISTORY ------------------------------

    def log_history(self, message: str):
        """Append a new event (issue/return/delete) to history log."""
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as file:
                history = json.load(file)
        except Exception:
            history = []

        history.append(
            {"time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "event": message}
        )

        with open(HISTORY_FILE, "w", encoding="utf-8") as file:
            json.dump(history, file, indent=4)

    def show_history(self):
        """Print all logged events to console."""
        if not os.path.exists(HISTORY_FILE):
            print("\nNo history found.")
            return

        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            try:
                history = json.load(file)
            except json.JSONDecodeError:
                print("\nHistory file is empty or corrupted.")
                return

        if not history:
            print("\nNo history found.")
            return

        print("\n===== History =====")
        for h in history:
            print(f"[{h['time']}] {h['event']}")
        print("===================")

    def clear_history(self):
        """Wipe history log (used by GUI and CLI)."""
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, indent=4)
        print("\nBorrow history cleared.")

    # ------------------------------ GUI HELPER ------------------------------

    def get_books_as_dicts(self):
        """Return books as dictionaries for GUI table rendering."""
        return [b.to_dict() for b in self.books]
