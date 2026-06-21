from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from werkzeug.security import check_password_hash, generate_password_hash
from flask import current_app
from app.extensions import db
from app.models.entities import AdminUser
from app.services.exceptions import ConflictError, ValidationAppError

_SALT = "mps-admin-auth"
_TOKEN_TTL = 86400  # 24 hours


class AdminAuthService:
    @staticmethod
    def register(data):
        if AdminUser.query.filter_by(email=data["email"]).first():
            raise ConflictError("Email already registered.")
        user = AdminUser(
            name=data["name"],
            email=data["email"],
            password_hash=generate_password_hash(data["password"]),
        )
        db.session.add(user)
        db.session.commit()
        return user

    @staticmethod
    def login(data):
        user = AdminUser.query.filter_by(email=data["email"]).first()
        if not user or not check_password_hash(user.password_hash, data["password"]):
            raise ValidationAppError("Invalid email or password.")
        return user, AdminAuthService._make_token(user.id)

    @staticmethod
    def verify_token(token: str):
        s = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
        try:
            user_id = s.loads(token, salt=_SALT, max_age=_TOKEN_TTL)
        except (BadSignature, SignatureExpired):
            return None
        return db.session.get(AdminUser, user_id)

    @staticmethod
    def _make_token(user_id: int) -> str:
        s = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
        return s.dumps(user_id, salt=_SALT)
