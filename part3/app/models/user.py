import re
from sqlalchemy.orm import validates
from app import db, bcrypt
from app.models.base_model import BaseModel


class User(BaseModel):
    __tablename__ = 'users'

    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    password = db.Column(db.String(128), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

    def __init__(self, first_name, last_name, email, password,
                 is_admin=False):
        super().__init__()
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self.is_admin = is_admin
        self.hash_password(password)

    @validates('first_name')
    def validate_first_name(self, key, value):
        if not isinstance(value, str) or value.strip() == "":
            raise ValueError("first_name is required")
        if len(value) > 50:
            raise ValueError("first_name must have 50 characters max")
        return value

    @validates('last_name')
    def validate_last_name(self, key, value):
        if not isinstance(value, str) or value.strip() == "":
            raise ValueError("last_name is required")
        if len(value) > 50:
            raise ValueError("last_name must have 50 characters max")
        return value

    @validates('email')
    def validate_email(self, key, value):
        if not isinstance(value, str) or value.strip() == "":
            raise ValueError("email is required")
        if len(value) > 120:
            raise ValueError("email must have 120 characters max")
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", value):
            raise ValueError("email is not valid")
        return value

    @validates('is_admin')
    def validate_is_admin(self, key, value):
        if not isinstance(value, bool):
            raise ValueError("is_admin must be a boolean")
        return value

    def check_password_format(self, password):
        if not isinstance(password, str) or password.strip() == "":
            raise ValueError("password is required")

    def hash_password(self, password):
        """Hashes the password before storing it."""
        self.check_password_format(password)
        self.password = bcrypt.generate_password_hash(password).decode('utf-8')

    def verify_password(self, password):
        """Verifies if the provided password matches the hashed password."""
        return bcrypt.check_password_hash(self.password, password)

    def update(self, data):
        """Same as BaseModel.update, but the password is hashed"""
        data = dict(data)
        password = data.pop('password', None)
        if password is not None:
            # check it first so nothing changes if it is not valid
            self.check_password_format(password)
        super().update(data)
        if password is not None:
            self.hash_password(password)
