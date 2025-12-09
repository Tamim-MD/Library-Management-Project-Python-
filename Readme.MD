# Library Management System (Python)

A simple yet elegant **Library Management System** built with Python, featuring both a command-line interface and a modern Tkinter GUI. Data is stored in JSON files for easy persistence and portability.

## Features

- ✅ **Dual Interface** – Console (CLI) and Tkinter GUI versions
- ✅ **Book Management** – Add, view, search, and delete books
- ✅ **Loan Tracking** – Issue and return books with borrower information
- ✅ **Access Control** – Only the actual borrower can return their book
- ✅ **Library Analytics** – View summary statistics (total, available, issued copies)
- ✅ **Audit Trail** – Complete borrow history with issue/return/delete logs
- ✅ **Persistent Storage** – JSON-based file system (no database required)

---

## Team Members & Responsibilities

**Group- 10 -Team PHQ**

| Member | Contributions |
|--------|---|
| **Tamim MD** | Designed overall project structure; implemented core logic for books, loans, and history; connected CLI and GUI with shared backend |
| **Sourav MD Shariful** | Helped design and test all core features; implemented search, summary, and delete functionality; validated edge cases (no books, no history, invalid IDs) |
| **Fahad MD Mainuddin** | Designed GUI layout, button styling, icons, and color scheme; prepared sample data; tested end-to-end workflows; authored documentation |

---

## Project Structure

```
project/
├── data/
│   ├── books.json              # Book catalog
│   ├── loans.json              # Active borrower loans
│   └── borrow_history.json     # Complete audit log
├── library_system.py           # Core backend logic
├── main.py                     # CLI application
├── gui.py                      # Tkinter GUI application
└── Readme.MD                   # This file
```

---

## Getting Started

### Prerequisites

- **Python 3.10+** (tested with Python 3.13)
- Standard library only – no external dependencies required
- Uses: `tkinter`, `json`, `os`, `datetime`, `typing`

### Running the CLI Version

```bash
python main.py
```

Navigate through the numbered menu (1–9) to manage your library. Press `0` to exit.

### Running the GUI Version

```bash
python gui.py
```

Access all features through an intuitive dashboard with organized buttons for:
- **Book Operations** – Add, Delete, View Books
- **Borrowing** – Issue & Return books
- **Information** – Library Summary & Search
- **Maintenance** – View & Clear History

---

## Data Files

| File | Purpose |
|------|---------|
| `books.json` | Stores all books with their metadata and available copy count |
| `loans.json` | Tracks current active loans (book ID, borrower name, quantity) |
| `borrow_history.json` | Maintains complete audit log of all transactions |

> **Note:** All data is stored in plain JSON format for easy inspection and backup.

---

## How It Works

1. **Add Books** – Register new titles with quantity and details
2. **Issue Books** – Record when a borrower takes a book
3. **Return Books** – Only the original borrower can return their copy
4. **View History** – Track all library transactions with timestamps
5. **Clear History** – Remove old records (available from GUI)

---

## Future Enhancements

- 📋 Member management (student/patron IDs)
- 📅 Due dates and fine calculation
- 📊 Report export (PDF/CSV)
- 🎨 Dark mode theme support
- 📱 Advanced search filters

---

## License & Notes

This project is developed as part of the Application of Programming Language-P course. All code uses Python standard library only for maximum compatibility and simplicity.