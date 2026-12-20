#!/bin/bash
# Runs the cURL tests of TESTING.md in order.
# The app must be running first (python3 run.py in another terminal).

BASE=${BASE:-http://127.0.0.1:5000/api/v1}
EMAIL="john$RANDOM@example.com"
EMAIL2="jane$RANDOM@example.com"

# send a request, the answer goes to STATUS and BODY
call() {
    if [ -n "$3" ]; then
        RESPONSE=$(curl -s -w "\n%{http_code}" -X "$1" "$BASE$2" \
            -H "Content-Type: application/json" -d "$3")
    else
        RESPONSE=$(curl -s -w "\n%{http_code}" -X "$1" "$BASE$2")
    fi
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

# get the id from the last answer
get_id() {
    echo "$BODY" | python3 -c "import sys, json; print(json.load(sys.stdin)['id'])"
}

FAILED=0

echo "---- Users ----"
call POST /users/ "{\"first_name\": \"John\", \"last_name\": \"Doe\", \"email\": \"$EMAIL\"}"
check 1 "create user" 201
USER_ID=$(get_id)

call POST /users/ "{\"first_name\": \"John\", \"last_name\": \"Doe\", \"email\": \"$EMAIL\"}"
check 2 "same email again" 400

call POST /users/ '{"first_name": "", "last_name": "", "email": "invalid-email"}'
check 3 "empty names and bad email" 400

call POST /users/ '{"first_name": "Jane"}'
check 4 "missing fields" 400

call GET /users/$USER_ID
check 5 "get user" 200

call GET /users/abc
check 6 "unknown user" 404

call GET /users/
check 7 "list users" 200

call PUT /users/$USER_ID "{\"first_name\": \"Jane\", \"last_name\": \"Doe\", \"email\": \"$EMAIL2\"}"
check 8 "update user" 200

echo "---- Amenities ----"
call POST /amenities/ '{"name": "Wi-Fi"}'
check 9 "create amenity" 201
AMENITY_ID=$(get_id)

call POST /amenities/ '{"name": ""}'
check 10 "empty name" 400

call GET /amenities/
check 11 "list amenities" 200

call GET /amenities/$AMENITY_ID
check 12 "get amenity" 200

call GET /amenities/abc
check 13 "unknown amenity" 404

call PUT /amenities/$AMENITY_ID '{"name": "Air Conditioning"}'
check 14 "update amenity" 200

echo "---- Places ----"
PLACE="\"title\": \"Cozy Apartment\", \"description\": \"A nice place to stay\", \"price\": 100.0, \"latitude\": 37.7749, \"longitude\": -122.4194"

call POST /places/ "{$PLACE, \"owner_id\": \"$USER_ID\", \"amenities\": [\"$AMENITY_ID\"]}"
check 15 "create place" 201
PLACE_ID=$(get_id)

call POST /places/ "{$PLACE, \"owner_id\": \"abc\"}"
check 16 "unknown owner" 400

call POST /places/ "{\"title\": \"House\", \"price\": -10, \"latitude\": 10, \"longitude\": 10, \"owner_id\": \"$USER_ID\"}"
check 17 "negative price" 400

call POST /places/ "{\"title\": \"House\", \"price\": 10, \"latitude\": 100, \"longitude\": 10, \"owner_id\": \"$USER_ID\"}"
check 18 "latitude 100" 400

call POST /places/ "{\"title\": \"House\", \"price\": 10, \"latitude\": 10, \"longitude\": -200, \"owner_id\": \"$USER_ID\"}"
check 19 "longitude -200" 400

call POST /places/ "{\"title\": \"\", \"price\": 10, \"latitude\": 10, \"longitude\": 10, \"owner_id\": \"$USER_ID\"}"
check 20 "empty title" 400

call GET /places/
check 21 "list places" 200

call GET /places/$PLACE_ID
check 22 "place details" 200

call GET /places/abc
check 23 "unknown place" 404

call PUT /places/$PLACE_ID '{"title": "Luxury Condo", "price": 200.0}'
check 24 "update place" 200

echo "---- Reviews ----"
call POST /reviews/ "{\"text\": \"Great place to stay!\", \"rating\": 5, \"user_id\": \"$USER_ID\", \"place_id\": \"$PLACE_ID\"}"
check 25 "create review" 201
REVIEW_ID=$(get_id)

call POST /reviews/ "{\"text\": \"Great place to stay!\", \"rating\": 6, \"user_id\": \"$USER_ID\", \"place_id\": \"$PLACE_ID\"}"
check 26 "rating 6" 400

call POST /reviews/ "{\"text\": \"Great place to stay!\", \"rating\": 5, \"user_id\": \"abc\", \"place_id\": \"$PLACE_ID\"}"
check 27 "unknown user" 400

call POST /reviews/ "{\"text\": \"\", \"rating\": 5, \"user_id\": \"$USER_ID\", \"place_id\": \"$PLACE_ID\"}"
check 28 "empty text" 400

call GET /reviews/
check 29 "list reviews" 200

call GET /reviews/$REVIEW_ID
check 30 "get review" 200

call PUT /reviews/$REVIEW_ID '{"text": "Amazing stay!", "rating": 4}'
check 31 "update review" 200

call GET /places/$PLACE_ID/reviews
check 32 "reviews of a place" 200

call GET /places/abc/reviews
check 33 "reviews of unknown place" 404

call DELETE /reviews/$REVIEW_ID
check 34 "delete review" 200

call DELETE /reviews/$REVIEW_ID
check 35 "delete it again" 404

echo
if [ $FAILED -eq 0 ]; then
    echo "All 35 tests are OK"
else
    echo "$FAILED test(s) failed"
fi
