# Notes API (Flask + JWT)

## Description

A secure REST API for a personal notes app, built with Flask. Users can sign up,
log in, and create, read, update and delete **their own** notes. Authentication uses
**JWT** (JSON Web Tokens), passwords are hashed with **Flask-Bcrypt**, and no user can
see or change another user's notes.

The API is built to work with the provided React client in `client-with-jwt/`.

**Tech:** Flask, Flask-RESTful, Flask-SQLAlchemy, Flask-Migrate, Flask-Bcrypt, Flask-JWT-Extended, SQLite.

## Project structure

```
server/
├── app.py            # creates the app and registers the routes
├── config.py         # settings (database, secret key)
├── extensions.py     # db, migrate, bcrypt, jwt objects
├── models.py         # User and Note models
├── auth_routes.py    # /signup, /login, /me
├── note_routes.py    # /notes CRUD + pagination
├── seed.py           # example data
├── test_app.py       # automated tests
└── Pipfile
```

## Installation

```bash
cd server
pipenv install
pipenv shell

export FLASK_APP=app.py
flask db upgrade     # creates the database tables (migrations are already included)
python seed.py       # adds example users and notes
```

> If you change the models, create a new migration with `flask db migrate -m "message"` and then `flask db upgrade`.

Seeded users: `alice`, `bob`, `carol`. Password for all: `password123`.

## Run

```bash
cd server
python app.py
```

The API runs on **http://localhost:5555** (the JWT client's proxy points here).

To run the React client in another terminal:

```bash
cd client-with-jwt
npm install
npm start
```

Run the tests with `pytest` (inside `server/`).

## Endpoints

Protected endpoints need this header: `Authorization: Bearer <token>`

Errors always look like `{"errors": ["message"]}`.

### Auth

| Method | Endpoint  | Protected | Description | Success | Errors |
|--------|-----------|-----------|-------------|---------|--------|
| POST | `/signup` | No  | Create an account. Body: `username`, `password`, `password_confirmation`. Returns `{token, user}`. | 201 | 422 (missing/short password, mismatch, username taken) |
| POST | `/login`  | No  | Log in. Body: `username`, `password`. Returns `{token, user}`. | 200 | 401 (wrong credentials) |
| GET  | `/me`     | Yes | Returns the current user. Used by the client to stay logged in on refresh. | 200 | 401 |

Logout is handled by the client by deleting the token from `localStorage`.

### Notes

| Method | Endpoint | Protected | Description | Success | Errors |
|--------|----------|-----------|-------------|---------|--------|
| GET    | `/notes?page=1&per_page=10` | Yes | List **your** notes (newest first), paginated. Returns `notes`, `page`, `per_page`, `total`, `pages`. | 200 | 401 |
| POST   | `/notes`      | Yes | Create a note. Body: `title`, `content`. | 201 | 401, 422 |
| PATCH  | `/notes/<id>` | Yes | Update a note's `title` and/or `content`. | 200 | 401, 403, 404, 422 |
| DELETE | `/notes/<id>` | Yes | Delete a note. | 204 | 401, 403, 404 |

Status codes: `401` = no/invalid/expired token, `403` = the note belongs to another user,
`404` = note does not exist, `422` = invalid data.

### Example

```bash
# log in
curl -X POST localhost:5555/login -H "Content-Type: application/json" \
  -d '{"username": "alice", "password": "password123"}'

# create a note (replace <token>)
curl -X POST localhost:5555/notes -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{"title": "Hello", "content": "My first note"}'
```
## Testing with Postman

1. POST /login with {"username": "alice", "password": "password123"} and copy the token.
2. Add the header Authorization: Bearer <token> to every /notes request.
3. Try GET /notes?page=1&per_page=5, then POST, PATCH and DELETE.