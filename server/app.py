from flask import Flask
from flask_restful import Api

from config import Config
from extensions import db, migrate, bcrypt, jwt
from auth_routes import Signup, Login, Me
from note_routes import NoteList, NoteDetail


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    bcrypt.init_app(app)
    jwt.init_app(app)

    # Lets Flask-JWT-Extended's error handlers run (Flask-RESTful would otherwise turn them into 500s)
    app.config["PROPAGATE_EXCEPTIONS"] = True

    # Make JWT errors use the same {"errors": [...]} format as the rest of the API
    @jwt.unauthorized_loader
    def missing_token(reason):
        return {"errors": ["Missing or malformed Authorization header."]}, 401

    @jwt.invalid_token_loader
    def invalid_token(reason):
        return {"errors": ["Invalid token."]}, 401

    @jwt.expired_token_loader
    def expired_token(jwt_header, jwt_payload):
        return {"errors": ["Token has expired. Please log in again."]}, 401

    api = Api(app)
    api.add_resource(Signup, "/signup")
    api.add_resource(Login, "/login")
    api.add_resource(Me, "/me")
    api.add_resource(NoteList, "/notes")
    api.add_resource(NoteDetail, "/notes/<int:note_id>")

    return app


app = create_app()

if __name__ == "__main__":
    app.run(port=5555, debug=True)
