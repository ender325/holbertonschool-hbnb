from flask_restx import Namespace, Resource, fields
from flask_jwt_extended import jwt_required, get_jwt
from app.services import facade

api = Namespace('amenities', description='Amenity operations')

# Define the amenity model for input validation and documentation
amenity_model = api.model('Amenity', {
    'name': fields.String(required=True, description='Name of the amenity')
})


def amenity_to_dict(amenity):
    return {'id': amenity.id, 'name': amenity.name}


@api.route('/')
class AmenityList(Resource):
    @jwt_required()
    @api.doc(security='Bearer')
    @api.expect(amenity_model, validate=True)
    @api.response(201, 'Amenity successfully created')
    @api.response(400, 'Invalid input data')
    @api.response(403, 'Admin privileges required')
    def post(self):
        """Register a new amenity (admin only)"""
        if not get_jwt().get('is_admin'):
            return {'error': 'Admin privileges required'}, 403

        try:
            new_amenity = facade.create_amenity(api.payload)
        except ValueError:
            return {'error': 'Invalid input data'}, 400
        return amenity_to_dict(new_amenity), 201

    @api.response(200, 'List of amenities retrieved successfully')
    def get(self):
        """Retrieve a list of all amenities"""
        amenities = facade.get_all_amenities()
        return [amenity_to_dict(amenity) for amenity in amenities], 200


@api.route('/<amenity_id>')
class AmenityResource(Resource):
    @api.response(200, 'Amenity details retrieved successfully')
    @api.response(404, 'Amenity not found')
    def get(self, amenity_id):
        """Get amenity details by ID"""
        amenity = facade.get_amenity(amenity_id)
        if not amenity:
            return {'error': 'Amenity not found'}, 404
        return amenity_to_dict(amenity), 200

    @jwt_required()
    @api.doc(security='Bearer')
    @api.expect(amenity_model, validate=True)
    @api.response(200, 'Amenity updated successfully')
    @api.response(404, 'Amenity not found')
    @api.response(400, 'Invalid input data')
    @api.response(403, 'Admin privileges required')
    def put(self, amenity_id):
        """Update an amenity's information (admin only)"""
        if not get_jwt().get('is_admin'):
            return {'error': 'Admin privileges required'}, 403

        try:
            amenity = facade.update_amenity(amenity_id, api.payload)
        except ValueError:
            return {'error': 'Invalid input data'}, 400
        if not amenity:
            return {'error': 'Amenity not found'}, 404
        return {'message': 'Amenity updated successfully'}, 200
