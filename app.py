from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect("notes.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

@app.route("/", methods=["GET", "POST"])
def home():
    conn = sqlite3.connect("notes.db")
    conn.row_factory = sqlite3.Row

    if request.method == "POST":
        note = request.form.get("note", "").strip()
        if note:
            conn.execute(
                "INSERT INTO notes (content) VALUES (?)",
                (note,)
            )
            conn.commit()

    notes = conn.execute(
        "SELECT * FROM notes ORDER BY id DESC"
    ).fetchall()

    conn.close()
    return render_template("index.html", notes=notes)

@app.route("/delete/<int:note_id>")
def delete(note_id):
    conn = sqlite3.connect("notes.db")
    conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("home"))

@app.route("/edit/<int:note_id>", methods=["GET", "POST"])
def edit(note_id):
    conn = sqlite3.connect("notes.db")
    conn.row_factory = sqlite3.Row

    if request.method == "POST":
        note = request.form.get("note", "").strip()
        if note:
            conn.execute(
                "UPDATE notes SET content = ? WHERE id = ?",
                (note, note_id)
            )
            conn.commit()
        conn.close()
        return redirect(url_for("home"))

    note = conn.execute(
        "SELECT * FROM notes WHERE id = ?", (note_id,)
    ).fetchone()
    conn.close()

    if note is None:
        return redirect(url_for("home"))

    return render_template("edit.html", note=note)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
  
