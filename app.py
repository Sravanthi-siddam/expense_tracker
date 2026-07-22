from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

DATABASE = "expenses.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db_connection()

    conn.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category TEXT NOT NULL,
        amount REAL NOT NULL,
        description TEXT,
        date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


create_table()


@app.route("/")
def index():
    conn = get_db_connection()

    expenses = conn.execute(
        "SELECT * FROM expenses ORDER BY date DESC"
    ).fetchall()

    total = conn.execute(
        "SELECT SUM(amount) FROM expenses"
    ).fetchone()[0]

    conn.close()

    if total is None:
        total = 0

    return render_template(
        "index.html",
        expenses=expenses,
        total=total
    )


@app.route("/add", methods=["GET", "POST"])
def add_expense():

    if request.method == "POST":

        category = request.form["category"]
        amount = request.form["amount"]
        description = request.form["description"]

        conn = get_db_connection()

        conn.execute(
            """
            INSERT INTO expenses
            (category, amount, description)
            VALUES (?, ?, ?)
            """,
            (category, amount, description)
        )

        conn.commit()
        conn.close()

        return redirect(url_for("index"))

    return render_template("addexpense.html")


@app.route("/delete/<int:id>")
def delete_expense(id):

    conn = get_db_connection()
    conn.execute(
        "DELETE FROM expenses WHERE id = ?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)