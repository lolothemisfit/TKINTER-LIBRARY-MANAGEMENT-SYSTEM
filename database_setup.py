import sqlite3

def init_db():
    # Connect to SQLite database (or create it if it doesn't exist)
    conn = sqlite3.connect("library.db")
    cur = conn.cursor()

    # Books table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            quantity INTEGER NOT NULL
        )
    """)

    # Borrowed books table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS borrowed_books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT NOT NULL,
            book_id INTEGER,
            borrow_date TEXT,
            return_date TEXT,
            fine REAL DEFAULT 0,
            FOREIGN KEY(book_id) REFERENCES books(id)
        )
    """)

    # Insert sample borrowed books data if none exist
    cur.execute("SELECT COUNT(*) FROM borrowed_books")
    if cur.fetchone()[0] == 0:
        sample_borrowed = [
            ("Alice", 1, "01/09/23", "10/09/23", 0),
            ("Bob", 2, "05/09/23", "15/09/23", 5),
        ]
        cur.executemany("""
            INSERT INTO borrowed_books (student_name, book_id, borrow_date, return_date, fine)
            VALUES (?,?,?,?,?)
        """, sample_borrowed)
        conn.commit()

    # Insert sample data if none exist
    cur.execute("SELECT COUNT(*) FROM books")
    if cur.fetchone()[0] == 0:
        sample_books = [
            ("Python Crash Course", 5),
            ("Clean Code", 3),
            ("Data Science Handbook", 2),
            ("Artificial Intelligence Basics", 4),
            ("Software Engineering Essentials", 6),
        ]
        cur.executemany("INSERT INTO books (title, quantity) VALUES (?, ?)", sample_books)
        conn.commit()

    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")
