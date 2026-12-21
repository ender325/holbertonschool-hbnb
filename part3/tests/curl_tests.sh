#!/bin/bash
# Runs the cURL tests in order.
# Before: python3 init_db.py (creates the admin) and python3 run.py
# (in another terminal).

BASE=${BASE:-http://127.0.0.1:5000/api/v1}
EMAIL1="user1_$RANDOM@example.com"
EMAIL2="user2_$RANDOM@example.com"
PASSWORD="password123"

# send a request: call METHOD URL DATA TOKEN (DATA and TOKEN can be "")
# the answer goes to STATUS and BODY
call() {
    ARGS=(-s -w "\n%{http_code}" -X "$1" "$BASE$2")
    if [ -n "$3" ]; then
        ARGS+=(-H "Content-Type: application/json" -d "$3")
    fi
    if [ -n "$4" ]; then
        ARGS+=(-H "Authorization: Bearer $4")
    fi
    RESPONSE=$(curl "${ARGS[@]}")
    STATUS=$(echo "$RESPONSE" | tail -n 1)
    BODY=$(echo "$RESPONSE" | sed '$d')
}

# compare the status with the expected one
check() {
    if [ "$STATUS" = "$3" ]; then
        RESULT="OK"
    else
        RESULT="FAIL"
        FAILED=$((FAILED + 1))
    fi
    echo "$1 | $2 | expected $3 | got $STATUS | $RESULT"
    echo "    body: $BODY"
}

# get a field from the last answer
get_field() {
    echo "$BODY" | python3 -c "import sys, json; print(json.load(sys.stdin)['$1'])"
}

FAILED=0

echo "---- Authentication ----"
call POST /auth/login '{"email": "admin@hbnb.io", "password": "admin1234"}'
check 1 "admin login" 200
if [ "$STATUS" != "200" ]; then
    echo "The admin can't log in. Did you run python3 init_db.py ?"
    exit 1
fi
ADMIN_TOKEN=$(get_field access_token)

call POST /auth/login '{"email": "admin@hbnb.io", "password": "wrong"}'
check 2 "wrong password" 401

call POST /auth/login '{"email": "nobody@hbnb.io", "password": "admin1234"}'
check 3 "unknown email" 401

call GET /auth/protected "" "$ADMIN_TOKEN"
check 4 "protected with token" 200

call GET /auth/protected
check 5 "protected without token" 401

echo "---- Users ----"
call POST /users/ "{\"first_name\": \"John\", \"last_name\": \"Doe\", \"email\": \"$EMAIL1\", \"password\": \"$PASSWORD\"}" "$ADMIN_TOKEN"
check 6 "admin creates user 1" 201
USER1_ID=$(get_field id)

call POST /users/ "{\"first_name\": \"Jane\", \"last_name\": \"Doe\", \"email\": \"$EMAIL1\", \"password\": \"$PASSWORD\"}" "$ADMIN_TOKEN"
check 7 "same email again" 400

call POST /users/ '{"first_name": "", "last_name": "", "email": "invalid-email", "password": "x"}' "$ADMIN_TOKEN"
check 8 "empty names and bad email" 400

call POST /users/ "{\"first_name\": \"Jane\", \"last_name\": \"Doe\", \"email\": \"$EMAIL2\", \"password\": \"$PASSWORD\"}"
check 9 "create user without token" 401

# user 1 logs in, then tries to create a user
call POST /auth/login "{\"email\": \"$EMAIL1\", \"password\": \"$PASSWORD\"}"
USER1_TOKEN=$(get_field access_token)
call POST /users/ "{\"first_name\": \"Jane\", \"last_name\": \"Doe\", \"email\": \"$EMAIL2\", \"password\": \"$PASSWORD\"}" "$USER1_TOKEN"
check 10 "normal user creates a user" 403

call POST /users/ "{\"first_name\": \"Jane\", \"last_name\": \"Doe\", \"email\": \"$EMAIL2\", \"password\": \"$PASSWORD\"}" "$ADMIN_TOKEN"
USER2_ID=$(get_field id)
call POST /auth/login "{\"email\": \"$EMAIL2\", \"password\": \"$PASSWORD\"}"
USER2_TOKEN=$(get_field access_token)

call GET /users/$USER1_ID
check 11 "get user (no password in the body)" 200

call GET /users/abc
check 12 "unknown user" 404

call GET /users/
check 13 "list users" 200

call PUT /users/$USER1_ID '{"first_name": "Johnny"}' "$USER1_TOKEN"
check 14 "user changes his first name" 200

call PUT /users/$USER1_ID '{"email": "new@example.com"}' "$USER1_TOKEN"
check 15 "user changes his email" 400

call PUT /users/$USER2_ID '{"first_name": "Hacker"}' "$USER1_TOKEN"
check 16 "user changes another user" 403

call PUT /users/$USER2_ID "{\"email\": \"changed_$RANDOM@example.com\"}" "$ADMIN_TOKEN"
check 17 "admin changes an email" 200

echo "---- Amenities ----"
call POST /amenities/ '{"name": "Wi-Fi"}' "$ADMIN_TOKEN"
check 18 "admin creates amenity" 201
AMENITY_ID=$(get_field id)

call POST /amenities/ '{"name": "Parking"}' "$USER1_TOKEN"
check 19 "normal user creates amenity" 403

call POST /amenities/ '{"name": "Parking"}'
check 20 "create amenity without token" 401

call POST /amenities/ '{"name": ""}' "$ADMIN_TOKEN"
check 21 "empty name" 400

call GET /amenities/
check 22 "list amenities" 200

call GET /amenities/$AMENITY_ID
check 23 "get amenity" 200

call GET /amenities/abc
check 24 "unknown amenity" 404

call PUT /amenities/$AMENITY_ID '{"name": "Fast Wi-Fi"}' "$ADMIN_TOKEN"
check 25 "admin updates amenity" 200

call PUT /amenities/$AMENITY_ID '{"name": "Pool"}' "$USER1_TOKEN"
check 26 "normal user updates amenity" 403

echo "---- Places ----"
PLACE="\"title\": \"Cozy Apartment\", \"description\": \"A nice place to stay\", \"price\": 100.0, \"latitude\": 37.7749, \"longitude\": -122.4194"

call POST /places/ "{$PLACE, \"amenities\": [\"$AMENITY_ID\"]}" "$USER1_TOKEN"
check 27 "user 1 creates a place" 201
PLACE_ID=$(get_field id)

call POST /places/ "{$PLACE}"
check 28 "create place without token" 401

call POST /places/ "{\"title\": \"House\", \"price\": -10, \"latitude\": 10, \"longitude\": 10}" "$USER1_TOKEN"
check 29 "negative price" 400

call POST /places/ "{\"title\": \"House\", \"price\": 10, \"latitude\": 100, \"longitude\": 10}" "$USER1_TOKEN"
check 30 "latitude 100" 400

call GET /places/
check 31 "list places (public)" 200

call GET /places/$PLACE_ID
check 32 "place details (public)" 200

call GET /places/abc
check 33 "unknown place" 404

call PUT /places/$PLACE_ID '{"title": "Luxury Condo", "price": 200.0}' "$USER1_TOKEN"
check 34 "owner updates the place" 200

call PUT /places/$PLACE_ID '{"title": "Mine now"}' "$USER2_TOKEN"
check 35 "another user updates the place" 403

call PUT /places/$PLACE_ID '{"title": "Changed by admin"}' "$ADMIN_TOKEN"
check 36 "admin updates the place" 200

echo "---- Reviews ----"
call POST /reviews/ "{\"text\": \"Great place to stay!\", \"rating\": 5, \"place_id\": \"$PLACE_ID\"}" "$USER2_TOKEN"
check 37 "user 2 creates a review" 201
REVIEW_ID=$(get_field id)

call POST /reviews/ "{\"text\": \"My place is great\", \"rating\": 5, \"place_id\": \"$PLACE_ID\"}" "$USER1_TOKEN"
check 38 "owner reviews his own place" 400

call POST /reviews/ "{\"text\": \"Again\", \"rating\": 4, \"place_id\": \"$PLACE_ID\"}" "$USER2_TOKEN"
check 39 "second review of the same place" 400

call POST /reviews/ "{\"text\": \"Nice\", \"rating\": 6, \"place_id\": \"$PLACE_ID\"}" "$ADMIN_TOKEN"
check 40 "rating 6" 400

call POST /reviews/ "{\"text\": \"Nice\", \"rating\": 5, \"place_id\": \"$PLACE_ID\"}"
check 41 "create review without token" 401

call GET /reviews/
check 42 "list reviews" 200

call GET /reviews/$REVIEW_ID
check 43 "get review" 200

call PUT /reviews/$REVIEW_ID '{"text": "Amazing stay!", "rating": 4}' "$USER2_TOKEN"
check 44 "author updates the review" 200

call PUT /reviews/$REVIEW_ID '{"text": "Hacked"}' "$USER1_TOKEN"
check 45 "another user updates the review" 403

call GET /places/$PLACE_ID/reviews
check 46 "reviews of a place" 200

call GET /places/abc/reviews
check 47 "reviews of unknown place" 404

call DELETE /reviews/$REVIEW_ID "" "$USER1_TOKEN"
check 48 "another user deletes the review" 403

call DELETE /reviews/$REVIEW_ID "" "$USER2_TOKEN"
check 49 "author deletes the review" 200

call DELETE /reviews/$REVIEW_ID "" "$USER2_TOKEN"
check 50 "delete it again" 404

call POST /reviews/ "{\"text\": \"Second try\", \"rating\": 3, \"place_id\": \"$PLACE_ID\"}" "$USER2_TOKEN"
check 51 "user 2 creates another review" 201
REVIEW_ID=$(get_field id)

call DELETE /reviews/$REVIEW_ID "" "$ADMIN_TOKEN"
check 52 "admin deletes any review" 200

echo
if [ $FAILED -eq 0 ]; then
    echo "All 52 tests are OK"
else
    echo "$FAILED test(s) failed"
fi
