import sqlite3
from datetime import datetime


def create_db():
    with sqlite3.connect("library.db") as conn:
        print("database created successfully")
        cur = conn.cursor()

        cur.execute("""
        CREATE TABLE IF NOT EXISTS books (
            book_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            author TEXT,
            available INTEGER DEFAULT 1
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS members (
            member_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS issues (
            issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER,
            member_id INTEGER,
            issue_date TEXT,
            return_date TEXT,
            status TEXT DEFAULT 'issued',
            fine INTEGER DEFAULT 0
        )
        """)
        




# ------------------ ADD BOOK -----------------
def add_book():
    try:
        title = input("Enter book title: ")
        author = input("Enter author: ")

        with sqlite3.connect("library.db") as conn:
            cur = conn.cursor()
            cur.execute("INSERT INTO books (title, author) VALUES (?, ?)", (title, author))

        print("✅ Book Added!")

    except Exception as e:
        print("Error:", e)


# ------------------- ADD MEMBER -------------------
def add_member():
    try:
        name = input("Enter member name: ")
        phone = input("Enter phone: ")

        with sqlite3.connect("library.db") as conn:
            cur = conn.cursor()
            cur.execute("INSERT INTO members (name, phone) VALUES (?, ?)", (name, phone))

        print("✅ Member Added!")

    except Exception as e:
        print("Error:", e)


# ------------------- ISSUE BOOK -------------------
def issue_book():
    try:
        book_id = int(input("Enter book ID: "))
        member_id = int(input("Enter member ID: "))
        issue_date = datetime.now().strftime("%Y-%m-%d")

        with sqlite3.connect("library.db") as conn:
            cur = conn.cursor()

            cur.execute("SELECT available FROM books WHERE book_id=?", (book_id,))
            book = cur.fetchone()

            if not book:
                print("❌ Book not found!")
                return

            cur.execute("SELECT * FROM members WHERE member_id=?", (member_id,))
            if not cur.fetchone():
                print("❌ Member not found!")
                return

            if book[0] == 1:
                cur.execute("""
                INSERT INTO issues (book_id, member_id, issue_date, status)
                VALUES (?, ?, ?, 'issued')
                """, (book_id, member_id, issue_date))

                cur.execute("UPDATE books SET available=0 WHERE book_id=?", (book_id,))
                print("✅ Book Issued!")
            else:
                print("❌ Book not available!")

    except ValueError:
        print("❌ Invalid input!")
    except Exception as e:
        print("Error:", e)


# ------------------ RETURN BOOK (₹100 AFTER 7 DAYS) ------------------
def return_book():
    try:
        issue_id = int(input("Enter issue ID: "))
        return_date = input("Enter return date (YYYY-MM-DD): ")

        return_dt = datetime.strptime(return_date, "%Y-%m-%d")

        with sqlite3.connect("library.db") as conn:
            cur = conn.cursor()

            cur.execute("""
            SELECT book_id, issue_date FROM issues
            WHERE issue_id=? AND status='issued'
            """, (issue_id,))
            data = cur.fetchone()

            if not data:
                print("❌ Invalid Issue ID or already returned!")
                return

            book_id, issue_date = data
            issue_dt = datetime.strptime(issue_date, "%Y-%m-%d")

            days = (return_dt - issue_dt).days

            # 🔥 FIXED FINE RULE
            fine = 0
            if days > 7:
                fine = 100

            cur.execute("""
            UPDATE issues
            SET return_date=?, status='returned', fine=?
            WHERE issue_id=?
            """, (return_date, fine, issue_id))

            cur.execute("UPDATE books SET available=1 WHERE book_id=?", (book_id,))

            print("✅ Book Returned!")

            if fine > 0:
                print("⚠️ Late return! Fine = ₹100")
            else:
                print("🎉 Returned on time! No fine!")

    except ValueError:
        print("❌ Invalid date format!")
    except Exception as e:
        print("Error:", e)


# ------------------- VIEW BOOKS -------------------
def view_books():
    try:
        with sqlite3.connect("library.db") as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM books")
            books = cur.fetchall()

        print("\n📚 BOOK LIST")
        print("ID | Title | Author | Status")

        for b in books:
            status = "Available" if b[3] == 1 else "Issued"
            print(f"{b[0]} | {b[1]} | {b[2]} | {status}")

    except Exception as e:
        print("Error:", e)


