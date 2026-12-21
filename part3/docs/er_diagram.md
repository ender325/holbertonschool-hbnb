# HBnB database diagram

Entity-Relationship diagram of the HBnB database (Mermaid.js).

```mermaid
erDiagram
    USERS {
        char36 id PK
        varchar first_name
        varchar last_name
        varchar email UK
        varchar password
        boolean is_admin
    }

    PLACES {
        char36 id PK
        varchar title
        text description
        decimal price
        float latitude
        float longitude
        char36 owner_id FK
    }

    REVIEWS {
        char36 id PK
        text text
        int rating
        char36 user_id FK
        char36 place_id FK
    }

    AMENITIES {
        char36 id PK
        varchar name UK
    }

    PLACE_AMENITY {
        char36 place_id PK, FK
        char36 amenity_id PK, FK
    }

    USERS ||--o{ PLACES : owns
    USERS ||--o{ REVIEWS : writes
    PLACES ||--o{ REVIEWS : receives
    PLACES ||--o{ PLACE_AMENITY : has
    AMENITIES ||--o{ PLACE_AMENITY : "belongs to"
```

## Relationships

- A user owns many places (`places.owner_id`), and each place has one owner.
- A user writes many reviews (`reviews.user_id`).
- A place receives many reviews (`reviews.place_id`). The pair
  `user_id` + `place_id` is unique, so a user reviews a place only once.
- Places and amenities are many-to-many. The table `place_amenity` joins
  them, and its primary key is the pair `place_id` + `amenity_id`.

## Extra: a possible Reservation table

A reservation would link a user (the guest) with a place for some dates.

```mermaid
erDiagram
    USERS ||--o{ RESERVATIONS : books
    PLACES ||--o{ RESERVATIONS : "is booked in"

    RESERVATIONS {
        char36 id PK
        char36 user_id FK
        char36 place_id FK
        date check_in
        date check_out
    }
```
