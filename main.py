from library_system import Library

# ------------------------------ MENU DISPLAY ------------------------------
def print_menu():
    """Prints the list of available operations for the user."""
    print("\n" + "=" * 40)
    print("   LIBRARY MANAGEMENT SYSTEM   ")
    print("=" * 40)
    print("1. Display all books")
    print("2. Add a new book")
    print("3. Issue a book")
    print("4. Return a book")
    print("5. Search books")
    print("6. Delete a book")
    print("7. Show library summary")
    print("8. View borrow history")
    print("9. Clear borrow history")
    print("0. Exit")
    print("=" * 40)


# ------------------------------ SAFE INTEGER INPUT ------------------------------
def get_int_input(prompt: str) -> int:
    """
    Get a valid integer from the user.
    Keeps asking until a correct number is entered.
    """
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Please enter a valid number.")


# ------------------------------ MAIN APPLICATION LOOP ------------------------------
def main():
    """
    Main controller function.
    Creates the Library object and handles all menu-driven operations.
    """
    library = Library()     # load books, loans, and history

    while True:
        print_menu()
        choice = input("Enter your choice: ").strip()

        # --- 1. Show all books ---
        if choice == "1":
            library.display_books()

        # --- 2. Add new book ---
        elif choice == "2":
            print("\n--- Add New Book ---")
            title = input("Enter book title: ").strip()
            author = input("Enter book author: ").strip()
            total_copies = get_int_input("Enter total number of copies: ")
            library.add_book(title, author, total_copies)

        # --- 3. Issue book ---
        elif choice == "3":
            print("\n--- Issue Book ---")
            library.display_books()
            book_id = get_int_input("Enter book ID to issue: ")
            borrower = input("Enter borrower name: ").strip()
            library.issue_book(book_id, borrower)

        # --- 4. Return book ---
        elif choice == "4":
            print("\n--- Return Book ---")
            library.display_books()
            book_id = get_int_input("Enter book ID to return: ")
            borrower = input("Enter borrower name: ").strip()
            library.return_book(book_id, borrower)

        # --- 5. Search books ---
        elif choice == "5":
            print("\n--- Search Books ---")
            keyword = input("Enter title/author keyword: ").strip()
            library.search_books(keyword)

        # --- 6. Delete a book ---
        elif choice == "6":
            print("\n--- Delete Book ---")
            library.display_books()
            book_id = get_int_input("Enter book ID to delete: ")
            library.delete_book(book_id)

        # --- 7. Summary of library ---
        elif choice == "7":
            print("\n--- Library Summary ---")
            library.show_summary()

        # --- 8. View borrow history ---
        elif choice == "8":
            print("\n--- Borrow History ---")
            library.show_history()

        # --- 9. Clear borrow history (file becomes empty) ---
        elif choice == "9":
            print("\n--- Clear Borrow History ---")
            library.clear_history()

        # --- 0. Exit program ---
        elif choice == "0":
            print("\nExiting Library Management System. Goodbye!")
            break

        # --- Invalid option ---
        else:
            print("Invalid choice. Please select a valid option (0–9).")


# ------------------------------ PROGRAM ENTRY POINT ------------------------------
if __name__ == "__main__":
    main()
