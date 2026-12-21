/*
  Web client of HBnB (Part 4).
  The same file is used by all the pages: at the end of the file, the
  DOMContentLoaded listener looks at which elements the page has and runs
  the code of that page.
*/

// the Flask API of Part 3 must be running here
const API_URL = 'http://127.0.0.1:5000/api/v1';


/* ---------- helpers ---------- */

// returns the value of a cookie, or null if it does not exist
function getCookie(name) {
    const cookies = document.cookie.split('; ');
    for (const cookie of cookies) {
        const parts = cookie.split('=');
        if (parts[0] === name) {
            return parts[1];
        }
    }
    return null;
}

function deleteCookie(name) {
    document.cookie = `${name}=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT`;
}

// gets the place id from the url: place.html?id=<place_id>
function getPlaceIdFromURL() {
    const params = new URLSearchParams(window.location.search);
    return params.get('id');
}

// writes a message in a <p>. kind is 'error' or 'success'
function showMessage(element, text, kind) {
    element.textContent = text;
    element.className = kind;
}

// reads the error text of an API response
async function getErrorText(response) {
    try {
        const data = await response.json();
        return data.error || data.message || data.msg || 'Unknown error';
    } catch (error) {
        return 'Unknown error';
    }
}

// the login link is only shown if the user is not logged in
function showLoginLink(token) {
    const loginLink = document.getElementById('login-link');
    if (!loginLink) {
        return;
    }
    if (token) {
        loginLink.style.display = 'none';
    } else {
        loginLink.style.display = 'inline';
    }
}

// 1 -> ★☆☆☆☆, 4 -> ★★★★☆
function getStars(rating) {
    return '★'.repeat(rating) + '☆'.repeat(5 - rating);
}


/* ---------- login page ---------- */

async function loginUser(email, password) {
    const message = document.getElementById('login-message');

    try {
        const response = await fetch(`${API_URL}/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ email, password })
        });

        if (response.ok) {
            const data = await response.json();
            // the token goes in a cookie, so every page can use it
            document.cookie = `token=${data.access_token}; path=/`;
            window.location.href = 'index.html';
        } else {
            const error = await getErrorText(response);
            showMessage(message, `Login failed: ${error}`, 'error');
        }
    } catch (error) {
        showMessage(message, 'Could not connect to the server', 'error');
    }
}

function setupLoginPage() {
    const loginForm = document.getElementById('login-form');

    loginForm.addEventListener('submit', (event) => {
        event.preventDefault();
        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;
        loginUser(email, password);
    });
}


/* ---------- list of places (index.html) ---------- */

async function fetchPlaces(token) {
    const message = document.getElementById('message');
    const headers = {};
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    try {
        const response = await fetch(`${API_URL}/places/`, { headers });

        if (response.ok) {
            const places = await response.json();
            displayPlaces(places);
        } else {
            showMessage(message, 'Could not load the places', 'error');
        }
    } catch (error) {
        showMessage(message, 'Could not connect to the server', 'error');
    }
}

function displayPlaces(places) {
    const placesList = document.getElementById('places-list');
    placesList.innerHTML = '';

    if (places.length === 0) {
        placesList.textContent = 'There are no places yet.';
        return;
    }

    for (const place of places) {
        const card = document.createElement('div');
        card.className = 'place-card';
        // the filter reads the price from here
        card.dataset.price = place.price;

        const name = document.createElement('h2');
        name.textContent = place.title;

        const price = document.createElement('p');
        price.textContent = `Price per night: $${place.price}`;

        const button = document.createElement('a');
        button.className = 'details-button';
        button.href = `place.html?id=${place.id}`;
        button.textContent = 'View Details';

        card.appendChild(name);
        card.appendChild(price);
        card.appendChild(button);
        placesList.appendChild(card);
    }

    // in case a price was already selected
    filterPlaces();
}

// shows only the places that cost the selected price or less
function filterPlaces() {
    const maxPrice = document.getElementById('price-filter').value;
    const cards = document.querySelectorAll('.place-card');

    for (const card of cards) {
        if (maxPrice === 'all' || Number(card.dataset.price) <= Number(maxPrice)) {
            card.style.display = '';
        } else {
            card.style.display = 'none';
        }
    }
}

function setupIndexPage(token) {
    const priceFilter = document.getElementById('price-filter');

    for (const price of ['10', '50', '100', 'All']) {
        const option = document.createElement('option');
        option.value = price.toLowerCase();
        option.textContent = price;
        priceFilter.appendChild(option);
    }
    priceFilter.value = 'all';
    priceFilter.addEventListener('change', filterPlaces);

    fetchPlaces(token);
}


/* ---------- place details (place.html) ---------- */

// the API gives the id of the author of a review, not the name,
// so first we get the users to know the names
async function fetchUserNames() {
    const names = {};
    try {
        const response = await fetch(`${API_URL}/users/`);
        if (response.ok) {
            const users = await response.json();
            for (const user of users) {
                names[user.id] = `${user.first_name} ${user.last_name}`;
            }
        }
    } catch (error) {
        // the reviews are shown anyway, without the names
    }
    return names;
}

async function fetchPlaceDetails(token, placeId) {
    const message = document.getElementById('message');
    const headers = {};
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    try {
        const response = await fetch(`${API_URL}/places/${placeId}`, { headers });

        if (response.ok) {
            const place = await response.json();
            const names = await fetchUserNames();
            message.textContent = '';
            displayPlaceDetails(place, names);
            return true;
        }
        if (response.status === 404) {
            showMessage(message, 'Place not found', 'error');
        } else {
            showMessage(message, 'Could not load the place', 'error');
        }
    } catch (error) {
        showMessage(message, 'Could not connect to the server', 'error');
    }
    return false;
}

// adds a line like "Host: John Doe" (the label in bold)
function addInfoLine(container, label, value) {
    const line = document.createElement('p');
    const bold = document.createElement('strong');
    bold.textContent = `${label} `;
    line.appendChild(bold);
    line.appendChild(document.createTextNode(value));
    container.appendChild(line);
}

function displayPlaceDetails(place, names) {
    document.title = place.title;
    document.getElementById('place-title').textContent = place.title;

    const info = document.getElementById('place-info');
    info.innerHTML = '';

    const amenities = [];
    for (const amenity of place.amenities) {
        amenities.push(amenity.name);
    }

    addInfoLine(info, 'Host:', `${place.owner.first_name} ${place.owner.last_name}`);
    addInfoLine(info, 'Price per night:', `$${place.price}`);
    addInfoLine(info, 'Description:', place.description || 'No description');
    addInfoLine(info, 'Amenities:', amenities.length > 0 ? amenities.join(', ') : 'None');

    displayReviews(place.reviews, names);
}

function displayReviews(reviews, names) {
    const reviewsSection = document.getElementById('reviews');

    // remove the old cards (this function is called again after a new review)
    for (const old of reviewsSection.querySelectorAll('.review-card, .no-reviews')) {
        old.remove();
    }

    if (reviews.length === 0) {
        const empty = document.createElement('p');
        empty.className = 'no-reviews';
        empty.textContent = 'No reviews yet.';
        reviewsSection.appendChild(empty);
        return;
    }

    for (const review of reviews) {
        const card = document.createElement('div');
        card.className = 'review-card';

        const user = document.createElement('p');
        const bold = document.createElement('strong');
        bold.textContent = `${names[review.user_id] || 'Unknown user'}:`;
        user.appendChild(bold);

        const text = document.createElement('p');
        text.textContent = review.text;

        const rating = document.createElement('p');
        rating.textContent = `Rating: ${getStars(review.rating)}`;

        card.appendChild(user);
        card.appendChild(text);
        card.appendChild(rating);
        reviewsSection.appendChild(card);
    }
}

// sends the review of the form to the API. Returns true if it worked
async function sendReview(form, token, placeId) {
    const message = document.getElementById('review-message');
    const text = document.getElementById('review-text').value;
    const rating = document.getElementById('rating').value;

    try {
        const response = await fetch(`${API_URL}/reviews/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({
                text: text,
                rating: Number(rating),
                place_id: placeId
            })
        });

        if (response.ok) {
            form.reset();
            showMessage(message, 'Review submitted successfully', 'success');
            return true;
        }
        if (response.status === 401) {
            // the token is not valid anymore (they last 15 minutes)
            deleteCookie('token');
            window.location.href = 'login.html';
            return false;
        }
        const error = await getErrorText(response);
        showMessage(message, `Failed to submit review: ${error}`, 'error');
    } catch (error) {
        showMessage(message, 'Could not connect to the server', 'error');
    }
    return false;
}

