# HBnB - Part 2

Business logic and API endpoints for the HBnB application, built with
Flask and flask-restx. Data is kept in memory for now (Part 3 will add a
database), so everything is lost when the app stops.

## Structure

```
hbnb/
├── app/
│   ├── __init__.py          create_app(), registers the namespaces
│   ├── api/v1/              presentation layer (endpoints)
│   │   ├── users.py
│   │   ├── places.py
│   │   ├── reviews.py
│   │   └── amenities.py
│   ├── models/              business logic layer
│   │   ├── base_model.py    id, created_at, updated_at, save(), update()
│   │   ├── user.py
│   │   ├── place.py
│   │   ├── review.py
│   │   └── amenity.py
│   ├── services/
│   │   ├── __init__.py      creates the single facade instance
│   │   └── facade.py        HBnBFacade, links the API and the models
│   └── persistence/
│       └── repository.py    in-memory repository
├── tests/                   unit tests
├── config.py
├── run.py
├── requirements.txt
└── README.md
```

## Setup

```
pip install -r requirements.txt
python3 run.py
```

The API documentation (Swagger) is available at
`http://127.0.0.1:5000/api/v1/` while the app is running.

## Business logic layer

All the classes inherit from `BaseModel`, which gives them a UUID `id`
(stored as a string) and the `created_at` / `updated_at` dates. `update(data)`
changes the attributes from a dictionary and refreshes `updated_at`. If one
value is invalid nothing is changed and a `ValueError` is raised.

| Class   | Attributes | Validation |
|---------|------------|------------|
| User    | first_name, last_name, email, is_admin | names required, max 50 characters; email required and with a valid format; is_admin is False by default |
| Place   | title, description, price, latitude, longitude, owner, reviews, amenities | title required, max 100; price positive; latitude from -90 to 90; longitude from -180 to 180; owner must be a User |
| Review  | text, rating, place, user | text required; rating an integer from 1 to 5; place must be a Place and user a User |
| Amenity | name | required, max 50 characters |

Relationships:

- A User owns many Places (`place.owner`).
- A Place has many Reviews (`place.reviews`) and each Review knows its
  `place` and its `user`.
- A Place has many Amenities (`place.amenities`).

Example:

```python
from app.models.user import User
from app.models.place import Place
from app.models.review import Review
from app.models.amenity import Amenity

owner = User(first_name="Alice", last_name="Smith",
             email="alice.smith@example.com")
place = Place(title="Cozy Apartment", description="A nice place",
              price=100, latitude=37.7749, longitude=-122.4194,
              owner=owner)
place.add_amenity(Amenity(name="Wi-Fi"))
place.add_review(Review(text="Great stay!", rating=5, place=place,
                        user=owner))
```

## Endpoints

| Method | Route | Description |
|--------|-------|-------------|
| POST | /api/v1/users/ | create a user |
| GET | /api/v1/users/ | list users |
| GET | /api/v1/users/<user_id> | get a user |
| PUT | /api/v1/users/<user_id> | update a user |
| POST | /api/v1/amenities/ | create an amenity |
| GET | /api/v1/amenities/ | list amenities |
| GET | /api/v1/amenities/<amenity_id> | get an amenity |
| PUT | /api/v1/amenities/<amenity_id> | update an amenity |
| POST | /api/v1/places/ | create a place |
| GET | /api/v1/places/ | list places |
| GET | /api/v1/places/<place_id> | place with owner, amenities and reviews |
| PUT | /api/v1/places/<place_id> | update a place |
| GET | /api/v1/places/<place_id>/reviews | reviews of a place |
| POST | /api/v1/reviews/ | create a review |
| GET | /api/v1/reviews/ | list reviews |
| GET | /api/v1/reviews/<review_id> | get a review |
| PUT | /api/v1/reviews/<review_id> | update a review (text and rating) |
| DELETE | /api/v1/reviews/<review_id> | delete a review |

Only reviews can be deleted in this part. Errors are returned as
`{"error": "..."}` with the status code 400 (invalid data) or 404 (not found).

## Tests

Run them from the `hbnb` folder:

```
python3 -m unittest discover -s tests -t .
```

`tests/test_models.py` tests the classes and `tests/test_api.py` tests the
endpoints. The manual cURL tests are in `TESTING.md`.
