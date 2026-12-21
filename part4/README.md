# HBnB - Part 4 (Simple Web Client)

Web client of HBnB made with HTML5, CSS3 and JavaScript (ES6). It uses the
API of Part 3 with the Fetch API.

## Files

```
part4/
├── index.html        list of places (price filter)
├── login.html        login form
├── place.html        details of a place, its reviews and the review form
├── add_review.html   page to add a review to a place
├── styles.css
├── scripts.js        the code of all the pages
└── images/           logo and icons
```

## How to run it

1. Install the new requirement of the API (it needs CORS, because the client
   and the API run in different ports) and start the API from the `part3`
   folder:

   ```
   source venv/bin/activate
   pip install -r requirements.txt
   python3 init_db.py        # only the first time
   python3 run.py            # http://127.0.0.1:5000
   ```

2. In another terminal, serve the client from the `part4` folder:

   ```
   python3 -m http.server 8000
   ```

3. Open `http://127.0.0.1:8000/index.html`.

The client must be opened from a server (not by double clicking the file),
because cookies do not work with `file://` pages. `API_URL` at the top of
`scripts.js` is the address of the API.

## How to test it

You need the admin (`admin@hbnb.io` / `admin1234`), a second user and a place
that is not owned by the user that writes the review. For example, create a
user and a place with Swagger (`http://127.0.0.1:5000/api/v1/`) or with cURL.

- **Login**: in `login.html`, a wrong password shows "Login failed: Invalid
  credentials". A correct one saves the cookie `token` (see it in the browser
  developer tools, Application > Cookies) and goes to `index.html`.
- **List of places**: the places are loaded from the API. The "Max Price"
  filter (10, 50, 100, All) hides the places that cost more, without
  reloading. The Login link disappears when the cookie `token` exists.
- **Place details**: the "View Details" button opens
  `place.html?id=<place_id>` with the host, price, description, amenities
  and reviews. The review form only shows if the user is logged in.
- **Add review**: `add_review.html?id=<place_id>` goes back to `index.html`
  if there is no token. It shows the name of the place, and sends the review.
  The messages of the API are shown (for example "You cannot review your own
  place." or "You have already reviewed this place.").

The token lasts 15 minutes. After that the API answers 401, and the client
deletes the cookie and goes to the login page.

To log out, delete the cookie `token` in the developer tools.
