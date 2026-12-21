import unittest
from app.models.user import User
from app.models.place import Place
from app.models.review import Review
from app.models.amenity import Amenity


def make_user(email="john.doe@example.com"):
    return User(first_name="John", last_name="Doe", email=email,
                password="password123")


class TestUser(unittest.TestCase):
    def test_user_creation(self):
        user = make_user()
        self.assertEqual(user.first_name, "John")
        self.assertEqual(user.last_name, "Doe")
        self.assertEqual(user.email, "john.doe@example.com")
        self.assertFalse(user.is_admin)
        self.assertIsNotNone(user.id)

    def test_password_is_hashed(self):
        user = make_user()
        self.assertNotEqual(user.password, "password123")
        self.assertTrue(user.verify_password("password123"))
        self.assertFalse(user.verify_password("wrong"))

    def test_user_empty_password(self):
        with self.assertRaises(ValueError):
            User(first_name="John", last_name="Doe", email="a@b.com",
                 password="")

    def test_user_empty_names(self):
        with self.assertRaises(ValueError):
            User(first_name="", last_name="Doe", email="a@b.com",
                 password="x")
        with self.assertRaises(ValueError):
            User(first_name="John", last_name="", email="a@b.com",
                 password="x")

    def test_user_name_too_long(self):
        with self.assertRaises(ValueError):
            User(first_name="a" * 51, last_name="Doe", email="a@b.com",
                 password="x")

    def test_user_invalid_email(self):
        with self.assertRaises(ValueError):
            User(first_name="John", last_name="Doe",
                 email="invalid-email", password="x")

    def test_user_update(self):
        user = make_user()
        old_date = user.updated_at
        user.update({"first_name": "Jane"})
        self.assertEqual(user.first_name, "Jane")
        self.assertTrue(user.updated_at >= old_date)

    def test_user_update_password(self):
        user = make_user()
        user.update({"password": "newpassword"})
        self.assertTrue(user.verify_password("newpassword"))
        self.assertFalse(user.verify_password("password123"))

    def test_user_bad_update_changes_nothing(self):
        user = make_user()
        with self.assertRaises(ValueError):
            user.update({"first_name": "Jane", "email": "bad"})
        self.assertEqual(user.first_name, "John")
        self.assertEqual(user.email, "john.doe@example.com")


class TestAmenity(unittest.TestCase):
    def test_amenity_creation(self):
        amenity = Amenity(name="Wi-Fi")
        self.assertEqual(amenity.name, "Wi-Fi")

    def test_amenity_invalid_name(self):
        with self.assertRaises(ValueError):
            Amenity(name="")
        with self.assertRaises(ValueError):
            Amenity(name="a" * 51)


class TestPlace(unittest.TestCase):
    def setUp(self):
        self.owner = make_user("alice.smith@example.com")

    def make_place(self, **changes):
        data = {
            "title": "Cozy Apartment",
            "description": "A nice place to stay",
            "price": 100,
            "latitude": 37.7749,
            "longitude": -122.4194,
            "owner": self.owner
        }
        data.update(changes)
        return Place(**data)

    def test_place_creation_and_review(self):
        place = self.make_place()
        review = Review(text="Great stay!", rating=5, place=place,
                        user=self.owner)
        place.add_review(review)
        self.assertEqual(place.title, "Cozy Apartment")
        self.assertEqual(place.price, 100)
        self.assertEqual(len(place.reviews), 1)
        self.assertEqual(place.reviews[0].text, "Great stay!")

    def test_place_owner_places(self):
        place = self.make_place()
        self.assertEqual(place.owner, self.owner)
        self.assertIn(place, self.owner.places)

    def test_place_amenities(self):
        place = self.make_place()
        wifi = Amenity(name="Wi-Fi")
        place.add_amenity(wifi)
        place.add_amenity(wifi)
        self.assertEqual(len(place.amenities), 1)

    def test_place_invalid_title(self):
        with self.assertRaises(ValueError):
            self.make_place(title="")
        with self.assertRaises(ValueError):
            self.make_place(title="a" * 101)

    def test_place_invalid_price(self):
        with self.assertRaises(ValueError):
            self.make_place(price=-5)
        with self.assertRaises(ValueError):
            self.make_place(price=0)
        with self.assertRaises(ValueError):
            self.make_place(price="cheap")

    def test_place_invalid_coordinates(self):
        with self.assertRaises(ValueError):
            self.make_place(latitude=91)
        with self.assertRaises(ValueError):
            self.make_place(latitude=-91)
        with self.assertRaises(ValueError):
            self.make_place(longitude=181)
        with self.assertRaises(ValueError):
            self.make_place(longitude=-181)

    def test_place_boundary_coordinates(self):
        place = self.make_place(latitude=90, longitude=-180)
        self.assertEqual(place.latitude, 90)
        self.assertEqual(place.longitude, -180)

    def test_place_invalid_owner(self):
        with self.assertRaises(ValueError):
            self.make_place(owner="not a user")


class TestReview(unittest.TestCase):
    def setUp(self):
        self.user = make_user("bob.lee@example.com")
        self.place = Place(title="House", description="Nice", price=50,
                           latitude=10, longitude=10, owner=self.user)

    def test_review_creation(self):
        review = Review(text="Good", rating=4, place=self.place,
                        user=self.user)
        self.assertEqual(review.rating, 4)
        self.assertEqual(review.place, self.place)
        self.assertEqual(review.user, self.user)

    def test_review_invalid_rating(self):
        with self.assertRaises(ValueError):
            Review(text="Good", rating=0, place=self.place, user=self.user)
        with self.assertRaises(ValueError):
            Review(text="Good", rating=6, place=self.place, user=self.user)
        with self.assertRaises(ValueError):
            Review(text="Good", rating="5", place=self.place,
                   user=self.user)

    def test_review_empty_text(self):
        with self.assertRaises(ValueError):
            Review(text="", rating=3, place=self.place, user=self.user)

    def test_review_invalid_place(self):
        with self.assertRaises(ValueError):
            Review(text="Good", rating=3, place="x", user=self.user)


if __name__ == '__main__':
    unittest.main()
