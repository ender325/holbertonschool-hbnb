# HBnB - Part 3

Backend of the HBnB application, built with Flask and flask-restx. Part 3
adds a database (SQLAlchemy), password hashing (bcrypt), JWT authentication
and roles (normal user / administrator).

## Structure

```
hbnb/
├── app/
│   ├── __init__.py          create_app(config), bcrypt, jwt and db
│   ├── api/v1/              presentation layer (endpoints)
│   │   ├── auth.py          login and a protected test endpoint
│   │   ├── users.py
│   │   ├── places.py
│   │   ├── reviews.py
│   │   └── amenities.py
│   ├── models/              business logic layer (SQLAlchemy models)
│   │   ├── base_model.py    id, created_at, updated_at, update()
│   │   ├── user.py
│   │   ├── place.py
│   │   ├── review.py
│   │   └── amenity.py
│   ├── services/
│   │   └── facade.py        HBnBFacade, links the API and the models
│   └── persistence/
│       ├── repository.py    Repository, InMemoryRepository and
│       │                    SQLAlchemyRepository
│       ├── user_repository.py
│       └── review_repository.py
├── sql/                     SQL scripts (tables, initial data, CRUD tests)
├── docs/                    ER diagram (Mermaid)
├── tests/                   unit tests and the cURL script
├── config.py
├── init_db.py               creates the admin and the amenities
├── run.py
└── requirements.txt
```

## Setup

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 init_db.py        # creates the tables, the admin and 3 amenities
python3 run.py
```

The API documentation (Swagger) is available at
`http://127.0.0.1:5000/api/v1/`. In Swagger, click "Authorize" and write
`Bearer <your_token>` to test the protected endpoints.

### Configuration

`create_app(config_class)` receives the configuration class. The default is
`config.DevelopmentConfig`.

| Class | Database |
|-------|----------|
| DevelopmentConfig | SQLite, file `instance/development.db` |
| TestingConfig | SQLite in memory (used by the tests) |
| ProductionConfig | MySQL, from the `DATABASE_URL` variable (needs `pip install pymysql`) |

For example: `DATABASE_URL="mysql+pymysql://user:pass@localhost/hbnb_prod"`
and `create_app("config.ProductionConfig")`. The `SECRET_KEY` variable is
also used to sign the JWT tokens, so set it in production.

## The administrator

Nobody can create the first admin through the API (only an admin can create
users), so `init_db.py` inserts it from `sql/insert_data.sql`:

- email: `admin@hbnb.io`
- password: `admin1234`
- id: `36c9050e-ddd3-4c3b-9731-9f487208bbc1`

## Authentication

1. `POST /api/v1/auth/login` with `{"email": ..., "password": ...}` returns
   `{"access_token": ...}`. The token has the user id as identity and the
   claim `is_admin`.
2. The protected endpoints need the header `Authorization: Bearer <token>`.
   Without a valid token the answer is 401.
3. Passwords are hashed with bcrypt and never returned by the API.

## Endpoints

| Method | Route | Who |
|--------|-------|-----|
| POST | /api/v1/auth/login | everybody |
| GET | /api/v1/auth/protected | logged user |
| POST | /api/v1/users/ | admin |
| GET | /api/v1/users/ and /api/v1/users/<user_id> | everybody |
| PUT | /api/v1/users/<user_id> | the same user (not email or password) or admin (everything) |
| POST | /api/v1/amenities/ | admin |
| PUT | /api/v1/amenities/<amenity_id> | admin |
| GET | /api/v1/amenities/ and /api/v1/amenities/<amenity_id> | everybody |
| POST | /api/v1/places/ | logged user (he is the owner) |
| PUT | /api/v1/places/<place_id> | the owner or admin |
| GET | /api/v1/places/ and /api/v1/places/<place_id> | everybody |
| GET | /api/v1/places/<place_id>/reviews | everybody |
| POST | /api/v1/reviews/ | logged user (not his own place, once per place) |
| PUT, DELETE | /api/v1/reviews/<review_id> | the author or admin |
| GET | /api/v1/reviews/ and /api/v1/reviews/<review_id> | everybody |

Errors are returned as `{"error": "..."}`: 400 invalid data, 401 no token or
bad credentials, 403 not allowed, 404 not found.

## Business logic layer

All the classes inherit from `BaseModel` (UUID `id`, `created_at`,
`updated_at`). The validation is done in the models with `@validates`, and
`update(data)` puts back the old values if one of them is invalid.

| Class | Attributes | Validation |
|-------|------------|------------|
| User | first_name, last_name, email, password, is_admin | names required, max 50; valid and unique email; password hashed |
| Place | title, description, price, latitude, longitude, owner | title required, max 100; price positive; latitude -90 to 90; longitude -180 to 180 |
| Review | text, rating, place, user | text required; rating an integer from 1 to 5; unique (user, place) |
| Amenity | name | required, max 50, unique |

Relationships: a User owns many Places and writes many Reviews, a Place has
many Reviews, and Places and Amenities are many-to-many (table
`place_amenity`).

## Database

- `sql/create_tables.sql`: all the tables, keys and constraints.
- `sql/insert_data.sql`: the admin and the amenities WiFi, Swimming Pool and
  Air Conditioning.
- `sql/test_crud.sql`: SELECT, INSERT, UPDATE and DELETE for every table.
- `docs/er_diagram.md`: the ER diagram (it shows on GitHub). `er_diagram.png`
  is the same diagram as an image.

The scripts work with SQLite and with MySQL, for example:

```
sqlite3 instance/development.db < sql/create_tables.sql
mysql -u user -p hbnb_prod < sql/create_tables.sql
```

## Tests

From the `hbnb` folder:

```
python3 -m unittest discover -s tests -t .
```

For the cURL tests, start the app and, in another terminal, run
`bash tests/curl_tests.sh`. The results are in `TESTING.md`.
