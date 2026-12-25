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
- **Tailwind CSS** for styling (planned)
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

The home page lists ideas, and each idea has a detail page at
`/ideas/<id>/`. The optional `python manage.py seed` command creates sample
ideas, constellations, references, and connections for the local `demo` user.

Stop the server with `Ctrl+C`. Run `deactivate` to leave the virtual environment.
The included settings are intended for local development, not production.