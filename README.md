# HBnB Evolution

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-REST%20API-000000?logo=flask&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-ORM-D71F00)
![JWT](https://img.shields.io/badge/Auth-JWT-FB015B)
![HTML5 CSS3 JS](https://img.shields.io/badge/Client-HTML5%20%7C%20CSS3%20%7C%20JavaScript-E34F26)

HBnB Evolution is a simplified clone of Airbnb, built step by step for
Holberton School. Users can register, list places to stay, add amenities to
them and write reviews. The project goes from the first design documents to a
working application with a REST API, a database, authentication and a web
client.

## The four parts

| Part | Folder | What it contains |
|------|--------|------------------|
| 1 | [`part1/`](part1/) | Technical documentation: the architecture and the design of the application (UML diagrams) |
| 2 | [`part2/`](part2/) | Business logic and REST API with Flask and flask-restx, with the data stored in memory |
| 3 | [`part3/`](part3/) | Database (SQLAlchemy), password hashing, JWT authentication and roles (user / administrator) |
| 4 | [`part4/`](part4/) | Web client in HTML5, CSS3 and JavaScript that uses the API |

Each part builds on the previous one. The final application is Part 3 (the
API) together with Part 4 (the client).

## Architecture

The application has three layers. The API never touches the database
directly: it always goes through the facade.

```mermaid
flowchart LR
    Client["Web client<br>HTML, CSS, JS"] -->|HTTP + JWT| API["API layer<br>Flask-RESTx"]
    API --> Facade["HBnBFacade"]
    Facade --> Models["Business logic<br>SQLAlchemy models"]
    Facade --> Repos["Repositories"]
    Repos --> DB[("SQLite / MySQL")]
```

- **Presentation layer** (`app/api/v1/`): the endpoints, the input validation
  and the access rules.
- **Business logic layer** (`app/models/`): User, Place, Review and Amenity,
  with their validation and relationships.
- **Persistence layer** (`app/persistence/`): a repository interface with an
  in-memory version (Part 2) and a SQLAlchemy version (Part 3).
- **Facade** (`app/services/facade.py`): the single entry point between the
  API and the other layers.

## Features

- Registration of users by an administrator, and login with a JWT token.
- Passwords hashed with bcrypt. They are never returned by the API.
- Roles: a normal user can only change his own data, places and reviews. An
  administrator can change everything.
- Places with owner, price, location and amenities.
- Reviews with a rating from 1 to 5. Nobody can review his own place, and a
  user can review a place only once.
- Swagger documentation of the API.
- A web client with login, a list of places with a price filter, the details
  of a place with its reviews, and a form to add a review.

## Quick start

You need Python 3.12. All the commands start from the root of the repository.

**1. Start the API** (Part 3):

```bash
cd part3
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 init_db.py        # creates the tables, the admin and 3 amenities
python3 run.py            # http://127.0.0.1:5000
```

The API documentation (Swagger) is at `http://127.0.0.1:5000/api/v1/`.

**2. Start the web client** (Part 4), in another terminal:

```bash
cd part4
python3 -m http.server 8000
```

Then open `http://127.0.0.1:8000/index.html`.

**Administrator for development:** `admin@hbnb.io` with the password
`admin1234`. It is inserted by `init_db.py`, because only an administrator can
create users. Change it if the application is used for something real.

## API endpoints

| Method | Route | Who can use it |
|--------|-------|----------------|
| POST | `/api/v1/auth/login` | everybody |
| GET | `/api/v1/auth/protected` | a logged user |
| POST | `/api/v1/users/` | administrator |
| GET | `/api/v1/users/`, `/api/v1/users/<user_id>` | everybody |
| PUT | `/api/v1/users/<user_id>` | the same user (not email or password) or an administrator |
| POST, PUT | `/api/v1/amenities/`, `/api/v1/amenities/<amenity_id>` | administrator |
| GET | `/api/v1/amenities/`, `/api/v1/amenities/<amenity_id>` | everybody |
| POST | `/api/v1/places/` | a logged user (he is the owner) |
| PUT | `/api/v1/places/<place_id>` | the owner or an administrator |
| GET | `/api/v1/places/`, `/api/v1/places/<place_id>`, `/api/v1/places/<place_id>/reviews` | everybody |
| POST | `/api/v1/reviews/` | a logged user (not his own place, once per place) |
| PUT, DELETE | `/api/v1/reviews/<review_id>` | the author or an administrator |
| GET | `/api/v1/reviews/`, `/api/v1/reviews/<review_id>` | everybody |

The protected endpoints need the header `Authorization: Bearer

## AUTHOR
* Kevin Rodriguez (https://github.com/ender325)
