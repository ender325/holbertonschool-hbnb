-- Initial data: the administrator and three amenities
-- The password of the admin is admin1234 (hashed with bcrypt)

INSERT INTO users (id, first_name, last_name, email, password, is_admin,
                   created_at, updated_at)
VALUES (
    '36c9050e-ddd3-4c3b-9731-9f487208bbc1',
    'Admin',
    'HBnB',
    'admin@hbnb.io',
    '$2b$12$c8ALKbYdY.fgYLOl.vv/NuQ6qrlElDcApOOjB/amjKVIeABUb4c1C',
    TRUE,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
);

INSERT INTO amenities (id, name, created_at, updated_at) VALUES
    ('8ece9bc4-7eab-4912-a4b4-0b9b260f0017', 'WiFi', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
    ('2d3656ae-35fc-464d-a2d4-e7c7785b6e95', 'Swimming Pool', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
    ('d1df762b-8ec6-4024-9c31-58c32e6d4ae9', 'Air Conditioning', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);
