# Thoughtstellations

Every idea is a star waiting to find its place in the sky. Thoughtstellations
is your own little thoughtmos: a universe for gathering project ideas,
discovering the connections between them, and arranging them into constellations.

Some stars shine on their own; others lead you toward something extraordinary
when you see them together. Dream big, follow the connections, and let your
next project take shape among the stars.

## Tech stack

- **Python** and **Django** for the application
- **SQLite** for the database
- **Tailwind CSS** for styling (loaded from a CDN, so the browser needs internet
  access; suitable for development only)
- **Cytoscape.js** for visualizing idea constellations as graphs (planned)

## Requirements

- Python 3.12 or newer and pip
- Git

The project uses SQLite, so no separate database server is needed.

## Getting started

Clone the repository and enter the project directory:

```sh
git clone https://github.com/kstepniewska-dev/thoughtstellations.git
cd thoughtstellations
```

### Windows (PowerShell)

Create and activate a virtual environment, then install the dependencies:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Initialize the database and start the development server:

```powershell
python manage.py migrate
python manage.py seed
python manage.py runserver
```

### Linux (Bash)

Create and activate a virtual environment, then install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Initialize the database and start the development server:

```bash
python manage.py migrate
python manage.py seed
python manage.py runserver
```

The server runs at http://127.0.0.1:8000/ and the Django admin is available at
http://127.0.0.1:8000/admin/. To create an admin login, run the following in
another terminal with the virtual environment activated:

```sh
python manage.py createsuperuser
```

| Page | Address |
|---|---|
| Home, with a night sky | `/` |
| List of ideas ("My stars") | `/ideas/` |
| New idea form | `/ideas/new/` |
| Idea details | `/ideas/<id>/` |
| Edit an idea | `/ideas/<id>/edit/` |
| Delete an idea (asks for confirmation) | `/ideas/<id>/delete/` |

On an idea's details page you can add it to an existing constellation, create a
new one by name, or remove the idea from a constellation (the constellation
itself is kept). References work the same way: pick an existing one or add a new
one with a title, type and optional URL, and remove it from the idea without
deleting it.

On "My stars" you can search titles and descriptions, and filter the list by
status and constellation.

Deleting an idea only hides it: it stays in the database, and its connections are
hidden with it. To restore it, open the idea in the Django admin, clear the
"Deleted at" field and save.

Until login is implemented, ideas created in the form belong to the local `demo`
user and every idea is visible to every visitor, including ones marked private.
The optional `python manage.py seed` command creates sample ideas,
constellations, references, and connections for the `demo` user.

Stop the server with `Ctrl+C`. Run `deactivate` to leave the virtual environment.
The included settings are intended for local development, not production.