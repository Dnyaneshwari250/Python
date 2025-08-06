
import tkinter as tk
from tkinter import messagebox, ttk
import db

def add_book():
    window = tk.Toplevel()
    window.title("Add Book")

    tk.Label(window, text="Title").grid(row=0, column=0)
    title_entry = tk.Entry(window)
    title_entry.grid(row=0, column=1)

    tk.Label(window, text="Author").grid(row=1, column=0)
    author_entry = tk.Entry(window)
    author_entry.grid(row=1, column=1)

    tk.Label(window, text="Genre").grid(row=2, column=0)
    genre_entry = tk.Entry(window)
    genre_entry.grid(row=2, column=1)

    tk.Label(window, text="Quantity").grid(row=3, column=0)
    quantity_entry = tk.Entry(window)
    quantity_entry.grid(row=3, column=1)

    def save_book():
        title = title_entry.get()
        author = author_entry.get()
        genre = genre_entry.get()
        quantity = quantity_entry.get()

        if not title or not quantity:
            messagebox.showerror("Error", "Title and Quantity are required!")
            return

        try:
            quantity = int(quantity)
        except ValueError:
            messagebox.showerror("Error", "Quantity must be an integer")
            return

        conn = db.connect()
        conn.execute("INSERT INTO books (title, author, genre, quantity) VALUES (?, ?, ?, ?)",
                     (title, author, genre, quantity))
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", "Book added successfully!")
        window.destroy()

    tk.Button(window, text="Save", command=save_book).grid(row=4, column=1)

def view_books():
    window = tk.Toplevel()
    window.title("All Books")

    tree = ttk.Treeview(window, columns=("ID", "Title", "Author", "Genre", "Qty"), show="headings")
    tree.heading("ID", text="ID")
    tree.heading("Title", text="Title")
    tree.heading("Author", text="Author")
    tree.heading("Genre", text="Genre")
    tree.heading("Qty", text="Quantity")
    tree.pack(fill=tk.BOTH, expand=True)

    conn = db.connect()
    rows = conn.execute("SELECT * FROM books").fetchall()
    conn.close()

    for row in rows:
        tree.insert("", tk.END, values=row)

def delete_book():
    window = tk.Toplevel()
    window.title("Delete Book")

    tk.Label(window, text="Book ID").grid(row=0, column=0)
    book_id_entry = tk.Entry(window)
    book_id_entry.grid(row=0, column=1)

    def delete():
        book_id = book_id_entry.get()
        if not book_id.isdigit():
            messagebox.showerror("Error", "Book ID must be a number")
            return

        conn = db.connect()
        cur = conn.cursor()
        cur.execute("DELETE FROM books WHERE book_id=?", (book_id,))
        conn.commit()
        conn.close()
        messagebox.showinfo("Deleted", f"Book ID {book_id} deleted")
        window.destroy()

    tk.Button(window, text="Delete", command=delete).grid(row=1, column=1)

def main_window():
    root = tk.Tk()
    root.title("📚 Library Management System")
    root.geometry("500x400")
    root.config(bg="#f0f8ff")

    tk.Label(root, text="Library Management", font=("Arial", 20, "bold"), bg="#f0f8ff").pack(pady=20)

    tk.Button(root, text="➕ Add Book", command=add_book, width=30).pack(pady=10)
    tk.Button(root, text="📄 View Books", command=view_books, width=30).pack(pady=10)
    tk.Button(root, text="🗑️ Delete Book", command=delete_book, width=30).pack(pady=10)

    root.mainloop()

if __name__ == "__main__":
    db.create_tables()
    main_window()
