import unittest
import uuid
from app import create_app


class TestAPI(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()

    # helpers to create things with the API
    def new_user(self):
        email = "user" + uuid.uuid4().hex[:8] + "@example.com"
        response = self.client.post('/api/v1/users/', json={
            "first_name": "John",
            "last_name": "Doe",
            "email": email
        })
        return response.get_json()

    def new_amenity(self, name="Wi-Fi"):
        response = self.client.post('/api/v1/amenities/', json={
            "name": name
        })
        return response.get_json()

    def new_place(self, owner_id, amenities=None):
        data = {
            "title": "Cozy Apartment",
            "description": "A nice place to stay",
            "price": 100.0,
            "latitude": 37.7749,
            "longitude": -122.4194,
            "owner_id": owner_id
        }
        if amenities is not None:
            data["amenities"] = amenities
        return self.client.post('/api/v1/places/', json=data)

    # ---------- users ----------
    def test_create_user(self):
        response = self.client.post('/api/v1/users/', json={
            "first_name": "Jane",
            "last_name": "Doe",
            "email": "jane" + uuid.uuid4().hex[:8] + "@example.com"
        })
        self.assertEqual(response.status_code, 201)
        self.assertIn("id", response.get_json())

    def test_create_user_invalid_data(self):
        response = self.client.post('/api/v1/users/', json={
            "first_name": "",
            "last_name": "",
            "email": "invalid-email"
        })
        self.assertEqual(response.status_code, 400)

    def test_create_user_missing_field(self):
        response = self.client.post('/api/v1/users/', json={
            "first_name": "Jane"
        })
        self.assertEqual(response.status_code, 400)

    def test_create_user_duplicate_email(self):
        user = self.new_user()
        response = self.client.post('/api/v1/users/', json={
            "first_name": "Other",
            "last_name": "Person",
            "email": user["email"]
        })
        self.assertEqual(response.status_code, 400)

    def test_get_user(self):
        user = self.new_user()
        response = self.client.get('/api/v1/users/' + user["id"])
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["email"], user["email"])

    def test_get_user_not_found(self):
        response = self.client.get('/api/v1/users/does-not-exist')
        self.assertEqual(response.status_code, 404)

    def test_get_all_users(self):
        self.new_user()
        response = self.client.get('/api/v1/users/')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(len(response.get_json()) >= 1)

    def test_update_user(self):
        user = self.new_user()
        response = self.client.put('/api/v1/users/' + user["id"], json={
            "first_name": "Jane",
            "last_name": "Doe",
            "email": user["email"]
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["first_name"], "Jane")

    def test_update_user_not_found(self):
        response = self.client.put('/api/v1/users/nope', json={
            "first_name": "Jane",
            "last_name": "Doe",
            "email": "jane@example.com"
        })
        self.assertEqual(response.status_code, 404)

    def test_update_user_invalid_data(self):
        user = self.new_user()
        response = self.client.put('/api/v1/users/' + user["id"], json={
            "first_name": "",
            "last_name": "Doe",
            "email": "bad-email"
        })
        self.assertEqual(response.status_code, 400)

    def test_update_user_email_of_other_user(self):
        user1 = self.new_user()
        user2 = self.new_user()
        response = self.client.put('/api/v1/users/' + user2["id"], json={
            "first_name": "A",
            "last_name": "B",
            "email": user1["email"]
        })
        self.assertEqual(response.status_code, 400)

    # ---------- amenities ----------
    def test_create_amenity(self):
        response = self.client.post('/api/v1/amenities/', json={
            "name": "Parking"
        })
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json()["name"], "Parking")

    def test_create_amenity_invalid_data(self):
        response = self.client.post('/api/v1/amenities/', json={
            "name": ""
        })
        self.assertEqual(response.status_code, 400)
        response = self.client.post('/api/v1/amenities/', json={})
        self.assertEqual(response.status_code, 400)

    def test_get_amenities(self):
        amenity = self.new_amenity()
        response = self.client.get('/api/v1/amenities/')
        self.assertEqual(response.status_code, 200)
        ids = [item["id"] for item in response.get_json()]
        self.assertIn(amenity["id"], ids)

    def test_get_amenity(self):
        amenity = self.new_amenity()
        response = self.client.get('/api/v1/amenities/' + amenity["id"])
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["name"], "Wi-Fi")

    def test_get_amenity_not_found(self):
        response = self.client.get('/api/v1/amenities/nope')
        self.assertEqual(response.status_code, 404)

    def test_update_amenity(self):
        amenity = self.new_amenity()
        response = self.client.put('/api/v1/amenities/' + amenity["id"],
                                   json={"name": "Air Conditioning"})
        self.assertEqual(response.status_code, 200)
        response = self.client.get('/api/v1/amenities/' + amenity["id"])
        self.assertEqual(response.get_json()["name"], "Air Conditioning")

    def test_update_amenity_errors(self):
        response = self.client.put('/api/v1/amenities/nope',
                                   json={"name": "Pool"})
        self.assertEqual(response.status_code, 404)
        amenity = self.new_amenity()
        response = self.client.put('/api/v1/amenities/' + amenity["id"],
                                   json={"name": ""})
        self.assertEqual(response.status_code, 400)

    # ---------- places ----------
    def test_create_place(self):
        user = self.new_user()
        response = self.new_place(user["id"])
        self.assertEqual(response.status_code, 201)
        data = response.get_json()
        self.assertEqual(data["owner_id"], user["id"])
        self.assertEqual(data["price"], 100.0)

    def test_create_place_invalid_owner(self):
        response = self.new_place("no-such-user")
        self.assertEqual(response.status_code, 400)

    def test_create_place_invalid_amenity(self):
        user = self.new_user()
        response = self.new_place(user["id"], ["no-such-amenity"])
        self.assertEqual(response.status_code, 400)

    def test_create_place_invalid_values(self):
        user = self.new_user()
        base = {
            "title": "House",
            "price": 10.0,
            "latitude": 10.0,
            "longitude": 10.0,
            "owner_id": user["id"]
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
            response = self.client.post('/api/v1/places/', json=data)
            self.assertEqual(response.status_code, 400, change)

    def test_create_place_missing_fields(self):
        response = self.client.post('/api/v1/places/', json={
            "title": "House"
        })
        self.assertEqual(response.status_code, 400)

    def test_get_places(self):
        user = self.new_user()
        self.new_place(user["id"])
        response = self.client.get('/api/v1/places/')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(len(response.get_json()) >= 1)
        self.assertIn("title", response.get_json()[0])

    def test_get_place_details(self):
        user = self.new_user()
        amenity = self.new_amenity("Pool")
        place = self.new_place(user["id"], [amenity["id"]]).get_json()
        response = self.client.get('/api/v1/places/' + place["id"])
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["owner"]["id"], user["id"])
        self.assertEqual(data["owner"]["first_name"], "John")
        self.assertEqual(data["amenities"][0]["name"], "Pool")
        self.assertEqual(data["reviews"], [])

    def test_get_place_not_found(self):
        response = self.client.get('/api/v1/places/nope')
        self.assertEqual(response.status_code, 404)

    def test_update_place(self):
        user = self.new_user()
        place = self.new_place(user["id"]).get_json()
        response = self.client.put('/api/v1/places/' + place["id"], json={
            "title": "Luxury Condo",
            "description": "An upscale place to stay",
            "price": 200.0
        })
        self.assertEqual(response.status_code, 200)
        response = self.client.get('/api/v1/places/' + place["id"])
        self.assertEqual(response.get_json()["title"], "Luxury Condo")
        self.assertEqual(response.get_json()["price"], 200.0)

    def test_update_place_errors(self):
        response = self.client.put('/api/v1/places/nope',
                                   json={"title": "x"})
        self.assertEqual(response.status_code, 404)
        user = self.new_user()
        place = self.new_place(user["id"]).get_json()
        response = self.client.put('/api/v1/places/' + place["id"],
                                   json={"price": -1})
        self.assertEqual(response.status_code, 400)

    # ---------- reviews ----------
    def new_review(self, user_id, place_id, rating=5):
        return self.client.post('/api/v1/reviews/', json={
            "text": "Great place to stay!",
            "rating": rating,
            "user_id": user_id,
            "place_id": place_id
        })

    def test_create_review(self):
        user = self.new_user()
        place = self.new_place(user["id"]).get_json()
        response = self.new_review(user["id"], place["id"])
        self.assertEqual(response.status_code, 201)
        data = response.get_json()
        self.assertEqual(data["place_id"], place["id"])
        self.assertEqual(data["user_id"], user["id"])

    def test_create_review_invalid_data(self):
        user = self.new_user()
        place = self.new_place(user["id"]).get_json()
        response = self.new_review(user["id"], place["id"], rating=6)
        self.assertEqual(response.status_code, 400)
        response = self.new_review(user["id"], place["id"], rating=0)
        self.assertEqual(response.status_code, 400)
        response = self.new_review("no-user", place["id"])
        self.assertEqual(response.status_code, 400)
        response = self.new_review(user["id"], "no-place")
        self.assertEqual(response.status_code, 400)
        response = self.client.post('/api/v1/reviews/', json={
            "text": "",
            "rating": 3,
            "user_id": user["id"],
            "place_id": place["id"]
        })
        self.assertEqual(response.status_code, 400)

    def test_get_reviews(self):
        user = self.new_user()
        place = self.new_place(user["id"]).get_json()
        review = self.new_review(user["id"], place["id"]).get_json()
        response = self.client.get('/api/v1/reviews/')
        self.assertEqual(response.status_code, 200)
        ids = [item["id"] for item in response.get_json()]
        self.assertIn(review["id"], ids)

    def test_get_review(self):
        user = self.new_user()
        place = self.new_place(user["id"]).get_json()
        review = self.new_review(user["id"], place["id"]).get_json()
        response = self.client.get('/api/v1/reviews/' + review["id"])
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["rating"], 5)
        response = self.client.get('/api/v1/reviews/nope')
        self.assertEqual(response.status_code, 404)

    def test_update_review(self):
        user = self.new_user()
        place = self.new_place(user["id"]).get_json()
        review = self.new_review(user["id"], place["id"]).get_json()
        response = self.client.put('/api/v1/reviews/' + review["id"], json={
            "text": "Amazing stay!",
            "rating": 4
        })
        self.assertEqual(response.status_code, 200)
        response = self.client.get('/api/v1/reviews/' + review["id"])
        self.assertEqual(response.get_json()["text"], "Amazing stay!")
        self.assertEqual(response.get_json()["rating"], 4)

    def test_update_review_errors(self):
        response = self.client.put('/api/v1/reviews/nope',
                                   json={"text": "x", "rating": 3})
        self.assertEqual(response.status_code, 404)
        user = self.new_user()
        place = self.new_place(user["id"]).get_json()
        review = self.new_review(user["id"], place["id"]).get_json()
        response = self.client.put('/api/v1/reviews/' + review["id"],
                                   json={"rating": 10})
        self.assertEqual(response.status_code, 400)

    def test_delete_review(self):
        user = self.new_user()
        place = self.new_place(user["id"]).get_json()
        review = self.new_review(user["id"], place["id"]).get_json()
        response = self.client.delete('/api/v1/reviews/' + review["id"])
        self.assertEqual(response.status_code, 200)
        response = self.client.get('/api/v1/reviews/' + review["id"])
        self.assertEqual(response.status_code, 404)
        response = self.client.delete('/api/v1/reviews/' + review["id"])
        self.assertEqual(response.status_code, 404)
        # the review must be gone from the place too
        response = self.client.get('/api/v1/places/' + place["id"])
        self.assertEqual(response.get_json()["reviews"], [])

    def test_reviews_of_a_place(self):
        user = self.new_user()
        place = self.new_place(user["id"]).get_json()
        self.new_review(user["id"], place["id"], 5)
        self.new_review(user["id"], place["id"], 4)
        response = self.client.get(
            '/api/v1/places/' + place["id"] + '/reviews')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.get_json()), 2)
        response = self.client.get('/api/v1/places/nope/reviews')
        self.assertEqual(response.status_code, 404)

    def test_place_details_have_reviews(self):
        user = self.new_user()
        place = self.new_place(user["id"]).get_json()
        self.new_review(user["id"], place["id"])
        response = self.client.get('/api/v1/places/' + place["id"])
        reviews = response.get_json()["reviews"]
        self.assertEqual(len(reviews), 1)
        self.assertEqual(reviews[0]["user_id"], user["id"])


if __name__ == '__main__':
    unittest.main()
