from sqlalchemy.orm import validates
from app import db
from app.models.base_model import BaseModel
from app.models.place import Place
from app.models.user import User


class Review(BaseModel):
    __tablename__ = 'reviews'

    text = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    place_id = db.Column(db.String(36), db.ForeignKey('places.id'),
                         nullable=False)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'),
                        nullable=False)

    # one User has many Reviews
    user = db.relationship('User', backref=db.backref('reviews', lazy=True))
    # one Place has many Reviews
    place = db.relationship('Place', back_populates='reviews')

    # a user can only review a place once, and the rating goes from 1 to 5
    __table_args__ = (
        db.UniqueConstraint('user_id', 'place_id', name='unique_user_place'),
        db.CheckConstraint('rating >= 1 AND rating <= 5',
                           name='check_rating'),
    )

    def __init__(self, text, rating, place, user):
        super().__init__()
        self.text = text
        self.rating = rating
        self.place = place
        self.user = user

    @validates('text')
    def validate_text(self, key, value):
        if not isinstance(value, str) or value.strip() == "":
            raise ValueError("text is required")
        return value

    @validates('rating')
    def validate_rating(self, key, value):
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("rating must be an integer")
        if value < 1 or value > 5:
            raise ValueError("rating must be between 1 and 5")
        return value

    @validates('place')
    def validate_place(self, key, value):
        if not isinstance(value, Place):
            raise ValueError("place must be an existing place")
        return value

    @validates('user')
    def validate_user(self, key, value):
        if not isinstance(value, User):
            raise ValueError("user must be an existing user")
        return value
