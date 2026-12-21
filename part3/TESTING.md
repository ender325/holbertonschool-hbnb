# Testing

## Automatic tests

```
python3 -m unittest discover -s tests -t .
```
Ran 75 tests in 3.570s

OK

- `tests/test_models.py`: validation, password hashing and relationships of
  the models.
- `tests/test_api.py`: every endpoint with a new in-memory database, with
  and without token, as a normal user and as admin.

## cURL tests

1. `python3 init_db.py` (creates the admin `admin@hbnb.io`)
2. `python3 run.py` in one terminal
3. In another terminal: `bash tests/curl_tests.sh | tee tests/curl_results.txt`

The script logs in as the admin, creates two users, an amenity, a place and
reviews, and checks the status code of 52 requests:

| Tests | What is tested | Expected |
|-------|----------------|----------|
| 1-5 | login (good, wrong password, unknown email), protected endpoint with and without token | 200, 401, 401, 200, 401 |
| 6-17 | create users (admin only), duplicate email, invalid data, get, list, a user updates himself, can't change email or password, can't change other users, admin changes an email | 201, 400, 400, 401, 403, 200, 404, 200, 200, 400, 403, 200 |
| 18-26 | amenities: only the admin creates and updates, invalid name, public GET | 201, 403, 401, 400, 200, 200, 404, 200, 403 |
| 27-36 | places: create with token (the owner is the logged user), invalid price and latitude, public GET, only the owner or admin updates | 201, 401, 400, 400, 200, 200, 404, 200, 403, 200 |
| 37-52 | reviews: not your own place, once per place, rating 1-5, only the author or admin updates and deletes, reviews of a place | 201, 400, 400, 400, 401, 200, 200, 200, 403, 200, 404, 403, 200, 404, 201, 200 |

## Results of the test run

Output of `bash tests/curl_tests.sh` (saved in
`tests/curl_results.txt`). The token of test 1 is cut to save space.

