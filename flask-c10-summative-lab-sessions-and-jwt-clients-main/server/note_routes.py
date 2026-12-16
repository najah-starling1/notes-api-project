from flask import request
from flask_restful import Resource
from flask_jwt_extended import jwt_required, get_jwt_identity

from extensions import db
from models import Note


def get_note_or_error(note_id):
    """Return (note, error_response). Only one of them is not None."""
    note = db.session.get(Note, note_id)
    if not note:
        return None, ({"errors": ["Note not found."]}, 404)
    # The note exists but belongs to someone else
    if note.user_id != int(get_jwt_identity()):
        return None, ({"errors": ["You do not have access to this note."]}, 403)
    return note, None


class NoteList(Resource):
    @jwt_required()
    def get(self):
        user_id = int(get_jwt_identity())
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 10, type=int)

        # Only this user's notes, newest first
        pagination = (
            Note.query.filter_by(user_id=user_id)
            .order_by(Note.created_at.desc())
            .paginate(page=page, per_page=per_page, error_out=False)
        )

        return {
            "notes": [note.to_dict() for note in pagination.items],
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages,
        }, 200

    @jwt_required()
    def post(self):
        data = request.get_json() or {}
        title = data.get("title", "").strip()
        content = data.get("content", "").strip()

        errors = []
        if not title:
            errors.append("Title is required.")
        if not content:
            errors.append("Content is required.")
        if errors:
            return {"errors": errors}, 422

        # The owner always comes from the token, never from the request body
        note = Note(title=title, content=content, user_id=int(get_jwt_identity()))
        db.session.add(note)
        db.session.commit()
        return note.to_dict(), 201


class NoteDetail(Resource):
    @jwt_required()
    def patch(self, note_id):
        note, error = get_note_or_error(note_id)
        if error:
            return error

        data = request.get_json() or {}
        if "title" in data:
            if not data["title"].strip():
                return {"errors": ["Title cannot be empty."]}, 422
            note.title = data["title"].strip()
        if "content" in data:
            if not data["content"].strip():
                return {"errors": ["Content cannot be empty."]}, 422
            note.content = data["content"].strip()

        db.session.commit()
        return note.to_dict(), 200

    @jwt_required()
    def delete(self, note_id):
        note, error = get_note_or_error(note_id)
        if error:
            return error

        db.session.delete(note)
        db.session.commit()
        return {}, 204