# ------------------ SEARCH BOOK -------------------
def search_book():
    try:
        keyword = input("Enter title/author: ")

        with sqlite3.connect("library.db") as conn:
            cur = conn.cursor()
            cur.execute("""
            SELECT * FROM books
            WHERE title LIKE ? OR author LIKE ?
            """, ('%' + keyword + '%', '%' + keyword + '%'))

            books = cur.fetchall()

        print("\n🔍 SEARCH RESULTS")
        print("ID| Title | Author | Status")
        for b in books:
            status = "Available" if b[3] == 1 else "Issued"
            print(f"{b[0]} | {b[1]} | {b[2]} | {status}")

    except Exception as e:
        print("Error:", e)


# ------------------- VIEW ISSUES -------------------
def view_issues():
    try:
        with sqlite3.connect("library.db") as conn:
            cur = conn.cursor()

            cur.execute("""
            SELECT issues.issue_id, books.title, members.name,
                   issues.issue_date, issues.return_date,
                   issues.status, issues.fine
            FROM issues
            JOIN books ON issues.book_id = books.book_id
            JOIN members ON issues.member_id = members.member_id
            """)

            data = cur.fetchall()

        print("\n📄 ISSUE RECORDS")
        print("ID | Title | Member | Issue | Return | Status | Fine")

        for d in data:
            ret = d[4] if d[4] else "-"
            print(f"{d[0]} | {d[1]} | {d[2]} | {d[3]} | {ret} | {d[5]} | ₹{d[6]}")

    except Exception as e:
        print("Error:", e)


# ------------------- DELETE BOOK -------------------
def delete_book():
    try:
        book_id = int(input("Enter book ID: "))

        with sqlite3.connect("library.db") as conn:
            cur = conn.cursor()

            cur.execute("SELECT available FROM books WHERE book_id=?", (book_id,))
            book = cur.fetchone()

            if not book:
                print("❌ Book not found!")
                return

            if book[0] == 0:
                print("❌ Cannot delete issued book!")
                return

            cur.execute("DELETE FROM books WHERE book_id=?", (book_id,))
            print("✅ Book deleted!")

    except Exception as e:
        print("Error:", e)


# ------------------- DELETE MEMBER -------------------
def delete_member():
    try:
        member_id = int(input("Enter member ID: "))

        with sqlite3.connect("library.db") as conn:
            cur = conn.cursor()

            cur.execute("SELECT * FROM issues WHERE member_id=? AND status='issued'", (member_id,))
            if cur.fetchone():
                print("❌ Member has issued books!")
                return

            cur.execute("DELETE FROM members WHERE member_id=?", (member_id,))
            print("✅ Member deleted!")

    except Exception as e:
        print("Error:", e)


# ------------------- LATE CHECK -------------------
def check_late_returns():
    try:
        with sqlite3.connect("library.db") as conn:
            cur = conn.cursor()

            cur.execute("SELECT issue_id, issue_date FROM issues WHERE status='issued'")
            data = cur.fetchall()

        print("\n⏰ LATE RETURNS (>7 DAYS)")
        for d in data:
            issue_dt = datetime.strptime(d[1], "%Y-%m-%d")
            days = (datetime.now() - issue_dt).days

            if days > 7:
                print(f"Issue ID {d[0]} → Late by {days - 7} days | Fine ₹100")

    except Exception as e:
        print("Error:", e)


# ------------------ MENU ------------------
def menu():
    create_db()

    while True:
        print("\n===== LIBRARY MENU =====")
        print("1. Add Book")
        print("2. Add Member")
        print("3. Issue Book")
        print("4. Return Book")
        print("5. View Books")
        print("6. Search Book")
        print("7. View Issues")
        print("8. Delete Book")
        print("9. Delete Member")
        print("10. Check Late Returns")
        print("11. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            add_book()
        elif choice == "2":
            add_member()
        elif choice == "3":
            issue_book()
        elif choice == "4":
            return_book()
        elif choice == "5":
            view_books()
        elif choice == "6":
            search_book()
        elif choice == "7":
            view_issues()
        elif choice == "8":
            delete_book()
        elif choice == "9":
            delete_member()
        elif choice == "10":
            check_late_returns()
        elif choice == "11":
            print("👋 Goodbye!")
            break
        else:
            print("Invalid choice!")


menu()