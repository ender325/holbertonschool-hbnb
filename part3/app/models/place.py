from sqlalchemy.orm import validates
from app import db
from app.models.base_model import BaseModel
from app.models.user import User

# Association table for the many-to-many relationship Place - Amenity
place_amenity = db.Table(
    'place_amenity',
    db.Column('place_id', db.String(36), db.ForeignKey('places.id'),
              primary_key=True),
    db.Column('amenity_id', db.String(36), db.ForeignKey('amenities.id'),
              primary_key=True)
)


class Place(BaseModel):
    __tablename__ = 'places'

    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    price = db.Column(db.Float, nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    owner_id = db.Column(db.String(36), db.ForeignKey('users.id'),
                         nullable=False)

    # one User has many Places
    owner = db.relationship('User', backref=db.backref('places', lazy=True))
    # one Place has many Reviews
    reviews = db.relationship('Review', back_populates='place', lazy=True,
                              cascade='all, delete-orphan')
    # many Places have many Amenities
    amenities = db.relationship('Amenity', secondary=place_amenity,
                                lazy='subquery',
                                backref=db.backref('places', lazy=True))

    def __init__(self, title, description, price, latitude, longitude,
                 owner):
        super().__init__()
        self.title = title
        self.description = description
        self.price = price
        self.latitude = latitude
        self.longitude = longitude
        self.owner = owner

    @validates('title')
    def validate_title(self, key, value):
        if not isinstance(value, str) or value.strip() == "":
            raise ValueError("title is required")
        if len(value) > 100:
            raise ValueError("title must have 100 characters max")
        return value

    @validates('description')
    def validate_description(self, key, value):
        if value is not None and not isinstance(value, str):
            raise ValueError("description must be a string")
        return value

    @validates('price')
    def validate_price(self, key, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("price must be a number")
        if value <= 0:
            raise ValueError("price must be positive")
        return float(value)

    @validates('latitude')
    def validate_latitude(self, key, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("latitude must be a number")
        if value < -90.0 or value > 90.0:
            raise ValueError("latitude must be between -90 and 90")
        return float(value)

    @validates('longitude')
    def validate_longitude(self, key, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("longitude must be a number")
        if value < -180.0 or value > 180.0:
            raise ValueError("longitude must be between -180 and 180")
        return float(value)

    @validates('owner')
    def validate_owner(self, key, value):
        if not isinstance(value, User):
            raise ValueError("owner must be an existing user")
        return value

    def add_review(self, review):
        """Add a review to the place."""
        if review not in self.reviews:
            self.reviews.append(review)

    def add_amenity(self, amenity):
        """Add an amenity to the place."""
        if amenity not in self.amenities:
            self.amenities.append(amenity)
