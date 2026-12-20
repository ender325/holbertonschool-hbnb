# Testing

Start the app with `python3 run.py` and run the commands below from another
terminal. The "Actual" column is the HTTP status code I got.

Replace `<user_id>`, `<place_id>` and so on with the ids returned by the
previous commands.

## Users

| # | Test | Command | Expected | Actual |
|---|------|---------|----------|--------|
| 1 | Create user | `curl -X POST http://127.0.0.1:5000/api/v1/users/ -H "Content-Type: application/json" -d '{"first_name": "John", "last_name": "Doe", "email": "john.doe@example.com"}'` | 201 with id | 201 |
| 2 | Same email again | same command as 1 | 400 Email already registered | 400 |
| 3 | Empty names, bad email | `curl -X POST http://127.0.0.1:5000/api/v1/users/ -H "Content-Type: application/json" -d '{"first_name": "", "last_name": "", "email": "invalid-email"}'` | 400 Invalid input data | 400 |
| 4 | Missing field | `curl -X POST http://127.0.0.1:5000/api/v1/users/ -H "Content-Type: application/json" -d '{"first_name": "Jane"}'` | 400 | 400 |
| 5 | Get user | `curl http://127.0.0.1:5000/api/v1/users/<user_id>` | 200 | 200 |
| 6 | Unknown user | `curl http://127.0.0.1:5000/api/v1/users/abc` | 404 | 404 |
| 7 | List users | `curl http://127.0.0.1:5000/api/v1/users/` | 200 list | 200 |
| 8 | Update user | `curl -X PUT http://127.0.0.1:5000/api/v1/users/<user_id> -H "Content-Type: application/json" -d '{"first_name": "Jane", "last_name": "Doe", "email": "jane.doe@example.com"}'` | 200 | 200 |

## Amenities

| # | Test | Command | Expected | Actual |
|---|------|---------|----------|--------|
| 9 | Create amenity | `curl -X POST http://127.0.0.1:5000/api/v1/amenities/ -H "Content-Type: application/json" -d '{"name": "Wi-Fi"}'` | 201 | 201 |
| 10 | Empty name | `curl -X POST http://127.0.0.1:5000/api/v1/amenities/ -H "Content-Type: application/json" -d '{"name": ""}'` | 400 | 400 |
| 11 | List amenities | `curl http://127.0.0.1:5000/api/v1/amenities/` | 200 | 200 |
| 12 | Get amenity | `curl http://127.0.0.1:5000/api/v1/amenities/<amenity_id>` | 200 | 200 |
| 13 | Unknown amenity | `curl http://127.0.0.1:5000/api/v1/amenities/abc` | 404 | 404 |
| 14 | Update amenity | `curl -X PUT http://127.0.0.1:5000/api/v1/amenities/<amenity_id> -H "Content-Type: application/json" -d '{"name": "Air Conditioning"}'` | 200 message | 200 |

## Places

| # | Test | Command | Expected | Actual |
|---|------|---------|----------|--------|
| 15 | Create place | `curl -X POST http://127.0.0.1:5000/api/v1/places/ -H "Content-Type: application/json" -d '{"title": "Cozy Apartment", "description": "A nice place to stay", "price": 100.0, "latitude": 37.7749, "longitude": -122.4194, "owner_id": "<user_id>", "amenities": ["<amenity_id>"]}'` | 201 | 201 |
| 16 | Unknown owner | same as 15 with `"owner_id": "abc"` | 400 | 400 |
| 17 | Negative price | same as 15 with `"price": -10` | 400 | 400 |
| 18 | Latitude 100 | same as 15 with `"latitude": 100` | 400 | 400 |
| 19 | Longitude -200 | same as 15 with `"longitude": -200` | 400 | 400 |
| 20 | Empty title | same as 15 with `"title": ""` | 400 | 400 |
| 21 | List places | `curl http://127.0.0.1:5000/api/v1/places/` | 200 | 200 |
| 22 | Place details | `curl http://127.0.0.1:5000/api/v1/places/<place_id>` | 200 with owner, amenities, reviews | 200 |
| 23 | Unknown place | `curl http://127.0.0.1:5000/api/v1/places/abc` | 404 | 404 |
| 24 | Update place | `curl -X PUT http://127.0.0.1:5000/api/v1/places/<place_id> -H "Content-Type: application/json" -d '{"title": "Luxury Condo", "price": 200.0}'` | 200 | 200 |

## Reviews

