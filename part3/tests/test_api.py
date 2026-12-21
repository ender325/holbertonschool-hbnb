import unittest
import uuid
from app import create_app
from app.services import facade

PASSWORD = "password123"


class TestAPI(unittest.TestCase):
    def setUp(self):
        # every test has a new empty database (in memory)
        self.app = create_app("config.TestingConfig")
        self.client = self.app.test_client()

        # the first admin is created directly, as nobody can create it
        with self.app.app_context():
            facade.create_user({
                "first_name": "Admin",
                "last_name": "HBnB",
                "email": "admin@hbnb.io",
                "password": "admin1234",
                "is_admin": True
            })
        self.admin_token = self.login("admin@hbnb.io", "admin1234")

    # ---------- helpers ----------
    def login(self, email, password):
        response = self.client.post('/api/v1/auth/login', json={
            "email": email,
            "password": password
        })
        return response.get_json().get("access_token")

    def headers(self, token):
        return {"Authorization": "Bearer " + token}

    def new_user(self):
        """The admin creates a user. Returns (user_id, token)."""
        email = "user" + uuid.uuid4().hex[:8] + "@example.com"
        response = self.client.post('/api/v1/users/', json={
            "first_name": "John",
            "last_name": "Doe",
            "email": email,
            "password": PASSWORD
        }, headers=self.headers(self.admin_token))
        user_id = response.get_json()["id"]
        return user_id, self.login(email, PASSWORD)

    def new_amenity(self, name="Wi-Fi"):
        response = self.client.post('/api/v1/amenities/', json={
            "name": name
        }, headers=self.headers(self.admin_token))
        return response.get_json()

    def new_place(self, token, amenities=None):
        data = {
            "title": "Cozy Apartment",
            "description": "A nice place to stay",
            "price": 100.0,
            "latitude": 37.7749,
            "longitude": -122.4194
        }
        if amenities is not None:
            data["amenities"] = amenities
        return self.client.post('/api/v1/places/', json=data,
                                headers=self.headers(token))

    def new_review(self, token, place_id, rating=5):
        return self.client.post('/api/v1/reviews/', json={
            "text": "Great place to stay!",
            "rating": rating,
            "place_id": place_id
        }, headers=self.headers(token))

    # ---------- auth ----------
    def test_login(self):
        response = self.client.post('/api/v1/auth/login', json={
            "email": "admin@hbnb.io",
            "password": "admin1234"
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn("access_token", response.get_json())

    def test_login_wrong_data(self):
        response = self.client.post('/api/v1/auth/login', json={
            "email": "admin@hbnb.io",
            "password": "wrong"
        })
        self.assertEqual(response.status_code, 401)
        response = self.client.post('/api/v1/auth/login', json={
            "email": "nobody@hbnb.io",
            "password": "admin1234"
        })
        self.assertEqual(response.status_code, 401)

    def test_protected(self):
        response = self.client.get('/api/v1/auth/protected',
                                   headers=self.headers(self.admin_token))
        self.assertEqual(response.status_code, 200)
        self.assertIn("Hello, user", response.get_json()["message"])
        response = self.client.get('/api/v1/auth/protected')
        self.assertEqual(response.status_code, 401)

    # ---------- users ----------
    def test_admin_creates_user(self):
        response = self.client.post('/api/v1/users/', json={
            "first_name": "Jane",
            "last_name": "Doe",
            "email": "jane@example.com",
            "password": PASSWORD
        }, headers=self.headers(self.admin_token))
        self.assertEqual(response.status_code, 201)
        data = response.get_json()
        self.assertIn("id", data)
        self.assertNotIn("password", data)

    def test_create_user_not_admin(self):
        user_id, token = self.new_user()
        response = self.client.post('/api/v1/users/', json={
            "first_name": "Jane",
            "last_name": "Doe",
            "email": "jane@example.com",
            "password": PASSWORD
        }, headers=self.headers(token))
        self.assertEqual(response.status_code, 403)

    def test_create_user_without_token(self):
        response = self.client.post('/api/v1/users/', json={
            "first_name": "Jane",
            "last_name": "Doe",
            "email": "jane@example.com",
            "password": PASSWORD
        })
        self.assertEqual(response.status_code, 401)

    def test_create_user_duplicate_email(self):
        response = self.client.post('/api/v1/users/', json={
            "first_name": "Other",
            "last_name": "Person",
            "email": "admin@hbnb.io",
            "password": PASSWORD
        }, headers=self.headers(self.admin_token))
        self.assertEqual(response.status_code, 400)

    def test_create_user_invalid_data(self):
        response = self.client.post('/api/v1/users/', json={
            "first_name": "",
            "last_name": "",
            "email": "invalid-email",
            "password": PASSWORD
        }, headers=self.headers(self.admin_token))
        self.assertEqual(response.status_code, 400)
        response = self.client.post('/api/v1/users/', json={
            "first_name": "Jane",
            "last_name": "Doe",
            "email": "jane@example.com"
        }, headers=self.headers(self.admin_token))
        self.assertEqual(response.status_code, 400)

    def test_get_user_has_no_password(self):
        user_id, token = self.new_user()
        response = self.client.get('/api/v1/users/' + user_id)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("password", response.get_json())

    def test_get_user_not_found(self):
        response = self.client.get('/api/v1/users/does-not-exist')
        self.assertEqual(response.status_code, 404)

    def test_get_all_users(self):
        self.new_user()
        response = self.client.get('/api/v1/users/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.get_json()), 2)
        self.assertNotIn("password", response.get_json()[0])

    def test_user_updates_himself(self):
        user_id, token = self.new_user()
        response = self.client.put('/api/v1/users/' + user_id, json={
            "first_name": "Jane"
        }, headers=self.headers(token))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["first_name"], "Jane")

    def test_user_cannot_change_email_or_password(self):
        user_id, token = self.new_user()
        response = self.client.put('/api/v1/users/' + user_id, json={
            "email": "new@example.com"
        }, headers=self.headers(token))
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json()["error"],
                         "You cannot modify email or password.")
        response = self.client.put('/api/v1/users/' + user_id, json={
            "password": "newpassword"
        }, headers=self.headers(token))
        self.assertEqual(response.status_code, 400)

    def test_user_cannot_update_other_user(self):
        user1_id, token1 = self.new_user()
        user2_id, token2 = self.new_user()
        response = self.client.put('/api/v1/users/' + user2_id, json={
            "first_name": "Hacker"
        }, headers=self.headers(token1))
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.get_json()["error"], "Unauthorized action")

    def test_update_user_without_token(self):
        user_id, token = self.new_user()
        response = self.client.put('/api/v1/users/' + user_id, json={
            "first_name": "Jane"
        })
        self.assertEqual(response.status_code, 401)

    def test_admin_updates_email_and_password(self):
        user_id, token = self.new_user()
        response = self.client.put('/api/v1/users/' + user_id, json={
            "email": "changed@example.com",
            "password": "newpassword"
        }, headers=self.headers(self.admin_token))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["email"], "changed@example.com")
        # the new data works for the login
        self.assertIsNotNone(self.login("changed@example.com",
                                        "newpassword"))
        self.assertIsNone(self.login("changed@example.com", PASSWORD))

    def test_admin_update_errors(self):
        user_id, token = self.new_user()
        response = self.client.put('/api/v1/users/' + user_id, json={
            "email": "admin@hbnb.io"
        }, headers=self.headers(self.admin_token))
        self.assertEqual(response.status_code, 400)
        response = self.client.put('/api/v1/users/' + user_id, json={
            "email": "bad-email"
        }, headers=self.headers(self.admin_token))
        self.assertEqual(response.status_code, 400)
        response = self.client.put('/api/v1/users/nope', json={
            "first_name": "x"
        }, headers=self.headers(self.admin_token))
        self.assertEqual(response.status_code, 404)

    # ---------- amenities ----------
    def test_admin_creates_amenity(self):
        response = self.client.post('/api/v1/amenities/', json={
            "name": "Parking"
        }, headers=self.headers(self.admin_token))
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json()["name"], "Parking")

    def test_amenity_not_admin(self):
        user_id, token = self.new_user()
        response = self.client.post('/api/v1/amenities/', json={
            "name": "Parking"
        }, headers=self.headers(token))
        self.assertEqual(response.status_code, 403)
        amenity = self.new_amenity()
        response = self.client.put('/api/v1/amenities/' + amenity["id"],
                                   json={"name": "Pool"},
                                   headers=self.headers(token))
        self.assertEqual(response.status_code, 403)

    def test_amenity_without_token(self):
        response = self.client.post('/api/v1/amenities/', json={
            "name": "Parking"
        })
        self.assertEqual(response.status_code, 401)

    def test_create_amenity_invalid_data(self):
        response = self.client.post('/api/v1/amenities/', json={
            "name": ""
        }, headers=self.headers(self.admin_token))
        self.assertEqual(response.status_code, 400)
        response = self.client.post('/api/v1/amenities/', json={},
                                    headers=self.headers(self.admin_token))
        self.assertEqual(response.status_code, 400)

    def test_get_amenities(self):
        amenity = self.new_amenity()
        response = self.client.get('/api/v1/amenities/')
        self.assertEqual(response.status_code, 200)
        ids = [item["id"] for item in response.get_json()]
        self.assertIn(amenity["id"], ids)
        response = self.client.get('/api/v1/amenities/' + amenity["id"])
        self.assertEqual(response.status_code, 200)
        response = self.client.get('/api/v1/amenities/nope')
        self.assertEqual(response.status_code, 404)

    def test_admin_updates_amenity(self):
        amenity = self.new_amenity()
        response = self.client.put('/api/v1/amenities/' + amenity["id"],
                                   json={"name": "Air Conditioning"},
                                   headers=self.headers(self.admin_token))
        self.assertEqual(response.status_code, 200)
        response = self.client.get('/api/v1/amenities/' + amenity["id"])
        self.assertEqual(response.get_json()["name"], "Air Conditioning")

    def test_update_amenity_errors(self):
        response = self.client.put('/api/v1/amenities/nope',
                                   json={"name": "Pool"},
                                   headers=self.headers(self.admin_token))
        self.assertEqual(response.status_code, 404)
        amenity = self.new_amenity()
        response = self.client.put('/api/v1/amenities/' + amenity["id"],
                                   json={"name": ""},
                                   headers=self.headers(self.admin_token))
        self.assertEqual(response.status_code, 400)

    # ---------- places ----------
    def test_create_place(self):
        user_id, token = self.new_user()
        response = self.new_place(token)
        self.assertEqual(response.status_code, 201)
        data = response.get_json()
        # the owner is the user of the token
        self.assertEqual(data["owner_id"], user_id)
        self.assertEqual(data["price"], 100.0)

    def test_create_place_ignores_owner_in_body(self):
        user_id, token = self.new_user()
        response = self.client.post('/api/v1/places/', json={
            "title": "House",
            "price": 10.0,
            "latitude": 10.0,
            "longitude": 10.0,
            "owner_id": "someone-else"
        }, headers=self.headers(token))
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json()["owner_id"], user_id)

    def test_create_place_without_token(self):
        response = self.client.post('/api/v1/places/', json={
            "title": "House",
            "price": 10.0,
            "latitude": 10.0,
            "longitude": 10.0
        })
        self.assertEqual(response.status_code, 401)

    def test_create_place_invalid_amenity(self):
        user_id, token = self.new_user()
        response = self.new_place(token, ["no-such-amenity"])
        self.assertEqual(response.status_code, 400)

    def test_create_place_invalid_values(self):
        user_id, token = self.new_user()
        base = {
            "title": "House",
            "price": 10.0,
            "latitude": 10.0,
            "longitude": 10.0
        }
        bad_changes = [
            {"title": ""},
            {"price": -10.0},
            {"latitude": 100.0},
            {"latitude": -100.0},
            {"longitude": 200.0},
            {"longitude": -200.0},
        ]
        for change in bad_changes:
            data = dict(base)
            data.update(change)
            response = self.client.post('/api/v1/places/', json=data,
                                        headers=self.headers(token))
            self.assertEqual(response.status_code, 400, change)

    def test_create_place_missing_fields(self):
        user_id, token = self.new_user()
        response = self.client.post('/api/v1/places/', json={
            "title": "House"
        }, headers=self.headers(token))
        self.assertEqual(response.status_code, 400)

    def test_public_get_places(self):
        user_id, token = self.new_user()
        self.new_place(token)
        # no token here
        response = self.client.get('/api/v1/places/')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["title"], "Cozy Apartment")
        self.assertEqual(data[0]["price"], 100.0)

    def test_public_get_place_details(self):
        user_id, token = self.new_user()
        amenity = self.new_amenity("Pool")
        place = self.new_place(token, [amenity["id"]]).get_json()
        response = self.client.get('/api/v1/places/' + place["id"])
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["owner"]["id"], user_id)
        self.assertEqual(data["amenities"][0]["name"], "Pool")
        self.assertEqual(data["reviews"], [])

    def test_get_place_not_found(self):
        response = self.client.get('/api/v1/places/nope')
        self.assertEqual(response.status_code, 404)

    def test_owner_updates_place(self):
        user_id, token = self.new_user()
        place = self.new_place(token).get_json()
        response = self.client.put('/api/v1/places/' + place["id"], json={
            "title": "Luxury Condo",
            "price": 200.0
        }, headers=self.headers(token))
        self.assertEqual(response.status_code, 200)
        response = self.client.get('/api/v1/places/' + place["id"])
        self.assertEqual(response.get_json()["title"], "Luxury Condo")
        self.assertEqual(response.get_json()["price"], 200.0)

    def test_update_place_amenities(self):
        user_id, token = self.new_user()
        amenity = self.new_amenity("Pool")
        place = self.new_place(token).get_json()
        response = self.client.put('/api/v1/places/' + place["id"], json={
            "amenities": [amenity["id"]]
        }, headers=self.headers(token))
        self.assertEqual(response.status_code, 200)
        response = self.client.get('/api/v1/places/' + place["id"])
        self.assertEqual(len(response.get_json()["amenities"]), 1)

    def test_not_owner_cannot_update_place(self):
        user1_id, token1 = self.new_user()
        user2_id, token2 = self.new_user()
        place = self.new_place(token1).get_json()
        response = self.client.put('/api/v1/places/' + place["id"], json={
            "title": "Mine now"
        }, headers=self.headers(token2))
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.get_json()["error"], "Unauthorized action")

    def test_admin_updates_any_place(self):
        user_id, token = self.new_user()
        place = self.new_place(token).get_json()
        response = self.client.put('/api/v1/places/' + place["id"], json={
            "title": "Changed by admin"
        }, headers=self.headers(self.admin_token))
        self.assertEqual(response.status_code, 200)

    def test_update_place_errors(self):
        user_id, token = self.new_user()
        response = self.client.put('/api/v1/places/nope',
                                   json={"title": "x"},
                                   headers=self.headers(token))
        self.assertEqual(response.status_code, 404)
        place = self.new_place(token).get_json()
        response = self.client.put('/api/v1/places/' + place["id"],
                                   json={"price": -1},
                                   headers=self.headers(token))
        self.assertEqual(response.status_code, 400)
        response = self.client.put('/api/v1/places/' + place["id"],
                                   json={"title": "x"})
        self.assertEqual(response.status_code, 401)

    # ---------- reviews ----------
    def test_create_review(self):
        owner_id, owner_token = self.new_user()
        user_id, token = self.new_user()
        place = self.new_place(owner_token).get_json()
        response = self.new_review(token, place["id"])
        self.assertEqual(response.status_code, 201)
        data = response.get_json()
        self.assertEqual(data["place_id"], place["id"])
        self.assertEqual(data["user_id"], user_id)

    def test_create_review_without_token(self):
        owner_id, owner_token = self.new_user()
        place = self.new_place(owner_token).get_json()
        response = self.client.post('/api/v1/reviews/', json={
            "text": "Nice",
            "rating": 5,
            "place_id": place["id"]
        })
        self.assertEqual(response.status_code, 401)

    def test_cannot_review_own_place(self):
        owner_id, owner_token = self.new_user()
        place = self.new_place(owner_token).get_json()
        response = self.new_review(owner_token, place["id"])
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json()["error"],
                         "You cannot review your own place.")

    def test_cannot_review_twice(self):
        owner_id, owner_token = self.new_user()
        user_id, token = self.new_user()
        place = self.new_place(owner_token).get_json()
        self.new_review(token, place["id"])
        response = self.new_review(token, place["id"])
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json()["error"],
                         "You have already reviewed this place.")

    def test_create_review_invalid_data(self):
        owner_id, owner_token = self.new_user()
        user_id, token = self.new_user()
        place = self.new_place(owner_token).get_json()
        response = self.new_review(token, place["id"], rating=6)
        self.assertEqual(response.status_code, 400)
        response = self.new_review(token, place["id"], rating=0)
        self.assertEqual(response.status_code, 400)
        response = self.new_review(token, "no-place")
        self.assertEqual(response.status_code, 400)
        response = self.client.post('/api/v1/reviews/', json={
            "text": "",
            "rating": 3,
            "place_id": place["id"]
        }, headers=self.headers(token))
        self.assertEqual(response.status_code, 400)

    def test_get_reviews(self):
        owner_id, owner_token = self.new_user()
        user_id, token = self.new_user()
        place = self.new_place(owner_token).get_json()
        review = self.new_review(token, place["id"]).get_json()
        response = self.client.get('/api/v1/reviews/')
        self.assertEqual(response.status_code, 200)
        ids = [item["id"] for item in response.get_json()]
        self.assertIn(review["id"], ids)
        response = self.client.get('/api/v1/reviews/' + review["id"])
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["rating"], 5)
        response = self.client.get('/api/v1/reviews/nope')
        self.assertEqual(response.status_code, 404)

    def test_author_updates_review(self):
        owner_id, owner_token = self.new_user()
        user_id, token = self.new_user()
        place = self.new_place(owner_token).get_json()
        review = self.new_review(token, place["id"]).get_json()
        response = self.client.put('/api/v1/reviews/' + review["id"], json={
            "text": "Amazing stay!",
            "rating": 4
        }, headers=self.headers(token))
        self.assertEqual(response.status_code, 200)
        response = self.client.get('/api/v1/reviews/' + review["id"])
        self.assertEqual(response.get_json()["text"], "Amazing stay!")
        self.assertEqual(response.get_json()["rating"], 4)

    def test_other_user_cannot_modify_review(self):
        owner_id, owner_token = self.new_user()
        user_id, token = self.new_user()
        other_id, other_token = self.new_user()
        place = self.new_place(owner_token).get_json()
        review = self.new_review(token, place["id"]).get_json()
        response = self.client.put('/api/v1/reviews/' + review["id"], json={
            "text": "Hacked"
        }, headers=self.headers(other_token))
        self.assertEqual(response.status_code, 403)
        response = self.client.delete('/api/v1/reviews/' + review["id"],
                                      headers=self.headers(other_token))
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.get_json()["error"], "Unauthorized action")

    def test_update_review_errors(self):
        owner_id, owner_token = self.new_user()
        user_id, token = self.new_user()
        response = self.client.put('/api/v1/reviews/nope',
                                   json={"text": "x"},
                                   headers=self.headers(token))
        self.assertEqual(response.status_code, 404)
        place = self.new_place(owner_token).get_json()
        review = self.new_review(token, place["id"]).get_json()
        response = self.client.put('/api/v1/reviews/' + review["id"],
                                   json={"rating": 10},
                                   headers=self.headers(token))
        self.assertEqual(response.status_code, 400)

    def test_author_deletes_review(self):
        owner_id, owner_token = self.new_user()
        user_id, token = self.new_user()
        place = self.new_place(owner_token).get_json()
        review = self.new_review(token, place["id"]).get_json()
        response = self.client.delete('/api/v1/reviews/' + review["id"],
                                      headers=self.headers(token))
        self.assertEqual(response.status_code, 200)
        response = self.client.get('/api/v1/reviews/' + review["id"])
        self.assertEqual(response.status_code, 404)
        response = self.client.delete('/api/v1/reviews/' + review["id"],
                                      headers=self.headers(token))
        self.assertEqual(response.status_code, 404)
        # the review must be gone from the place too
        response = self.client.get('/api/v1/places/' + place["id"])
        self.assertEqual(response.get_json()["reviews"], [])

    def test_admin_modifies_and_deletes_any_review(self):
        owner_id, owner_token = self.new_user()
        user_id, token = self.new_user()
        place = self.new_place(owner_token).get_json()
        review = self.new_review(token, place["id"]).get_json()
        response = self.client.put('/api/v1/reviews/' + review["id"], json={
            "text": "Edited by admin"
        }, headers=self.headers(self.admin_token))
        self.assertEqual(response.status_code, 200)
        response = self.client.delete('/api/v1/reviews/' + review["id"],
                                      headers=self.headers(self.admin_token))
        self.assertEqual(response.status_code, 200)

    def test_delete_review_without_token(self):
        response = self.client.delete('/api/v1/reviews/anything')
        self.assertEqual(response.status_code, 401)

    def test_reviews_of_a_place(self):
        owner_id, owner_token = self.new_user()
        user1_id, token1 = self.new_user()
        user2_id, token2 = self.new_user()
        place = self.new_place(owner_token).get_json()
        self.new_review(token1, place["id"], 5)
        self.new_review(token2, place["id"], 4)
        response = self.client.get(
            '/api/v1/places/' + place["id"] + '/reviews')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.get_json()), 2)
        response = self.client.get('/api/v1/places/nope/reviews')
        self.assertEqual(response.status_code, 404)

    def test_place_details_have_reviews(self):
        owner_id, owner_token = self.new_user()
        user_id, token = self.new_user()
        place = self.new_place(owner_token).get_json()
        self.new_review(token, place["id"])
        response = self.client.get('/api/v1/places/' + place["id"])
        reviews = response.get_json()["reviews"]
        self.assertEqual(len(reviews), 1)
        self.assertEqual(reviews[0]["user_id"], user_id)


if __name__ == '__main__':
    unittest.main()
