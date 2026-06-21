from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from werkzeug.security import check_password_hash, generate_password_hash
from flask import current_app
from app.extensions import db
from app.models.entities import Cart, Customer
from app.services.exceptions import ConflictError, ValidationAppError

_SALT = "mps-customer-auth"
_TOKEN_TTL = 86400  # 24 hours


class CustomerAuthService:
    @staticmethod
    def register(data):
        if Customer.query.filter_by(email=data["email"]).first():
            raise ConflictError("Email already registered.")
        customer = Customer(
            name=data["name"],
            email=data["email"],
            password_hash=generate_password_hash(data["password"]),
        )
        db.session.add(customer)
        db.session.flush()
        db.session.add(Cart(customer_id=customer.id))
        db.session.commit()
        return customer, CustomerAuthService._make_token(customer.id)

    @staticmethod
    def login(data):
        customer = Customer.query.filter_by(email=data["email"]).first()
        if not customer or not check_password_hash(customer.password_hash, data["password"]):
            raise ValidationAppError("Invalid email or password.")
        return customer, CustomerAuthService._make_token(customer.id)

    @staticmethod
    def verify_token(token: str):
        s = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
        try:
            customer_id = s.loads(token, salt=_SALT, max_age=_TOKEN_TTL)
        except (BadSignature, SignatureExpired):
            return None
        return db.session.get(Customer, customer_id)

    @staticmethod
    def _make_token(customer_id: int) -> str:
        s = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
        return s.dumps(customer_id, salt=_SALT)