| # | Test | Command | Expected | Actual |
|---|------|---------|----------|--------|
| 25 | Create review | `curl -X POST http://127.0.0.1:5000/api/v1/reviews/ -H "Content-Type: application/json" -d '{"text": "Great place to stay!", "rating": 5, "user_id": "<user_id>", "place_id": "<place_id>"}'` | 201 | 201 |
| 26 | Rating 6 | same as 25 with `"rating": 6` | 400 | 400 |
| 27 | Unknown user | same as 25 with `"user_id": "abc"` | 400 | 400 |
| 28 | Empty text | same as 25 with `"text": ""` | 400 | 400 |
| 29 | List reviews | `curl http://127.0.0.1:5000/api/v1/reviews/` | 200 | 200 |
| 30 | Get review | `curl http://127.0.0.1:5000/api/v1/reviews/<review_id>` | 200 | 200 |
| 31 | Update review | `curl -X PUT http://127.0.0.1:5000/api/v1/reviews/<review_id> -H "Content-Type: application/json" -d '{"text": "Amazing stay!", "rating": 4}'` | 200 | 200 |
| 32 | Reviews of a place | `curl http://127.0.0.1:5000/api/v1/places/<place_id>/reviews` | 200 list | 200 |
| 33 | Reviews of unknown place | `curl http://127.0.0.1:5000/api/v1/places/abc/reviews` | 404 | 404 |
| 34 | Delete review | `curl -X DELETE http://127.0.0.1:5000/api/v1/reviews/<review_id>` | 200 | 200 |
| 35 | Delete it again | same as 34 | 404 | 404 |

## Automatic tests

```
python3 -m unittest discover -s tests -t .
```

## Notes

- A place price must be greater than 0 (the tasks say "positive").
- Only reviews can be deleted in this part.
- The data is stored in memory, so restart the app to start clean.

## Results of the test run

Output of `bash tests/curl_tests.sh` with the app running:

