import re
from marshmallow import EXCLUDE, Schema, ValidationError, fields, validates, validates_schema

_EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
_NAME_RE  = re.compile(r"^[a-zA-Z\s]{2,80}$")
_PHONE_RE = re.compile(r"^[6-9]\d{9}$")


def _check_password(value):
    if len(value) < 8:
        raise ValidationError("Password must be at least 8 characters.")
    if not re.search(r"\d", value):
        raise ValidationError("Password must contain at least one number.")


class CategorySchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)
    description = fields.Str(allow_none=True, load_default=None)
    image_url = fields.Url(allow_none=True, load_default=None)
    is_active = fields.Bool(load_default=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class ProductSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)
    description = fields.Str(allow_none=True, load_default=None)
    category_id = fields.Int(required=True)
    price = fields.Decimal(required=True, as_string=True, places=2)
    discount_price = fields.Decimal(allow_none=True, load_default=None, as_string=True, places=2)
    unit_type = fields.Function(lambda obj: obj.unit_type.value, deserialize=lambda value: value, required=True)
    quantity_label = fields.Str(required=True)
    stock_quantity = fields.Int(load_default=0)
    image_url = fields.Url(allow_none=True, load_default=None)
    is_available = fields.Bool(load_default=True)
    is_featured = fields.Bool(load_default=False)
    category = fields.Nested(CategorySchema, dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)

    @validates_schema
    def validate_prices(self, data, **kwargs):
        if data.get("price") is not None and data["price"] < 0:
            raise ValidationError({"price": ["Price cannot be negative."]})
        if data.get("discount_price") is not None and data["discount_price"] < 0:
            raise ValidationError({"discount_price": ["Discount price cannot be negative."]})
        if data.get("stock_quantity") is not None and data["stock_quantity"] < 0:
            raise ValidationError({"stock_quantity": ["Stock cannot be negative."]})


class CustomerSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)
    email = fields.Email(required=True)
    phone = fields.Str(allow_none=True, load_default=None)
    address = fields.Str(allow_none=True, load_default=None)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class CartItemSchema(Schema):
    id = fields.Int(dump_only=True)
    customer_id = fields.Int(required=True, load_only=True)
    product_id = fields.Int(required=True)
    quantity = fields.Int(required=True)
    price_at_time = fields.Decimal(dump_only=True, as_string=True, places=2)

    @validates_schema
    def validate_quantity(self, data, **kwargs):
        if data.get("quantity", 0) < 1:
            raise ValidationError({"quantity": ["Quantity must be at least 1."]})


class CartProductSchema(Schema):
    id = fields.Int()
    name = fields.Str()
    quantity_label = fields.Str()
    image_url = fields.Str(allow_none=True)
    is_available = fields.Bool()


class CartItemDetailSchema(Schema):
    id = fields.Int()
    product_id = fields.Int()
    quantity = fields.Int()
    price_at_time = fields.Decimal(as_string=True, places=2)
    total_price = fields.Decimal(as_string=True, places=2)
    product = fields.Nested(CartProductSchema)


class CartSchema(Schema):
    id = fields.Int()
    customer_id = fields.Int()
    items = fields.Nested(CartItemDetailSchema, many=True)
    created_at = fields.DateTime()
    updated_at = fields.DateTime()


class OrderCreateSchema(Schema):
    customer_id = fields.Int(required=True)
    payment_mode = fields.Str(load_default="CASH_ON_DELIVERY")
    delivery_address = fields.Str(allow_none=True, load_default=None)


class OrderStatusUpdateSchema(Schema):
    order_status = fields.Str(required=True)
    payment_status = fields.Str(required=False)


class OrderItemSchema(Schema):
    id = fields.Int()
    product_id = fields.Int()
    product_name = fields.Str()
    quantity = fields.Int()
    unit_price = fields.Decimal(as_string=True, places=2)
    total_price = fields.Decimal(as_string=True, places=2)


class AdminUserSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str()
    email = fields.Email()
    role = fields.Str()
    created_at = fields.DateTime(dump_only=True)


class AdminRegisterSchema(Schema):
    name = fields.Str(required=True)
    email = fields.Email(required=True)
    password = fields.Str(required=True, load_only=True)

    @validates("name")
    def validate_name(self, value):
        if not _NAME_RE.match(value.strip()):
            raise ValidationError("Name must be 2–80 letters and spaces only.")

    @validates("password")
    def validate_password(self, value):
        _check_password(value)


class AdminLoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.Str(required=True, load_only=True)


class CustomerRegisterSchema(Schema):
    name = fields.Str(required=True)
    email = fields.Email(required=True)
    password = fields.Str(required=True, load_only=True)
    phone = fields.Str(allow_none=True, load_default=None)

    @validates("name")
    def validate_name(self, value):
        if not _NAME_RE.match(value.strip()):
            raise ValidationError("Name must be 2–80 letters and spaces only.")

    @validates("password")
    def validate_password(self, value):
        _check_password(value)

    @validates("phone")
    def validate_phone(self, value):
        if value and not _PHONE_RE.match(value):
            raise ValidationError("Enter a valid 10-digit mobile number starting with 6–9.")


class CustomerLoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.Str(required=True, load_only=True)


class OrderSchema(Schema):
    id = fields.Int()
    customer_id = fields.Int()
    order_number = fields.Str()
    total_amount = fields.Decimal(as_string=True, places=2)
    order_status = fields.Function(lambda obj: obj.order_status.value)
    payment_status = fields.Function(lambda obj: obj.payment_status.value)
    payment_mode = fields.Function(lambda obj: obj.payment_mode.value)
    delivery_address = fields.Str()
    items = fields.Nested(OrderItemSchema, many=True)
    created_at = fields.DateTime()
    updated_at = fields.DateTime()