```text
---- Authentication ----
1 | admin login | expected 200 | got 200 | OK
    body: {
    "access_token": "<token>"
}
2 | wrong password | expected 401 | got 401 | OK
    body: {
    "error": "Invalid credentials"
}
3 | unknown email | expected 401 | got 401 | OK
    body: {
    "error": "Invalid credentials"
}
4 | protected with token | expected 200 | got 200 | OK
    body: {
    "message": "Hello, user 36c9050e-ddd3-4c3b-9731-9f487208bbc1"
}
5 | protected without token | expected 401 | got 401 | OK
    body: {
  "msg": "Missing Authorization Header"
}
---- Users ----
6 | admin creates user 1 | expected 201 | got 201 | OK
    body: {
    "id": "3d63b743-571d-4027-8002-c55e6d2c19df",
    "message": "User successfully created"
}
7 | same email again | expected 400 | got 400 | OK
    body: {
    "error": "Email already registered"
}
8 | empty names and bad email | expected 400 | got 400 | OK
    body: {
    "error": "Invalid input data"
}
9 | create user without token | expected 401 | got 401 | OK
    body: {
  "msg": "Missing Authorization Header"
}
10 | normal user creates a user | expected 403 | got 403 | OK
    body: {
    "error": "Admin privileges required"
}
11 | get user (no password in the body) | expected 200 | got 200 | OK
    body: {
    "id": "3d63b743-571d-4027-8002-c55e6d2c19df",
    "first_name": "John",
    "last_name": "Doe",
    "email": "user1_14059@example.com"
}
12 | unknown user | expected 404 | got 404 | OK
    body: {
    "error": "User not found"
}
13 | list users | expected 200 | got 200 | OK
    body: [
    {
        "id": "36c9050e-ddd3-4c3b-9731-9f487208bbc1",
        "first_name": "Admin",
        "last_name": "HBnB",
        "email": "admin@hbnb.io"
    },
    {
        "id": "3d63b743-571d-4027-8002-c55e6d2c19df",
        "first_name": "John",
        "last_name": "Doe",
        "email": "user1_14059@example.com"
    },
    {
        "id": "0e28d490-a01c-4a33-bfd7-84589ad46bb8",
        "first_name": "Jane",
        "last_name": "Doe",
        "email": "user2_5454@example.com"
    }
]
14 | user changes his first name | expected 200 | got 200 | OK
    body: {
    "id": "3d63b743-571d-4027-8002-c55e6d2c19df",
    "first_name": "Johnny",
    "last_name": "Doe",
    "email": "user1_14059@example.com"
}
15 | user changes his email | expected 400 | got 400 | OK
    body: {
    "error": "You cannot modify email or password."
}
16 | user changes another user | expected 403 | got 403 | OK
    body: {
    "error": "Unauthorized action"
}
17 | admin changes an email | expected 200 | got 200 | OK
    body: {
    "id": "0e28d490-a01c-4a33-bfd7-84589ad46bb8",
    "first_name": "Jane",
    "last_name": "Doe",
    "email": "changed_31950@example.com"
}
---- Amenities ----
18 | admin creates amenity | expected 201 | got 201 | OK
    body: {
    "id": "70f967ab-26c6-465c-bcef-736347c33b17",
    "name": "Wi-Fi"
}
19 | normal user creates amenity | expected 403 | got 403 | OK
    body: {
    "error": "Admin privileges required"
}
20 | create amenity without token | expected 401 | got 401 | OK
    body: {
  "msg": "Missing Authorization Header"
}
21 | empty name | expected 400 | got 400 | OK
    body: {
    "error": "Invalid input data"
}
22 | list amenities | expected 200 | got 200 | OK
    body: [
    {
        "id": "8ece9bc4-7eab-4912-a4b4-0b9b260f0017",
        "name": "WiFi"
    },
    {
        "id": "2d3656ae-35fc-464d-a2d4-e7c7785b6e95",
        "name": "Swimming Pool"
    },
    {
        "id": "d1df762b-8ec6-4024-9c31-58c32e6d4ae9",
        "name": "Air Conditioning"
    },
    {
        "id": "70f967ab-26c6-465c-bcef-736347c33b17",
        "name": "Wi-Fi"
    }
]
23 | get amenity | expected 200 | got 200 | OK
    body: {
    "id": "70f967ab-26c6-465c-bcef-736347c33b17",
    "name": "Wi-Fi"
}
24 | unknown amenity | expected 404 | got 404 | OK
    body: {
    "error": "Amenity not found"
}
25 | admin updates amenity | expected 200 | got 200 | OK
    body: {
    "message": "Amenity updated successfully"
}
26 | normal user updates amenity | expected 403 | got 403 | OK
    body: {
    "error": "Admin privileges required"
}
---- Places ----
27 | user 1 creates a place | expected 201 | got 201 | OK
    body: {
    "id": "d52ecf31-872c-4988-b59c-87836cf970a5",
    "title": "Cozy Apartment",
    "description": "A nice place to stay",
    "price": 100.0,
    "latitude": 37.7749,
    "longitude": -122.4194,
    "owner_id": "3d63b743-571d-4027-8002-c55e6d2c19df"
}
28 | create place without token | expected 401 | got 401 | OK
    body: {
  "msg": "Missing Authorization Header"
}
29 | negative price | expected 400 | got 400 | OK
    body: {
    "error": "Invalid input data"
}
30 | latitude 100 | expected 400 | got 400 | OK
    body: {
    "error": "Invalid input data"
}
31 | list places (public) | expected 200 | got 200 | OK
    body: [
    {
        "id": "d52ecf31-872c-4988-b59c-87836cf970a5",
        "title": "Cozy Apartment",
        "price": 100.0,
        "latitude": 37.7749,
        "longitude": -122.4194
    }
]
32 | place details (public) | expected 200 | got 200 | OK
    body: {
    "id": "d52ecf31-872c-4988-b59c-87836cf970a5",
    "title": "Cozy Apartment",
    "description": "A nice place to stay",
    "price": 100.0,
    "latitude": 37.7749,
    "longitude": -122.4194,
    "owner": {
        "id": "3d63b743-571d-4027-8002-c55e6d2c19df",
        "first_name": "Johnny",
        "last_name": "Doe",
        "email": "user1_14059@example.com"
    },
    "amenities": [
        {
            "id": "70f967ab-26c6-465c-bcef-736347c33b17",
            "name": "Fast Wi-Fi"
        }
    ],
    "reviews": []
}
33 | unknown place | expected 404 | got 404 | OK
    body: {
    "error": "Place not found"
}
34 | owner updates the place | expected 200 | got 200 | OK
    body: {
    "message": "Place updated successfully"
}
35 | another user updates the place | expected 403 | got 403 | OK
    body: {
    "error": "Unauthorized action"
}
36 | admin updates the place | expected 200 | got 200 | OK
    body: {
    "message": "Place updated successfully"
}
---- Reviews ----
37 | user 2 creates a review | expected 201 | got 201 | OK
    body: {
    "id": "9789b3c5-6a0a-4a47-b340-3cc566e95bbb",
    "text": "Great place to stay!",
    "rating": 5,
    "user_id": "0e28d490-a01c-4a33-bfd7-84589ad46bb8",
    "place_id": "d52ecf31-872c-4988-b59c-87836cf970a5"
}
38 | owner reviews his own place | expected 400 | got 400 | OK
    body: {
    "error": "You cannot review your own place."
}
39 | second review of the same place | expected 400 | got 400 | OK
    body: {
    "error": "You have already reviewed this place."
}
40 | rating 6 | expected 400 | got 400 | OK
    body: {
    "error": "Invalid input data"
}
41 | create review without token | expected 401 | got 401 | OK
    body: {
  "msg": "Missing Authorization Header"
}
42 | list reviews | expected 200 | got 200 | OK
    body: [
    {
        "id": "9789b3c5-6a0a-4a47-b340-3cc566e95bbb",
        "text": "Great place to stay!",
        "rating": 5
    }
]
43 | get review | expected 200 | got 200 | OK
    body: {
    "id": "9789b3c5-6a0a-4a47-b340-3cc566e95bbb",
    "text": "Great place to stay!",
    "rating": 5,
    "user_id": "0e28d490-a01c-4a33-bfd7-84589ad46bb8",
    "place_id": "d52ecf31-872c-4988-b59c-87836cf970a5"
}
44 | author updates the review | expected 200 | got 200 | OK
    body: {
    "message": "Review updated successfully"
}
45 | another user updates the review | expected 403 | got 403 | OK
    body: {
    "error": "Unauthorized action"
}
46 | reviews of a place | expected 200 | got 200 | OK
    body: [
    {
        "id": "9789b3c5-6a0a-4a47-b340-3cc566e95bbb",
        "text": "Amazing stay!",
        "rating": 4
    }
]
47 | reviews of unknown place | expected 404 | got 404 | OK
    body: {
    "error": "Place not found"
}
48 | another user deletes the review | expected 403 | got 403 | OK
    body: {
    "error": "Unauthorized action"
}
49 | author deletes the review | expected 200 | got 200 | OK
    body: {
    "message": "Review deleted successfully"
}
50 | delete it again | expected 404 | got 404 | OK
    body: {
    "error": "Review not found"
}
51 | user 2 creates another review | expected 201 | got 201 | OK
    body: {
    "id": "1b75ffaf-beb0-452a-8307-427e75e848e9",
    "text": "Second try",
    "rating": 3,
    "user_id": "0e28d490-a01c-4a33-bfd7-84589ad46bb8",
    "place_id": "d52ecf31-872c-4988-b59c-87836cf970a5"
}
52 | admin deletes any review | expected 200 | got 200 | OK
    body: {
    "message": "Review deleted successfully"
}

All 52 tests are OK
```

## Notes

- The price of a place must be greater than 0.
- The first admin is inserted by `init_db.py`, because only an admin can
  create users.
- The password is never returned in any response.
- A review needs `rating` (1 to 5); the task 4 example without it returns 400.
