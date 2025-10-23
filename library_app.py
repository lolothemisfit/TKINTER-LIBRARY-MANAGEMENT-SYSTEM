import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import datetime

FINE_RATE = 5  # R5 per day

# ---------- Main Application Class ----------
class LibraryApp:
    # Initialize the application
    def __init__(self, root):
        self.root = root
        self.root.title("Library Management System")
        self.root.geometry("900x600")
        self.conn = sqlite3.connect("library.db")
        self.cur = self.conn.cursor()

        # Borrow Book Form
        # Parent frame for the form and its label
        form_container = ttk.Frame(root, )
        form_container.pack(fill="both", expand=True, padx=10, pady=10, side="left")

        # Label above the form
        tk.Label(form_container, text="Borrow Book").pack(pady=10, padx=1)  # 5px below the label

        # Form
        form = ttk.LabelFrame(form_container, text="", padding=10)  # remove duplicate text here
        form.pack(fill="y", expand=True)

        # Form fields
        ttk.Label(form, text="Student Name:").grid(row=0, column=0, sticky="w", pady=10)
        self.student_name = ttk.Entry(form, width=30)
        self.student_name.grid(row=0, column=1, pady=10)

        ttk.Label(form, text="Select Book:").grid(row=1, column=0, sticky="w", pady=10)
        self.book_combo = ttk.Combobox(form, state="readonly", width=28)
        self.book_combo.grid(row=1, column=1, pady=10)

        ttk.Label(form, text="Borrow Date:").grid(row=2, column=0, sticky="w", pady=10)
        self.borrow_date = DateEntry(form, date_pattern="dd/mm/yyyy")
        self.borrow_date.grid(row=2, column=1, pady=10)

        ttk.Label(form, text="Return Date:").grid(row=3, column=0, sticky="w", pady=10)
        self.return_date = DateEntry(form, date_pattern="dd/mm/yyyy")
        self.return_date.grid(row=3, column=1, pady=10)

        # Action buttons
        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=10)

        tk.Button(btn_frame, text="Add", command=self.add_record, bg="green", width=10).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="Delete", command=self.delete_record, bg="red", width=10).grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="Clear", command=self.clear_form, bg="gray", width=10).grid(row=0, column=2, padx=5)

        # Borrowed Books Table + Search
        self.setup_table()

        self.refresh_books()
        self.refresh_table()

    # ---------- Helper functions ----------
    # Refresh available books in the combobox
    def refresh_books(self):
        self.cur.execute("SELECT title FROM books WHERE quantity > 0")
        books = [row[0] for row in self.cur.fetchall()]
        self.book_combo["values"] = books

    # Refresh the borrowed books table
    def refresh_table(self, filter_text=""):
        for i in self.tree.get_children():
            self.tree.delete(i)

        query = """SELECT bb.id, bb.student_name, b.title, bb.borrow_date, bb.return_date, bb.fine
                   FROM borrowed_books bb
                   JOIN books b ON bb.book_id = b.id"""
        if filter_text:
            query += f" WHERE bb.student_name LIKE '%{filter_text}%' OR b.title LIKE '%{filter_text}%'"

        self.cur.execute(query)
        rows = self.cur.fetchall()
        for r in rows:
            color = "red" if r[-1] > 0 else ""
            self.tree.insert("", "end", values=r, tags=(color,))
        self.tree.tag_configure("red", background="#ffcccc")
        self.count_lbl.config(text=f"Total Borrowed Books: {len(rows)}")

    # Setup the table and search bar
    def setup_table(self):
        search_frame = ttk.Frame(self.root)
        search_frame.pack(fill="x", padx=10,pady=5)
        ttk.Label(search_frame, text="Search:").pack(side="left")
        self.search_entry = ttk.Entry(search_frame, width=30)
        self.search_entry.pack(side="left", padx=5, pady=5)
        self.search_entry.bind("<KeyRelease>", lambda e: self.refresh_table(self.search_entry.get()))
        self.count_lbl = ttk.Label(search_frame, text="Total Borrowed Books: 0", font=("Arial", 10, "bold"))
        self.count_lbl.pack(side="right")

        style = ttk.Style()
        style.configure("Treeview.Heading", background="blue", foreground="white", fieldbackground="blue")

        cols = ("ID","Student","Book","Borrow Date","Return Date","Fine")
        
        # Parent frame for table + scrollbar
        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5, side="right")

        # Treeview
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings")
        self.tree.pack(fill="both", expand=True, side="left")  # take full space

        # Configure columns
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, anchor="center", width=120)  # set a width for all columns

        # Vertical scrollbar
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")


    # Add a new borrow record
    def add_record(self):
        name = self.student_name.get().strip()
        book = self.book_combo.get().strip()
        b_date = self.borrow_date.get_date()
        r_date = self.return_date.get_date()

        if not name or not book:
            messagebox.showerror("Error", "Fill all fields")
            return
        if r_date < b_date:
            messagebox.showerror("Error", "Return date cannot be before borrow date")
            return
        if b_date < datetime.today().date():
            messagebox.showerror("Error", "Borrow date cannot be in the past")
            return

        days_late = max((datetime.today().date() - r_date).days, 0)
        fine = days_late * FINE_RATE

        # Check if book exists and quantity available
        self.cur.execute("SELECT id, quantity FROM books WHERE title = ?", (book,))
        result = self.cur.fetchone()
        if not result:
            messagebox.showerror("Error", "Book not found in catalog")
            return
        book_id, qty = result
        if qty <= 0:
            messagebox.showerror("Error", "Book not available")
            return

        # Insert new record (SQLite will auto-assign ID)
        self.cur.execute("""
            INSERT INTO borrowed_books (student_name, book_id, borrow_date, return_date, fine)
            VALUES (?, ?, ?, ?, ?)
        """, (name, book_id, b_date.strftime("%d/%m/%y"), r_date.strftime("%d/%m/%y"), fine))
        self.cur.execute("UPDATE books SET quantity = quantity - 1 WHERE id = ?", (book_id,))
        self.conn.commit()

        messagebox.showinfo("Success", "Book borrowed successfully!")
        self.clear_form()
        self.refresh_books()
        self.refresh_table()


    # Delete a borrow record
    def delete_record(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select a record to delete")
            return
        if not messagebox.askyesno("Confirm", "Delete this record?"):
            return

        item = self.tree.item(selected[0])
        record_id = item["values"][0]      # borrowed_books.id
        book_title = item["values"][2]     # book title

        # Get the book_id from the books table
        self.cur.execute("SELECT id FROM books WHERE title = ?", (book_title,))
        book_id = self.cur.fetchone()[0]

        # Delete the borrow record
        self.cur.execute("DELETE FROM borrowed_books WHERE id = ?", (record_id,))
        # Update the book quantity
        self.cur.execute("UPDATE books SET quantity = quantity + 1 WHERE id = ?", (book_id,))
        self.conn.commit()

        # Resequence IDs to maintain 1, 2, 3... order
        self.resequence_borrowed_ids()

        # Refresh tables
        self.refresh_books()
        self.refresh_table()
        messagebox.showinfo("Deleted", "Record deleted.")

    # Reset borrowed_books IDs to be continuous (1, 2, 3, ...) after a deletion.
    def resequence_borrowed_ids(self):
        # Disable foreign key constraints temporarily
        self.cur.execute("PRAGMA foreign_keys = OFF;")
        self.conn.commit()

        # Copy ordered rows to a temp table
        self.cur.execute("""
            CREATE TEMP TABLE temp_borrowed AS
            SELECT * FROM borrowed_books ORDER BY id;
        """)

        # Clear main table and reset autoincrement counter
        self.cur.execute("DELETE FROM borrowed_books;")
        self.cur.execute("DELETE FROM sqlite_sequence WHERE name='borrowed_books';")

        # Reinsert data (SQLite will assign new sequential IDs)
        self.cur.execute("""
            INSERT INTO borrowed_books (student_name, book_id, borrow_date, return_date, fine)
            SELECT student_name, book_id, borrow_date, return_date, fine FROM temp_borrowed;
        """)

        # Drop temporary table
        self.cur.execute("DROP TABLE temp_borrowed;")
        self.cur.execute("PRAGMA foreign_keys = ON;")
        self.conn.commit()



    # Clear the input form
    def clear_form(self):
        self.student_name.delete(0, tk.END)
        self.book_combo.set("")
        today = datetime.today().date()
        self.borrow_date.set_date(today)
        self.return_date.set_date(today)

if __name__ == "__main__":
    from database_setup import init_db
    init_db() # Ensure DB is initialized
    root = tk.Tk()
    app = LibraryApp(root)
    root.mainloop()
