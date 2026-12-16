from flask import request
from flask_restful import Resource
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from sqlalchemy.exc import IntegrityError

from extensions import db
from models import User


class Signup(Resource):
    def post(self):
        data = request.get_json() or {}
        username = data.get("username", "").strip()
        password = data.get("password", "")
        confirmation = data.get("password_confirmation", "")

        # Collect every problem so the frontend can show them all
        errors = []
        if not username:
            errors.append("Username is required.")
        if len(password) < 6:
            errors.append("Password must be at least 6 characters.")
        if password != confirmation:
            errors.append("Password and confirmation do not match.")
        if errors:
            return {"errors": errors}, 422

        user = User(username=username)
        user.password_hash = password  # setter hashes it

        try:
            db.session.add(user)
            db.session.commit()
        except IntegrityError:
            # username column is unique
            db.session.rollback()
            return {"errors": ["Username is already taken."]}, 422

        token = create_access_token(identity=str(user.id))
        return {"token": token, "user": user.to_dict()}, 201


class Login(Resource):
    def post(self):
        data = request.get_json() or {}
        user = User.query.filter_by(username=data.get("username", "")).first()

        # Same message for wrong username or wrong password (don't leak which one)
        if not user or not user.authenticate(data.get("password", "")):
            return {"errors": ["Invalid username or password."]}, 401

        token = create_access_token(identity=str(user.id))
        return {"token": token, "user": user.to_dict()}, 200


class Me(Resource):
    @jwt_required()
    def get(self):
        user = db.session.get(User, int(get_jwt_identity()))
        if not user:
            return {"errors": ["User not found."]}, 404
        return user.to_dict(), 200
