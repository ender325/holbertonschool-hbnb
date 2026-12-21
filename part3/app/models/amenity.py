from sqlalchemy.orm import validates
from app import db
from app.models.base_model import BaseModel


class Amenity(BaseModel):
    __tablename__ = 'amenities'

    name = db.Column(db.String(50), nullable=False, unique=True)

    def __init__(self, name):
        super().__init__()
        self.name = name

    @validates('name')
    def validate_name(self, key, value):
        if not isinstance(value, str) or value.strip() == "":
            raise ValueError("name is required")
        if len(value) > 50:
            raise ValueError("name must have 50 characters max")
        return value
