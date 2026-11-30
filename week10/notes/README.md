# Marker

**CS50 Final Project — a personal note-taking web application**

**Video demo:** [https://youtu.be/1udzgs8GoZo]

## Project description

Marker is a Python web application for writing and organizing personal notes in one simple place. A user can create an account, sign in, and work with notes that belong to that account. Each note has a required title and body. From the signed-in home page, users can scan their saved notes, see a shortened preview of each body, open a note to edit it, create another note, or delete an existing note. The interface is intended to keep the common actions—view, create, edit, and delete—easy to find rather than introduce unnecessary organizational features.

The application uses Flask for request handling and server-side page rendering. Jinja templates generate the HTML, with a shared layout providing the navigation and page structure. Bootstrap supplies responsive layout and component styles, while a small local stylesheet customizes the Marker brand. SQLite stores user accounts and notes on disk. The CS50 SQL library provides a convenient interface for executing parameterized SQL statements against that database.

A typical workflow starts at the login page. New visitors can register with a username and matching password confirmation; the password is stored as a Werkzeug-generated hash rather than plain text. After registration or successful login, Flask records the user's ID in the session and redirects to the notes page. The home route queries notes for that ID only. Creating or editing a note uses a form, and deleting a note uses a browser confirmation followed by a `DELETE` request. Logging out clears the session. If the database has no notes for the current account, the home page displays an empty-state message and a direct way to create the first note.

Marker is deliberately a small, single-user-per-session notes application. Notes are not shared across accounts, and the current interface does not claim to support folders, tags, full-text search, rich-text formatting, file attachments, or synchronization between deployments. It is suitable as a learning project and a foundation for further development, not as a hardened production service without additional configuration and security review.

## Features and implementation

- **Account registration and login:** The application validates that the expected form fields are present, checks password confirmation on registration, rejects duplicate usernames, and verifies submitted passwords against stored hashes.
- **Private note access:** Database lookups and mutations include the active user's ID. This is important: knowing another note's numeric ID should not be enough to read or change it through the implemented routes.
- **Create, read, update, and delete:** The `/notes` route displays a blank form or accepts a new note; `/notes/<note_id>` loads an existing note, updates it, or deletes it according to the request method.
- **Server-rendered pages:** Flask passes data into Jinja templates, which render the notes table, forms, and account pages. Jinja's escaping is used for text inserted into HTML, and the home page truncates long note bodies for easier scanning.
- **Session-backed authentication:** Flask-Session stores session data using the filesystem backend. Protected routes use a decorator that sends signed-out visitors to the login page.
- **Responsive presentation:** Bootstrap handles common layout, navigation, buttons, forms, and tables; `static/styles.css` provides the small brand-specific adjustments.

## File-by-file breakdown

### Application and database files

- **`app.py`** — The Flask application entry point and main controller. It configures filesystem-backed sessions and connects to `marker.db` through `cs50.SQL`. It defines the home, login, logout, registration, and notes routes; validates form input; performs SQL operations; renders templates; and sets response headers to prevent pages from being cached. The notes route supports both collection-level creation and individual-note reading, updating, and deletion.
- **`helpers.py`** — Shared helpers used by the application. `login_required` protects routes by checking for a user ID in the session. `apology` renders the common error page with a supplied message and HTTP status code. The module imports `requests`, although the displayed helper implementations do not call it.
- **`marker.sql`** — SQL setup script describing the database schema. It creates a `users` table with a unique username index, and a `notes` table whose records reference their owner through `user_id`. The foreign key declares cascade deletion so notes can be removed when their associated user is removed, provided SQLite foreign-key enforcement is enabled for that connection.
- **`marker.db`** — The SQLite database file used by the running application. It contains the persistent account and note data. It is a database artifact rather than a source-code file; keep a backup if its contents matter. The application connects to this filename relative to its working directory.
- **`requirements.txt`** — Python dependencies for the project: `cs50`, `Flask`, `Flask-Session`, `pytz`, and `requests`. These are installed into the Python environment before running the app. Some listed packages may not be directly used by the current application code, but they are retained as declared project dependencies.

### Templates

- **`templates/layout.html`** — Shared Jinja page shell. It loads Bootstrap from a CDN, links the local stylesheet, sets the page title, renders the navigation bar according to whether a user is signed in, and defines the main content block extended by other templates. It also includes the project's HTML validation form. The template references `static/favicon.ico` and `static/I_heart_validator.png`, but neither file is present in the scanned workspace; those references can be completed by adding the assets or removed if they are no longer needed.
- **`templates/index.html`** — Signed-in notes listing. It displays the note title, a truncated body preview, edit links, and delete buttons. When the account has no notes, it renders an empty state with a create-note link. Its small JavaScript handler asks for confirmation and sends the deletion request.
- **`templates/edit.html`** — Shared create/edit form. It changes its heading, form action, and submit label based on whether the page is creating a note or editing one, and provides required title and content fields plus cancel and save actions.
- **`templates/login.html`** — Login form containing username and password inputs. It submits its values to the `/login` route using POST.
- **`templates/register.html`** — Account-registration form containing username, password, and password-confirmation inputs. It submits to the registration route using POST.
- **`templates/apology.html`** — Reusable error page. It displays the status/message image generated through the external memegen service using the escaped message prepared by `helpers.py`.

### Static files and generated runtime data

- **`static/styles.css`** — Local stylesheet for the Marker brand name's size and blue color, plus related color classes.
- **`flask_session/`** — Runtime directory used by Flask-Session's filesystem backend to persist session data. Its generated files are not application source and generally should not be manually edited.
- **`__pycache__/`** — Python-generated bytecode cache, if present. It can be regenerated and is not required as source for running the project.

## Design choices and development challenges

The project uses server-rendered Jinja pages instead of a separate frontend framework. For this application's scale, that keeps the flow straightforward: each route receives a request, validates it, reads or changes data, and returns a rendered page or redirect. The shared layout avoids duplicating navigation and document structure across login, registration, listing, error, and note-editing screens. Bootstrap was chosen to make the forms, table, navigation, and responsive layout usable without building a custom component system; the local CSS remains intentionally small.

SQLite fits a compact CS50 project because it requires no separate database server and stores the data in a portable local file. The schema separates account records from note records and associates each note with a user ID. One important implementation challenge is access control at the data layer: every note query and mutation needs to be scoped to the current session's user, not merely to a note ID supplied by the browser. Another is handling several operations through the same `/notes` route. The route distinguishes a collection request from an individual note and uses GET for forms, POST for browser form submissions, and DELETE for the JavaScript delete action.

Authentication also requires care. Registration checks required values and matching confirmation, and password hashes are generated and checked with Werkzeug rather than storing raw passwords. Session state makes it possible to protect note routes and personalize the home page. The notes list presents long content as a shortened preview while the edit form provides a larger writing area, balancing overview with the ability to work on the full note. The empty state is another deliberate detail: a new account should have an obvious next action rather than an unexplained blank table.

## Installation and running

1. Install Python 3 and ensure `pip` is available. Open a terminal in the project directory (the directory containing `app.py` and `marker.sql`). A virtual environment is recommended so the project's packages remain separate from system Python.
2. Create and activate a virtual environment using the command appropriate for your operating system. For example, on Linux or macOS:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   On Windows PowerShell, activation is typically `.venv\\Scripts\\Activate.ps1`.
3. Install the declared dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Make sure a database named `marker.db` exists in the project directory and has the schema in `marker.sql`. If you are setting up a fresh database and the SQLite command-line program is installed, initialize it with:

   ```bash
   sqlite3 marker.db < marker.sql
   ```

   Do not run that initialization over a database containing data you want to keep. The workspace may already include `marker.db`; preserve or back it up before replacing or recreating it. The application expects the filename `marker.db` in its current working directory.
5. Start the Flask development server from that same project directory:

   ```bash
   flask --app app run
   ```

6. Open the local address printed by Flask (commonly `http://127.0.0.1:5000`) in a browser. Register an account, then create and manage notes. Use the navigation's **Log Out** link to end the session.

The built-in Flask server is intended for local development and demonstration. For public deployment, configure an appropriate secret key and production server, review session and request protections, and verify database and static-asset configuration for the deployment environment. The Bootstrap stylesheet/script and the apology image rely on external services, so those parts of the interface require network access.
