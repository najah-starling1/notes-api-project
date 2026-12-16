from faker import Faker

from app import app
from extensions import db
from models import User, Note

fake = Faker()

with app.app_context():
    print("Clearing old data...")
    Note.query.delete()
    User.query.delete()

    print("Creating users...")
    users = []
    for name in ["alice", "bob", "carol"]:
        user = User(username=name)
        user.password_hash = "password123"  # every seed user uses this password
        users.append(user)
    db.session.add_all(users)
    db.session.commit()

    print("Creating notes...")
    for user in users:
        for _ in range(12):  # 12 notes each so pagination can be tested
            note = Note(
                title=fake.sentence(nb_words=4),
                content=fake.paragraph(nb_sentences=3),
                user_id=user.id,
            )
            db.session.add(note)
    db.session.commit()

    print("Done! Log in with alice / bob / carol and password: password123")
