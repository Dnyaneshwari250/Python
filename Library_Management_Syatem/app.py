import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, session, flash
import db

app = Flask(__name__)
app.secret_key = 'your_secret_key'
db.create_tables()

@app.route('/export')
def export_books():
    conn = db.connect()
    df = pd.read_sql_query("SELECT * FROM books", conn)
    conn.close()
    df.to_csv("books_export.csv", index=False)
    return "✅ Data exported to books_export.csv"


@app.route('/')
def home():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('home.html', username=session['username'], role=session['role'])

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        conn = db.connect()
        try:
            conn.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                         (username, password, role))
            conn.commit()
            flash("✅ Registration successful!")
            return redirect(url_for('login'))
        except:
            flash("❌ Username already exists.")
        finally:
            conn.close()
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = db.connect()
        user = conn.execute("SELECT * FROM users WHERE username=? AND password=?",
                            (username, password)).fetchone()
        conn.close()
        if user:
            session['username'] = user[1]
            session['role'] = user[3]
            flash("✅ Login successful!")
            return redirect(url_for('home'))
        else:
            flash("❌ Invalid credentials.")
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("👋 Logged out.")
    return redirect(url_for('login'))

@app.route('/books')
def view_books():
    if 'username' not in session:
        flash("🔐 Login required.")
        return redirect(url_for('login'))

    conn = db.connect()

    # Get query params
    search = request.args.get('search', '')
    sort = request.args.get('sort', 'book_id')
    page = int(request.args.get('page', 1))
    per_page = 5

    # Build query
    base_query = "SELECT * FROM books"
    params = []

    if search:
        base_query += " WHERE title LIKE ? OR author LIKE ?"
        params += [f'%{search}%', f'%{search}%']

    base_query += f" ORDER BY {sort} LIMIT ? OFFSET ?"
    params += [per_page, (page - 1) * per_page]

    books = conn.execute(base_query, params).fetchall()

    # Count total for pagination
    count_query = "SELECT COUNT(*) FROM books"
    if search:
        count_query += " WHERE title LIKE ? OR author LIKE ?"
        total = conn.execute(count_query, [f'%{search}%', f'%{search}%']).fetchone()[0]
    else:
        total = conn.execute(count_query).fetchone()[0]

    conn.close()

    return render_template("view_books.html",
        books=books,
        search=search,
        sort=sort,
        page=page,
        page_count=(total + per_page - 1) // per_page
    )

@app.route('/add', methods=['GET', 'POST'])
def add_book():
    if session.get('role') != 'admin':
        flash("❌ Access denied.")
        return redirect(url_for('home'))
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        genre = request.form['genre']
        quantity = request.form['quantity']
        conn = db.connect()
        conn.execute("INSERT INTO books (title, author, genre, quantity) VALUES (?, ?, ?, ?)",
                     (title, author, genre, quantity))
        conn.commit()
        conn.close()
        flash("✅ Book added.")
        return redirect(url_for('view_books'))
    return render_template('add_book.html')

@app.route('/update/<int:book_id>', methods=['GET', 'POST'])
def update_book(book_id):
    if session.get('role') != 'admin':
        flash("❌ Access denied.")
        return redirect(url_for('home'))
    conn = db.connect()
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        genre = request.form['genre']
        quantity = request.form['quantity']
        conn.execute("UPDATE books SET title=?, author=?, genre=?, quantity=? WHERE book_id=?",
                     (title, author, genre, quantity, book_id))
        conn.commit()
        conn.close()
        flash("✏️ Book updated.")
        return redirect(url_for('view_books'))
    book = conn.execute("SELECT * FROM books WHERE book_id=?", (book_id,)).fetchone()
    conn.close()
    return render_template('update_book.html', book=book)

@app.route('/delete/<int:book_id>')
def delete_book(book_id):
    if session.get('role') != 'admin':
        flash("❌ Access denied.")
        return redirect(url_for('home'))
    conn = db.connect()
    conn.execute("DELETE FROM books WHERE book_id=?", (book_id,))
    conn.commit()
    conn.close()
    flash("🗑️ Book deleted.")
    return redirect(url_for('view_books'))

@app.route('/dashboard')
def dashboard():
    conn = db.connect()
    data = conn.execute("SELECT genre, COUNT(*) FROM books GROUP BY genre").fetchall()
    conn.close()
    
    genres = [row[0] for row in data]
    genre_counts = [row[1] for row in data]
    
    return render_template("dashboard.html", genres=genres, genre_counts=genre_counts)


# ✅ Start the server
if __name__ == '__main__':
    app.run(debug=True)
