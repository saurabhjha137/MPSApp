from flask import Blueprint, request
from marshmallow import ValidationError
from app.schemas.schemas import (
    CartItemDetailSchema,
    CartItemSchema,
    CartSchema,
    CategorySchema,
    CustomerSchema,
    OrderCreateSchema,
    OrderSchema,
    ProductSchema,
)
from app.services.cart_service import CartService
from app.services.catalog_service import CatalogService
from app.services.customer_service import CustomerService
from app.services.order_service import OrderService
from app.utils.responses import pagination_meta, success

bp = Blueprint("customer", __name__, url_prefix="/api")


@bp.get("/products")
def list_products():
    page = CatalogService.list_products(request.args, admin=False)
    return success(
        ProductSchema(many=True).dump(page.items),
        meta=pagination_meta(page.page, page.per_page, page.total),
    )


@bp.get("/products/<int:product_id>")
def get_product(product_id):
    return success(ProductSchema().dump(CatalogService.get_product(product_id)))


@bp.get("/categories")
def list_categories():
    return success(CategorySchema(many=True).dump(CatalogService.list_categories()))


@bp.post("/customers")
def create_customer():
    data = CustomerSchema().load(request.get_json() or {})
    return success(CustomerSchema().dump(CustomerService.create_customer(data)), "Customer created.", 201)


@bp.get("/customers")
def find_customer_by_email():
    email = request.args.get("email", "").strip()
    if not email:
        raise ValidationError({"email": ["Missing data for required field."]})
    return success(CustomerSchema().dump(CustomerService.get_customer_by_email(email)))


@bp.get("/customers/<int:customer_id>")
def get_customer(customer_id):
    return success(CustomerSchema().dump(CustomerService.get_customer(customer_id)))


@bp.put("/customers/<int:customer_id>")
def update_customer(customer_id):
    data = CustomerSchema(partial=True).load(request.get_json() or {})
    return success(CustomerSchema().dump(CustomerService.update_customer(customer_id, data)), "Customer updated.")


@bp.post("/cart/items")
def add_cart_item():
    data = CartItemSchema().load(request.get_json() or {})
    return success(CartItemDetailSchema().dump(CartService.add_item(data)), "Cart item added.", 201)


@bp.get("/cart/<int:customer_id>")
def get_cart(customer_id):
    return success(CartSchema().dump(CartService.get_cart(customer_id)))


@bp.put("/cart/items/<int:item_id>")
def update_cart_item(item_id):
    payload = request.get_json() or {}
    if "quantity" not in payload:
        raise ValidationError({"quantity": ["Missing data for required field."]})
    return success(
        CartItemDetailSchema().dump(CartService.update_item(item_id, int(payload["quantity"]))),
        "Cart item updated.",
    )


@bp.delete("/cart/items/<int:item_id>")
def delete_cart_item(item_id):
    CartService.delete_item(item_id)
    return success(None, "Cart item deleted.")


@bp.post("/orders")
def create_order():
    data = OrderCreateSchema().load(request.get_json() or {})
    return success(OrderSchema().dump(OrderService.create_order(data)), "Order created.", 201)


@bp.get("/orders/customer/<int:customer_id>")
def list_customer_orders(customer_id):
    return success(OrderSchema(many=True).dump(OrderService.list_customer_orders(customer_id)))


@bp.get("/orders/<int:order_id>")
def get_order(order_id):
    return success(OrderSchema().dump(OrderService.get_order(order_id)))