```text
---- Users ----
1 | create user | expected 201 | got 201 | OK
    body: {
    "id": "ecfe6e89-fe5a-4f8d-822e-7ffd4aefb727",
    "first_name": "John",
    "last_name": "Doe",
    "email": "john11307@example.com"
}
2 | same email again | expected 400 | got 400 | OK
    body: {
    "error": "Email already registered"
}
3 | empty names and bad email | expected 400 | got 400 | OK
    body: {
    "error": "Invalid input data"
}
4 | missing fields | expected 400 | got 400 | OK
    body: {
    "errors": {
        "email": "'email' is a required property",
        "last_name": "'last_name' is a required property"
    },
    "message": "Input payload validation failed"
}
5 | get user | expected 200 | got 200 | OK
    body: {
    "id": "ecfe6e89-fe5a-4f8d-822e-7ffd4aefb727",
    "first_name": "John",
    "last_name": "Doe",
    "email": "john11307@example.com"
}
6 | unknown user | expected 404 | got 404 | OK
    body: {
    "error": "User not found"
}
7 | list users | expected 200 | got 200 | OK
    body: [
    {
        "id": "eb1e80a3-01c3-4d75-9ce5-420671259eff",
        "first_name": "John",
        "last_name": "Doe",
        "email": "john.doe@example.com"
    },
    {
        "id": "e2a3a49f-74a1-4eda-8979-b3ccaf183ba0",
        "first_name": "Jane",
        "last_name": "Doe",
        "email": "jane20820@example.com"
    },
    {
        "id": "ecfe6e89-fe5a-4f8d-822e-7ffd4aefb727",
        "first_name": "John",
        "last_name": "Doe",
        "email": "john11307@example.com"
    }
]
8 | update user | expected 200 | got 200 | OK
    body: {
    "id": "ecfe6e89-fe5a-4f8d-822e-7ffd4aefb727",
    "first_name": "Jane",
    "last_name": "Doe",
    "email": "jane22028@example.com"
}
---- Amenities ----
9 | create amenity | expected 201 | got 201 | OK
    body: {
    "id": "3c1eb0bf-0044-41d3-afe2-feb5f293c489",
    "name": "Wi-Fi"
}
10 | empty name | expected 400 | got 400 | OK
    body: {
    "error": "Invalid input data"
}
11 | list amenities | expected 200 | got 200 | OK
    body: [
    {
        "id": "cb6456dd-48f9-4b05-a6ed-bca885820999",
        "name": "Air Conditioning"
    },
    {
        "id": "3c1eb0bf-0044-41d3-afe2-feb5f293c489",
        "name": "Wi-Fi"
    }
]
12 | get amenity | expected 200 | got 200 | OK
    body: {
    "id": "3c1eb0bf-0044-41d3-afe2-feb5f293c489",
    "name": "Wi-Fi"
}
13 | unknown amenity | expected 404 | got 404 | OK
    body: {
    "error": "Amenity not found"
}
14 | update amenity | expected 200 | got 200 | OK
    body: {
    "message": "Amenity updated successfully"
}
---- Places ----
15 | create place | expected 201 | got 201 | OK
    body: {
    "id": "dea9d930-0091-470b-b3da-6e43c9a02663",
    "title": "Cozy Apartment",
    "description": "A nice place to stay",
    "price": 100.0,
    "latitude": 37.7749,
    "longitude": -122.4194,
    "owner_id": "ecfe6e89-fe5a-4f8d-822e-7ffd4aefb727"
}
16 | unknown owner | expected 400 | got 400 | OK
    body: {
    "error": "Invalid input data"
}
17 | negative price | expected 400 | got 400 | OK
    body: {
    "error": "Invalid input data"
}
18 | latitude 100 | expected 400 | got 400 | OK
    body: {
    "error": "Invalid input data"
}
19 | longitude -200 | expected 400 | got 400 | OK
    body: {
    "error": "Invalid input data"
}
20 | empty title | expected 400 | got 400 | OK
    body: {
    "error": "Invalid input data"
}
21 | list places | expected 200 | got 200 | OK
    body: [
    {
        "id": "53990f56-66eb-4be5-a4ad-1ff23795e505",
        "title": "Luxury Condo",
        "latitude": 37.7749,
        "longitude": -122.4194
    },
    {
        "id": "dea9d930-0091-470b-b3da-6e43c9a02663",
        "title": "Cozy Apartment",
        "latitude": 37.7749,
        "longitude": -122.4194
    }
]
22 | place details | expected 200 | got 200 | OK
    body: {
    "id": "dea9d930-0091-470b-b3da-6e43c9a02663",
    "title": "Cozy Apartment",
    "description": "A nice place to stay",
    "price": 100.0,
    "latitude": 37.7749,
    "longitude": -122.4194,
    "owner": {
        "id": "ecfe6e89-fe5a-4f8d-822e-7ffd4aefb727",
        "first_name": "Jane",
        "last_name": "Doe",
        "email": "jane22028@example.com"
    },
    "amenities": [
        {
            "id": "3c1eb0bf-0044-41d3-afe2-feb5f293c489",
            "name": "Air Conditioning"
        }
    ],
    "reviews": []
}
23 | unknown place | expected 404 | got 404 | OK
    body: {
    "error": "Place not found"
}
24 | update place | expected 200 | got 200 | OK
    body: {
    "message": "Place updated successfully"
}
---- Reviews ----
25 | create review | expected 201 | got 201 | OK
    body: {
    "id": "607e46bd-05da-4200-a88f-a6cafae00316",
    "text": "Great place to stay!",
    "rating": 5,
    "user_id": "ecfe6e89-fe5a-4f8d-822e-7ffd4aefb727",
    "place_id": "dea9d930-0091-470b-b3da-6e43c9a02663"
}
26 | rating 6 | expected 400 | got 400 | OK
    body: {
    "error": "Invalid input data"
}
27 | unknown user | expected 400 | got 400 | OK
    body: {
    "error": "Invalid input data"
}
28 | empty text | expected 400 | got 400 | OK
    body: {
    "error": "Invalid input data"
}
29 | list reviews | expected 200 | got 200 | OK
    body: [
    {
        "id": "607e46bd-05da-4200-a88f-a6cafae00316",
        "text": "Great place to stay!",
        "rating": 5
    }
]
30 | get review | expected 200 | got 200 | OK
    body: {
    "id": "607e46bd-05da-4200-a88f-a6cafae00316",
    "text": "Great place to stay!",
    "rating": 5,
    "user_id": "ecfe6e89-fe5a-4f8d-822e-7ffd4aefb727",
    "place_id": "dea9d930-0091-470b-b3da-6e43c9a02663"
}
31 | update review | expected 200 | got 200 | OK
    body: {
    "message": "Review updated successfully"
}
32 | reviews of a place | expected 200 | got 200 | OK
    body: [
    {
        "id": "607e46bd-05da-4200-a88f-a6cafae00316",
        "text": "Amazing stay!",
        "rating": 4
    }
]
33 | reviews of unknown place | expected 404 | got 404 | OK
    body: {
    "error": "Place not found"
}
34 | delete review | expected 200 | got 200 | OK
    body: {
    "message": "Review deleted successfully"
}
35 | delete it again | expected 404 | got 404 | OK
    body: {
    "error": "Review not found"
}

All 35 tests are OK
```
## Swagger documentation

Screenshots of `http://127.0.0.1:5000/api/v1/`: see the `Screenshots/` folder.
