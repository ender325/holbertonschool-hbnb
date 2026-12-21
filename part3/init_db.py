# Creates the tables and inserts the admin and the amenities
# (the data of sql/insert_data.sql). Run it once: python3 init_db.py
from sqlalchemy import text
from app import create_app, db
from app.models.user import User

app = create_app()

with app.app_context():
    admin = User.query.filter_by(email='admin@hbnb.io').first()
    if admin:
        print("The admin already exists, nothing to do")
    else:
        with open('sql/insert_data.sql') as f:
            lines = [line for line in f if not line.strip().startswith('--')]
        statements = ''.join(lines).split(';')
        for statement in statements:
            if statement.strip():
                db.session.execute(text(statement))
        db.session.commit()
        print("Admin and amenities inserted")
