-- CRUD tests for every table. At the end everything created here is deleted.
-- Run it after create_tables.sql and insert_data.sql

-- READ: the admin and the amenities
SELECT id, first_name, last_name, email, is_admin FROM users;
SELECT id, name FROM amenities;

-- CREATE: a user, a place, a review and an amenity for the place
INSERT INTO users (id, first_name, last_name, email, password, is_admin)
VALUES ('11111111-1111-4111-8111-111111111111', 'John', 'Doe',
        'john.doe@example.com', 'not-a-real-hash', FALSE);

INSERT INTO places (id, title, description, price, latitude, longitude,
                    owner_id)
VALUES ('22222222-2222-4222-8222-222222222222', 'Cozy Apartment',
        'A nice place to stay', 100.00, 37.7749, -122.4194,
        '36c9050e-ddd3-4c3b-9731-9f487208bbc1');

INSERT INTO reviews (id, text, rating, user_id, place_id)
VALUES ('33333333-3333-4333-8333-333333333333', 'Great stay!', 5,
        '11111111-1111-4111-8111-111111111111',
        '22222222-2222-4222-8222-222222222222');

INSERT INTO place_amenity (place_id, amenity_id)
SELECT '22222222-2222-4222-8222-222222222222', id
FROM amenities WHERE name = 'WiFi';

-- READ with JOINs: place with its owner, reviews and amenities
SELECT p.title, u.email AS owner
FROM places p JOIN users u ON p.owner_id = u.id;

SELECT r.text, r.rating, u.email AS author
FROM reviews r JOIN users u ON r.user_id = u.id
WHERE r.place_id = '22222222-2222-4222-8222-222222222222';

SELECT p.title, a.name AS amenity
FROM places p
JOIN place_amenity pa ON pa.place_id = p.id
JOIN amenities a ON a.id = pa.amenity_id;

-- UPDATE
UPDATE users SET first_name = 'Johnny'
WHERE id = '11111111-1111-4111-8111-111111111111';
UPDATE places SET price = 150.00
WHERE id = '22222222-2222-4222-8222-222222222222';
UPDATE reviews SET rating = 4
WHERE id = '33333333-3333-4333-8333-333333333333';
UPDATE amenities SET name = 'Wi-Fi' WHERE name = 'WiFi';

SELECT first_name FROM users WHERE email = 'john.doe@example.com';
SELECT price FROM places WHERE title = 'Cozy Apartment';
SELECT rating FROM reviews;
SELECT name FROM amenities;

-- These two must FAIL (uncomment one to try it):
-- a second review of the same user for the same place (unique constraint)
-- INSERT INTO reviews (id, text, rating, user_id, place_id)
-- VALUES ('44444444-4444-4444-8444-444444444444', 'Again', 3,
--         '11111111-1111-4111-8111-111111111111',
--         '22222222-2222-4222-8222-222222222222');
-- a rating out of the range 1-5 (check constraint)
-- UPDATE reviews SET rating = 9;

-- DELETE (children first because of the foreign keys)
DELETE FROM place_amenity
WHERE place_id = '22222222-2222-4222-8222-222222222222';
DELETE FROM reviews WHERE id = '33333333-3333-4333-8333-333333333333';
DELETE FROM places WHERE id = '22222222-2222-4222-8222-222222222222';
DELETE FROM users WHERE id = '11111111-1111-4111-8111-111111111111';
UPDATE amenities SET name = 'WiFi' WHERE name = 'Wi-Fi';
