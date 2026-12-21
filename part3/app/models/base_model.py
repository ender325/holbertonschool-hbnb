import uuid
from datetime import datetime
from app import db


class BaseModel(db.Model):
    __abstract__ = True  # SQLAlchemy does not create a table for BaseModel

    id = db.Column(db.String(36), primary_key=True,
                   default=lambda: str(uuid.uuid4()))
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now,
                           onupdate=datetime.now)

    def __init__(self):
        # so the id and the dates exist before saving in the database
        self.id = str(uuid.uuid4())
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

    def save(self):
        """Update the updated_at timestamp whenever the object is modified"""
        self.updated_at = datetime.now()

    def update(self, data):
        """Update the attributes of the object based on the dictionary"""
        old_values = {}
        try:
            for key, value in data.items():
                if hasattr(self, key):
                    old_values[key] = getattr(self, key)
                    setattr(self, key, value)
        except ValueError:
            # one value was invalid, so put back the ones already changed
            for key, value in old_values.items():
                setattr(self, key, value)
            raise
        self.save()
