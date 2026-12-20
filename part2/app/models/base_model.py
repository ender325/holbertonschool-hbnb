import uuid
from datetime import datetime


class BaseModel:
    def __init__(self):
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
