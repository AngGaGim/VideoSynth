from flask_restful import fields

simple_account_fields = {
    'id': fields.String,
    'name': fields.String,
    'email': fields.String
}
