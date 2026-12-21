from app.persistence.repository import SQLAlchemyRepository
from app.persistence.user_repository import UserRepository
from app.persistence.review_repository import ReviewRepository
from app.models.user import User
from app.models.amenity import Amenity
from app.models.place import Place
from app.models.review import Review


class HBnBFacade:
    def __init__(self):
        self.user_repo = UserRepository()
        self.place_repo = SQLAlchemyRepository(Place)
        self.review_repo = ReviewRepository()
        self.amenity_repo = SQLAlchemyRepository(Amenity)

    # ---------- Users ----------
    def create_user(self, user_data):
        # the User class hashes the password
        user = User(
            first_name=user_data.get('first_name'),
            last_name=user_data.get('last_name'),
            email=user_data.get('email'),
            password=user_data.get('password'),
            is_admin=user_data.get('is_admin', False)
        )
        self.user_repo.add(user)
        return user

    def get_user(self, user_id):
        return self.user_repo.get(user_id)

    def get_user_by_email(self, email):
        return self.user_repo.get_user_by_email(email)

    def get_all_users(self):
        return self.user_repo.get_all()

    def update_user(self, user_id, user_data):
        user = self.user_repo.get(user_id)
        if not user:
            return None
        data = {}
        for key in ['first_name', 'last_name', 'email', 'password']:
            if key in user_data:
                data[key] = user_data[key]
        self.user_repo.update(user_id, data)
        return user

    # ---------- Amenities ----------
    def create_amenity(self, amenity_data):
        amenity = Amenity(name=amenity_data.get('name'))
        self.amenity_repo.add(amenity)
        return amenity

    def get_amenity(self, amenity_id):
        return self.amenity_repo.get(amenity_id)

    def get_all_amenities(self):
        return self.amenity_repo.get_all()

    def update_amenity(self, amenity_id, amenity_data):
        amenity = self.amenity_repo.get(amenity_id)
        if not amenity:
            return None
        data = {}
        if 'name' in amenity_data:
            data['name'] = amenity_data['name']
        self.amenity_repo.update(amenity_id, data)
        return amenity

    # ---------- Places ----------
    def create_place(self, place_data):
        owner = self.user_repo.get(place_data.get('owner_id'))
        if not owner:
            raise ValueError("owner not found")

        amenities = []
        for amenity_id in place_data.get('amenities', []):
            amenity = self.amenity_repo.get(amenity_id)
            if not amenity:
                raise ValueError("amenity not found")
            amenities.append(amenity)

        place = Place(
            title=place_data.get('title'),
            description=place_data.get('description'),
            price=place_data.get('price'),
            latitude=place_data.get('latitude'),
            longitude=place_data.get('longitude'),
            owner=owner
        )
        for amenity in amenities:
            place.add_amenity(amenity)
        self.place_repo.add(place)
        return place

    def get_place(self, place_id):
        return self.place_repo.get(place_id)

    def get_all_places(self):
        return self.place_repo.get_all()

    def update_place(self, place_id, place_data):
        place = self.place_repo.get(place_id)
        if not place:
            return None

        data = {}
        for key in ['title', 'description', 'price', 'latitude',
                    'longitude']:
            if key in place_data:
                data[key] = place_data[key]

        # check the amenities first so nothing changes if one is wrong
        if 'amenities' in place_data:
            amenities = []
            for amenity_id in place_data['amenities']:
                amenity = self.amenity_repo.get(amenity_id)
                if not amenity:
                    raise ValueError("amenity not found")
                amenities.append(amenity)
            data['amenities'] = amenities

        self.place_repo.update(place_id, data)
        return place

    # ---------- Reviews ----------
    def create_review(self, review_data):
        user = self.user_repo.get(review_data.get('user_id'))
        if not user:
            raise ValueError("user not found")
        place = self.place_repo.get(review_data.get('place_id'))
        if not place:
            raise ValueError("place not found")

        review = Review(
            text=review_data.get('text'),
            rating=review_data.get('rating'),
            place=place,
            user=user
        )
        self.review_repo.add(review)
        return review

    def get_review(self, review_id):
        return self.review_repo.get(review_id)

    def get_all_reviews(self):
        return self.review_repo.get_all()

    def get_review_by_user_and_place(self, user_id, place_id):
        return self.review_repo.get_review_by_user_and_place(user_id,
                                                             place_id)

    def get_reviews_by_place(self, place_id):
        place = self.place_repo.get(place_id)
        if not place:
            return None
        return place.reviews

    def update_review(self, review_id, review_data):
        review = self.review_repo.get(review_id)
        if not review:
            return None
        data = {}
        for key in ['text', 'rating']:
            if key in review_data:
                data[key] = review_data[key]
        self.review_repo.update(review_id, data)
        return review

    def delete_review(self, review_id):
        review = self.review_repo.get(review_id)
        if not review:
            return False
        self.review_repo.delete(review_id)
        return True
