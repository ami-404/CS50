import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required, lookup, usd

# Configure application
app = Flask(__name__)

# Custom filter
app.jinja_env.filters["usd"] = usd

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///marker.db")


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    """Show portfolio of stocks"""
    #get user notes
    notes = db.execute(
        "SELECT id, title, content FROM notes WHERE user_id = :userId", userId = session["user_id"] 
    )

    return render_template("index.html", notes = notes)



@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")


@app.route("/register", methods=["GET", "POST"])
def register():
    # clear previous session
    session.clear()

    if request.method == "POST":
        #credentials
        if not request.form.get("username"):
            return apology("Username is required", 400)
        elif not request.form.get("password"):
            return apology("Password is required", 400)
        elif not request.form.get("confirmation"):
            return apology("Password not confirmed", 400)
        elif request.form.get("password") != request.form.get("confirmation"):
            return apology("Password don't match", 400)

        # search database for username
        rows = db.execute("SELECT * FROM users WHERE username = ?", request.form.get("username"))

        if len(rows) != 0:
            return apology("Username already taken", 400)

        #register user
        db.execute("INSERT INTO users (username, hash) VALUES (?, ?)", request.form.get("username"), generate_password_hash(request.form.get("password"))) 

        #search for newly registered user
        rows = db.execute("SELECT * FROM users WHERE username = ?", request.form.get("username"))

        # create new session for user
        session["user_id"] = rows[0]["id"]

        return redirect("/")

    else:
        return render_template("register.html")

@app.route("/notes", defaults={"note_id": None}, methods=["GET", "POST"])
@app.route("/notes/<int:note_id>", methods=["GET", "POST", "PATCH", "DELETE"])
@login_required
def notes(note_id):
    # CREATE
    if request.method == "POST" and note_id is None:
        title = request.form.get("title")
        content = request.form.get("content")

        if not title or not content:
            return apology("Title and content are required", 400)

        db.execute(
            "INSERT INTO notes (user_id, title, content) VALUES (:user_id, :title, :content)",
            user_id=session["user_id"],
            title=title,
            content=content
        )
        return redirect("/")

    # READ a form for creating or editing
    if request.method == "GET":
        if note_id is None:
            return render_template(
                "edit.html",
                note={"id": None, "title": "", "content": ""},
                is_new=True
            )

        rows = db.execute(
            "SELECT id, title, content FROM notes WHERE id = :note_id AND user_id = :user_id",
            note_id=note_id,
            user_id=session["user_id"]
        )

        if not rows:
            return apology("Note not found", 404)

        return render_template("edit.html", note=rows[0], is_new=False)

    # UPDATE
    if request.method in ("POST", "PATCH"):
        title = request.form.get("title")
        content = request.form.get("content")

        if not title or not content:
            return apology("Title and content are required", 400)

        db.execute(
            "UPDATE notes SET title = :title, content = :content WHERE id = :note_id AND user_id = :user_id",
            title=title,
            content=content,
            note_id=note_id,
            user_id=session["user_id"]
        )
        return redirect("/")

    # DELETE
    if request.method == "DELETE":
        db.execute(
            "DELETE FROM notes WHERE id = :note_id AND user_id = :user_id",
            note_id=note_id,
            user_id=session["user_id"]
        )
        return redirect("/")

