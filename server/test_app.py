import pytest

from app import create_app
from config import Config
from extensions import db


class TestConfig(Config):
    # Fresh in-memory database so tests never touch app.db
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    JWT_SECRET_KEY = "test-secret-key-that-is-long-enough-123456"


@pytest.fixture
def client():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def signup(client, username="alice", password="secret123"):
    res = client.post("/signup", json={
        "username": username, "password": password,
        "password_confirmation": password,
    })
    return res


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def test_signup_login_me(client):
    res = signup(client)
    assert res.status_code == 201
    assert "token" in res.json

    res = client.post("/login", json={"username": "alice", "password": "secret123"})
    assert res.status_code == 200
    me = client.get("/me", headers=auth(res.json["token"]))
    assert me.status_code == 200
    assert me.json["username"] == "alice"


def test_signup_errors(client):
    signup(client)
    assert signup(client).status_code == 422  # duplicate username
    res = client.post("/signup", json={"username": "x", "password": "123",
                                       "password_confirmation": "456"})
    assert res.status_code == 422


def test_bad_login(client):
    signup(client)
    res = client.post("/login", json={"username": "alice", "password": "wrong"})
    assert res.status_code == 401


def test_routes_need_token(client):
    assert client.get("/me").status_code == 401
    assert client.get("/notes").status_code == 401
    assert client.post("/notes", json={}).status_code == 401
    assert client.get("/notes", headers=auth("garbage")).status_code == 401


def test_crud_and_pagination(client):
    token = signup(client).json["token"]
    for i in range(12):
        res = client.post("/notes", json={"title": f"T{i}", "content": "c"},
                          headers=auth(token))
        assert res.status_code == 201

    page1 = client.get("/notes?page=1&per_page=5", headers=auth(token)).json
    assert len(page1["notes"]) == 5
    assert page1["total"] == 12
    assert page1["pages"] == 3

    note_id = page1["notes"][0]["id"]
    res = client.patch(f"/notes/{note_id}", json={"title": "New"}, headers=auth(token))
    assert res.status_code == 200 and res.json["title"] == "New"

    assert client.delete(f"/notes/{note_id}", headers=auth(token)).status_code == 204
    assert client.get("/notes", headers=auth(token)).json["total"] == 11


def test_create_validation(client):
    token = signup(client).json["token"]
    res = client.post("/notes", json={"title": ""}, headers=auth(token))
    assert res.status_code == 422


def test_users_cannot_touch_each_others_notes(client):
    alice = signup(client, "alice").json["token"]
    bob = signup(client, "bob").json["token"]
    note = client.post("/notes", json={"title": "Private", "content": "mine"},
                       headers=auth(alice)).json

    # Bob sees none of Alice's notes
    assert client.get("/notes", headers=auth(bob)).json["total"] == 0
    # Bob cannot edit or delete it
    assert client.patch(f"/notes/{note['id']}", json={"title": "hax"},
                        headers=auth(bob)).status_code == 403
    assert client.delete(f"/notes/{note['id']}", headers=auth(bob)).status_code == 403
    # Missing note
    assert client.delete("/notes/9999", headers=auth(bob)).status_code == 404
    # Still intact for Alice
    assert client.get("/notes", headers=auth(alice)).json["notes"][0]["title"] == "Private"
