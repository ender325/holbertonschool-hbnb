from flask_restx import Namespace, Resource, fields
from flask_jwt_extended import jwt_required, get_jwt, get_jwt_identity
from app.services import facade

api = Namespace('reviews', description='Review operations')

# Define the review model for input validation and documentation
# (the user is the user of the token, so user_id is not needed)
review_model = api.model('Review', {
    'text': fields.String(required=True, description='Text of the review'),
    'rating': fields.Integer(required=True,
                             description='Rating of the place (1-5)'),
    'place_id': fields.String(required=True, description='ID of the place')
})

review_update_model = api.model('ReviewUpdate', {
    'text': fields.String(description='Text of the review'),
    'rating': fields.Integer(description='Rating of the place (1-5)')
})


@api.route('/')
class ReviewList(Resource):
    @jwt_required()
    @api.doc(security='Bearer')
    @api.expect(review_model, validate=True)
    @api.response(201, 'Review successfully created')
    @api.response(400, 'Invalid input data')
    def post(self):
        """Register a new review (the author is the logged user)"""
        current_user = get_jwt_identity()
        review_data = api.payload
        review_data['user_id'] = current_user

        place = facade.get_place(review_data['place_id'])
        if place:
            # nobody can review his own place
            if place.owner_id == current_user:
                return {'error': 'You cannot review your own place.'}, 400
            # only one review per place
            if facade.get_review_by_user_and_place(current_user,
                                                   place.id):
                return {'error': 'You have already reviewed this place.'}, 400

        try:
            new_review = facade.create_review(review_data)
        except (ValueError, TypeError):
            return {'error': 'Invalid input data'}, 400

        return {
            'id': new_review.id,
            'text': new_review.text,
            'rating': new_review.rating,
            'user_id': new_review.user_id,
            'place_id': new_review.place_id
        }, 201

    @api.response(200, 'List of reviews retrieved successfully')
    def get(self):
        """Retrieve a list of all reviews"""
        reviews = facade.get_all_reviews()
        result = []
        for review in reviews:
            result.append({
                'id': review.id,
                'text': review.text,
                'rating': review.rating
            })
        return result, 200


@api.route('/<review_id>')
class ReviewResource(Resource):
    @api.response(200, 'Review details retrieved successfully')
    @api.response(404, 'Review not found')
    def get(self, review_id):
        """Get review details by ID"""
        review = facade.get_review(review_id)
        if not review:
            return {'error': 'Review not found'}, 404
        return {
            'id': review.id,
            'text': review.text,
            'rating': review.rating,
            'user_id': review.user_id,
            'place_id': review.place_id
        }, 200

    @jwt_required()
    @api.doc(security='Bearer')
    @api.expect(review_update_model)
    @api.response(200, 'Review updated successfully')
    @api.response(404, 'Review not found')
    @api.response(400, 'Invalid input data')
    @api.response(403, 'Unauthorized action')
    def put(self, review_id):
        """Update a review's information (author or admin)"""
        current_user = get_jwt_identity()
        is_admin = get_jwt().get('is_admin', False)

        review = facade.get_review(review_id)
        if not review:
            return {'error': 'Review not found'}, 404

        # only the author (or an admin) can modify the review
        if not is_admin and review.user_id != current_user:
            return {'error': 'Unauthorized action'}, 403

        review_data = api.payload
        if not isinstance(review_data, dict):
            return {'error': 'Invalid input data'}, 400

        try:
            facade.update_review(review_id, review_data)
        except (ValueError, TypeError):
            return {'error': 'Invalid input data'}, 400
        return {'message': 'Review updated successfully'}, 200

    @jwt_required()
    @api.doc(security='Bearer')
    @api.response(200, 'Review deleted successfully')
    @api.response(404, 'Review not found')
    @api.response(403, 'Unauthorized action')
    def delete(self, review_id):
        """Delete a review (author or admin)"""
        current_user = get_jwt_identity()
        is_admin = get_jwt().get('is_admin', False)

        review = facade.get_review(review_id)
        if not review:
            return {'error': 'Review not found'}, 404

        if not is_admin and review.user_id != current_user:
            return {'error': 'Unauthorized action'}, 403

        facade.delete_review(review_id)
        return {'message': 'Review deleted successfully'}, 200