async function setupPlacePage(token) {
    const placeId = getPlaceIdFromURL();
    const addReview = document.getElementById('add-review');
    const reviewForm = document.getElementById('review-form');

    if (!placeId) {
        showMessage(document.getElementById('message'), 'Place not found', 'error');
        addReview.style.display = 'none';
        return;
    }

    // only the users that are logged in can add a review
    if (token) {
        addReview.style.display = 'block';
        document.getElementById('review-page-link').href =
            `add_review.html?id=${placeId}`;
    } else {
        addReview.style.display = 'none';
    }

    const found = await fetchPlaceDetails(token, placeId);
    if (!found) {
        addReview.style.display = 'none';
        return;
    }

    reviewForm.addEventListener('submit', async (event) => {
        event.preventDefault();
        const sent = await sendReview(reviewForm, token, placeId);
        if (sent) {
            // load the place again to show the new review
            fetchPlaceDetails(token, placeId);
        }
    });
}


/* ---------- add review page (add_review.html) ---------- */

async function setupAddReviewPage(token) {
    // not logged in: back to the index page
    if (!token) {
        window.location.href = 'index.html';
        return;
    }

    const placeId = getPlaceIdFromURL();
    const message = document.getElementById('review-message');
    const reviewForm = document.getElementById('review-form');

    if (!placeId) {
        showMessage(message, 'No place selected. Choose one from the list.', 'error');
        reviewForm.style.display = 'none';
        return;
    }

    // show the name of the place that is being reviewed
    try {
        const response = await fetch(`${API_URL}/places/${placeId}`);
        if (response.ok) {
            const place = await response.json();
            document.getElementById('reviewing-title').textContent =
                `Reviewing: ${place.title}`;
        } else {
            showMessage(message, 'Place not found', 'error');
            reviewForm.style.display = 'none';
            return;
        }
    } catch (error) {
        showMessage(message, 'Could not connect to the server', 'error');
        return;
    }

    reviewForm.addEventListener('submit', (event) => {
        event.preventDefault();
        sendReview(reviewForm, token, placeId);
    });
}


/* ---------- start ---------- */

document.addEventListener('DOMContentLoaded', () => {
    const token = getCookie('token');
    showLoginLink(token);

    if (document.getElementById('login-form')) {
        setupLoginPage();
    }
    if (document.getElementById('places-list')) {
        setupIndexPage(token);
    }
    if (document.getElementById('place-details')) {
        setupPlacePage(token);
    }
    if (document.getElementById('add-review-page')) {
        setupAddReviewPage(token);
    }
});
