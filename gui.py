import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import os

from library_system import Library  # reuse backend logic

# Path to the history file used by both CLI and GUI
HISTORY_FILE = "data/borrow_history.json"


class LibraryDashboard(tk.Tk):
    """Colorful dashboard-style GUI for the Library Management System."""

    def __init__(self):
        super().__init__()

        # --- Window basic setup ---
        self.title("Library Management System - Dashboard")
        self.geometry("900x550")
        self.minsize(800, 450)

        # Connect to backend logic
        self.library = Library()

        # Global background color
        self.base_bg = "#e3f2fd"
        self.configure(bg=self.base_bg)

        # These are set in _create_dashboard_panel()
        self.shadow = None           # grey shadow behind the main card
        self.panel = None            # main white dashboard card
        self.panel_hovered = False   # track hover state for card glow

        # Build full UI
        self._create_header()
        self._create_dashboard_panel()
        self._create_status_bar()

        # Track mouse movement to detect when user is hovering over the card
        self.bind("<Motion>", self._on_mouse_move)

    # ------------------------------------------------------------------
    #                             HEADER
    # ------------------------------------------------------------------
    def _create_header(self):
        """Top blue bar with app title and subtitle."""
        header_frame = tk.Frame(self, bg="#1f3b57")
        header_frame.place(relx=0, rely=0, relwidth=1, height=85)

        title_label = tk.Label(
            header_frame,
            text="📚  LIBRARY MANAGEMENT SYSTEM",
            font=("Segoe UI", 22, "bold"),
            fg="white",
            bg="#1f3b57",
        )
        title_label.pack(pady=(10, 0))

        subtitle_label = tk.Label(
            header_frame,
            text="Dashboard • Manage books, issues, returns and history",
            font=("Segoe UI", 11),
            fg="#cfd8dc",
            bg="#1f3b57",
        )
        subtitle_label.pack()

    # ------------------------------------------------------------------
    #                       DASHBOARD PANEL (CENTER CARD)
    # ------------------------------------------------------------------
    def _create_dashboard_panel(self):
        """Center card with colorful buttons and hover shadow effect."""

        # Shadow frame to fake a drop-shadow under the white panel
        self.shadow = tk.Frame(self, bg="#b0bec5")
        self.shadow.place(relx=0.5, rely=0.57, anchor="center", width=580, height=350)

        # Main white panel that holds the dashboard buttons
        self.panel = tk.Frame(self, bg="#ffffff")
        self.panel.place(relx=0.5, rely=0.55, anchor="center", width=580, height=350)

        panel_title = tk.Label(
            self.panel,
            text="Dashboard",
            font=("Segoe UI", 15, "bold"),
            bg="#ffffff",
            fg="#263238",
        )
        panel_title.pack(pady=(15, 6))

        buttons_frame = tk.Frame(self.panel, bg="#ffffff")
        buttons_frame.pack(pady=10)

        # Helper to create a colorful button with icon + hover color
        def make_btn(text, color, hover_color, command, row, col):
            btn = tk.Button(
                buttons_frame,
                text=text,
                font=("Segoe UI", 11, "bold"),
                bg=color,
                fg="white",
                activebackground=hover_color,
                activeforeground="white",
                relief=tk.FLAT,
                bd=0,
                padx=20,
                pady=10,
                cursor="hand2",
                command=command,
            )

            # Simple hover effect for individual button
            def on_enter(_):
                btn.config(bg=hover_color)

            def on_leave(_):
                btn.config(bg=color)

            btn.bind("<Enter>", on_enter)
            btn.bind("<Leave>", on_leave)

            btn.grid(row=row, column=col, padx=18, pady=16, ipadx=8, ipady=5, sticky="nsew")

        # Row 1
        make_btn("➕ Add Book",    "#43A047", "#66BB6A", self.add_book,        row=0, col=0)
        make_btn("🗑 Delete Book", "#E53935", "#EF5350", self.delete_book,     row=0, col=1)
        make_btn("📚 Books List",  "#1E88E5", "#42A5F5", self.open_books_list, row=0, col=2)

        # Row 2
        make_btn("📤 Issue Book",  "#FB8C00", "#FFB74D", self.issue_book,      row=1, col=0)
        make_btn("📥 Return Book", "#8E24AA", "#AB47BC", self.return_book,     row=1, col=1)
        make_btn("📊 Summary",     "#00897B", "#26A69A", self.show_summary,    row=1, col=2)

        # Row 3
        make_btn("🕒 History",      "#6D4C41", "#8D6E63", self.show_history,   row=2, col=0)
        make_btn("🔍 Search Books", "#3949AB", "#5C6BC0", self.search_books,  row=2, col=1)
        make_btn("🚪 Exit",         "#546E7A", "#78909C", self.destroy,       row=2, col=2)

        # Make grid expand nicely inside the panel
        for r in range(3):
            buttons_frame.rowconfigure(r, weight=1)
        for c in range(3):
            buttons_frame.columnconfigure(c, weight=1)

    # --- Panel hover helpers ---

    def _set_panel_hover(self, hover: bool):
        """Visually highlight dashboard card when mouse is over it."""
        if hover:
            self.panel.config(bg="#fdfdfd")
            self.shadow.config(bg="#90a4ae")
        else:
            self.panel.config(bg="#ffffff")
            self.shadow.config(bg="#b0bec5")

    def _on_mouse_move(self, event):
        """
        Check if the mouse is inside the dashboard card.
        If yes, apply hover effect to the panel + shadow.
        """
        if self.panel is None:
            return

        px = self.panel.winfo_rootx()
        py = self.panel.winfo_rooty()
        pw = self.panel.winfo_width()
        ph = self.panel.winfo_height()

        inside = px <= event.x_root <= px + pw and py <= event.y_root <= py + ph

        if inside and not self.panel_hovered:
            self.panel_hovered = True
            self._set_panel_hover(True)
        elif not inside and self.panel_hovered:
            self.panel_hovered = False
            self._set_panel_hover(False)

    # ------------------------------------------------------------------
    #                           STATUS BAR
    # ------------------------------------------------------------------
    def _create_status_bar(self):
        """Bottom bar that shows the last action performed."""
        status_frame = tk.Frame(self, bg="#eceff1")
        status_frame.pack(side=tk.BOTTOM, fill=tk.X)

        self.status_label = tk.Label(
            status_frame,
            text="Ready.",
            font=("Segoe UI", 9),
            bg="#eceff1",
            fg="#455a64",
            anchor="w",
        )
        self.status_label.pack(fill=tk.X, padx=10, pady=3)

    def _set_status(self, text: str):
        """Update text in the status bar."""
        self.status_label.config(text=text)

    # ------------------------------------------------------------------
    #                         CORE OPERATIONS
    # ------------------------------------------------------------------
    def add_book(self):
        """Prompt user for book info and create a new record."""
        title = simpledialog.askstring("Add Book", "Enter book title:", parent=self)
        if not title:
            return

        author = simpledialog.askstring("Add Book", "Enter author name:", parent=self)
        if not author:
            return

        total = simpledialog.askinteger(
            "Add Book", "Enter total copies:", parent=self, minvalue=1
        )
        if not total:
            messagebox.showwarning("Add Book", "Invalid number of copies.")
            return

        self.library.add_book(title, author, total)
        messagebox.showinfo("Add Book", f"Book '{title}' added.")
        self._set_status(f"Added book: {title}")

    def issue_book(self):
        """Issue a book to a borrower using backend validation."""
        book_id = simpledialog.askinteger(
            "Issue Book", "Enter book ID:", parent=self, minvalue=1
        )
        if not book_id:
            return

        borrower = simpledialog.askstring(
            "Issue Book", "Enter borrower name:", parent=self
        )
        if not borrower:
            return

        success, msg = self.library.issue_book(book_id, borrower)
        if success:
            messagebox.showinfo("Issue Book", msg)
            self._set_status(f"Issued book ID {book_id} to {borrower}")
        else:
            messagebox.showerror("Issue Book", msg)

    def return_book(self):
        """Return a book – only allowed if this borrower actually borrowed it."""
        book_id = simpledialog.askinteger(
            "Return Book", "Enter book ID:", parent=self, minvalue=1
        )
        if not book_id:
            return

        borrower = simpledialog.askstring(
            "Return Book", "Enter borrower name:", parent=self
        )
        if not borrower:
            return

        success, msg = self.library.return_book(book_id, borrower)
        if success:
            messagebox.showinfo("Return Book", msg)
            self._set_status(f"Returned book ID {book_id} from {borrower}")
        else:
            messagebox.showerror("Return Book", msg)

    def delete_book(self):
        """Delete a book record permanently (and remove related loans)."""
        book_id = simpledialog.askinteger(
            "Delete Book", "Enter book ID:", parent=self, minvalue=1
        )
        if not book_id:
            return

        confirm = messagebox.askyesno(
            "Delete Book", f"Are you sure you want to delete book ID {book_id}?"
        )
        if not confirm:
            return

        self.library.delete_book(book_id)
        self._set_status(f"Deleted book ID {book_id}")

    def search_books(self):
        """Search by keyword and show results in a table window."""
        keyword = simpledialog.askstring(
            "Search Books", "Enter title/author keyword:", parent=self
        )
        if not keyword:
            return

        keyword_lower = keyword.lower()
        all_books = self.library.get_books_as_dicts()

        results = [
            b
            for b in all_books
            if keyword_lower in b["title"].lower()
            or keyword_lower in b["author"].lower()
        ]

        if not results:
            messagebox.showinfo("Search Books", "No matching books found.")
            self._set_status(f"Search: no results for '{keyword}'")
            return

        # Results table in a new window
        win = tk.Toplevel(self)
        win.title(f"Search Results for '{keyword}'")
        win.geometry("650x350")

        frame = ttk.Frame(win, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)

        columns = ("id", "title", "author", "total", "available")
        tree = ttk.Treeview(frame, columns=columns, show="headings")

        tree.heading("id", text="ID")
        tree.heading("title", text="Title")
        tree.heading("author", text="Author")
        tree.heading("total", text="Total")
        tree.heading("available", text="Available")

        tree.column("id", width=40, anchor="center")
        tree.column("title", width=260)
        tree.column("author", width=160)
        tree.column("total", width=60, anchor="center")
        tree.column("available", width=80, anchor="center")

        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        for b in results:
            available = "❌ None" if b["available_copies"] == 0 else b["available_copies"]
            tree.insert(
                "",
                tk.END,
                values=(
                    b["book_id"],
                    b["title"],
                    b["author"],
                    b["total_copies"],
                    available,
                ),
            )

        self._set_status(f"Search: {len(results)} result(s) for '{keyword}'")

    def show_summary(self):
        """Show library statistics in a simple message box."""
        books = self.library.books
        if not books:
            messagebox.showinfo("Summary", "No books in the library.")
            return

        total_titles = len(books)
        total_copies = sum(b.total_copies for b in books)
        total_available = sum(b.available_copies for b in books)
        total_issued = total_copies - total_available

        text = (
            f"Total titles   : {total_titles}\n"
            f"Total copies   : {total_copies}\n"
            f"Available      : {total_available}\n"
            f"Issued         : {total_issued}"
        )
        messagebox.showinfo("Library Summary", text)
        self._set_status("Summary viewed")

    # ------------------------------------------------------------------
    #                           HISTORY WINDOW
    # ------------------------------------------------------------------
    def show_history(self):
        """Open history window with option to clear all records."""
        if not os.path.exists(HISTORY_FILE):
            messagebox.showinfo("History", "No history found.")
            return

        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                raw = f.read()
        except Exception as e:
            messagebox.showerror("Error", f"Could not open history file.\n\n{e}")
            return

        win = tk.Toplevel(self)
        win.title("Borrow History")
        win.geometry("550x380")

        # Text area for showing JSON history contents
        top_frame = ttk.Frame(win, padding=5)
        top_frame.pack(fill=tk.BOTH, expand=True)

        txt = tk.Text(top_frame, wrap=tk.WORD, font=("Consolas", 9))
        txt.pack(fill=tk.BOTH, expand=True)

        if not raw.strip():
            txt.insert(tk.END, "No history records.")
        else:
            txt.insert(tk.END, raw)

        txt.config(state=tk.DISABLED)

        # Bottom frame with "Clear History" button
        btn_frame = ttk.Frame(win, padding=5)
        btn_frame.pack(fill=tk.X)

        def clear_and_refresh():
            """Clear history file and refresh the text box."""
            if not messagebox.askyesno(
                "Clear History", "Are you sure you want to clear all history records?"
            ):
                return
            self.library.clear_history()
            txt.config(state=tk.NORMAL)
            txt.delete("1.0", tk.END)
            txt.insert(tk.END, "No history records.")
            txt.config(state=tk.DISABLED)
            self._set_status("History cleared")

        clear_btn = ttk.Button(btn_frame, text="Clear History", command=clear_and_refresh)
        clear_btn.pack(side=tk.RIGHT)

        self._set_status("History opened")

    # ------------------------------------------------------------------
    #                       BOOK LIST (TABLE VIEW)
    # ------------------------------------------------------------------
    def open_books_list(self):
        """Open a table view of all books in the system."""
        list_win = tk.Toplevel(self)
        list_win.title("Books List")
        list_win.geometry("700x400")

        frame = ttk.Frame(list_win, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)

        columns = ("id", "title", "author", "total", "available")
        tree = ttk.Treeview(frame, columns=columns, show="headings")

        tree.heading("id", text="ID")
        tree.heading("title", text="Title")
        tree.heading("author", text="Author")
        tree.heading("total", text="Total")
        tree.heading("available", text="Available")

        tree.column("id", width=40, anchor="center")
        tree.column("title", width=260)
        tree.column("author", width=160)
        tree.column("total", width=60, anchor="center")
        tree.column("available", width=80, anchor="center")

        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Fill table with current book data
        for b in self.library.get_books_as_dicts():
            available = "❌ None" if b["available_copies"] == 0 else b["available_copies"]
            tree.insert(
                "",
                tk.END,
                values=(
                    b["book_id"],
                    b["title"],
                    b["author"],
                    b["total_copies"],
                    available,
                ),
            )

        self._set_status("Books list opened")


# ----------------------------------------------------------------------
#                        ENTRY POINT FOR GUI VERSION
# ----------------------------------------------------------------------
if __name__ == "__main__":
    app = LibraryDashboard()
    app.mainloop()
