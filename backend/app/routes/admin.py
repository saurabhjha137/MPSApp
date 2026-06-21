from flask import Blueprint, request
from app.schemas.schemas import CategorySchema, OrderSchema, OrderStatusUpdateSchema, ProductSchema
from app.services.admin_service import AdminService
from app.services.catalog_service import CatalogService
from app.services.order_service import OrderService
from app.utils.responses import pagination_meta, success

bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@bp.post("/products")
def create_product():
    data = ProductSchema().load(request.get_json() or {})
    return success(ProductSchema().dump(CatalogService.create_product(data)), "Product created.", 201)


@bp.get("/products")
def list_products():
    page = CatalogService.list_products(request.args, admin=True)
    return success(
        ProductSchema(many=True).dump(page.items),
        meta=pagination_meta(page.page, page.per_page, page.total),
    )


@bp.get("/products/<int:product_id>")
def get_product(product_id):
    return success(ProductSchema().dump(CatalogService.get_product(product_id)))


@bp.put("/products/<int:product_id>")
def update_product(product_id):
    data = ProductSchema(partial=True).load(request.get_json() or {})
    return success(ProductSchema().dump(CatalogService.update_product(product_id, data)), "Product updated.")


@bp.delete("/products/<int:product_id>")
def delete_product(product_id):
    CatalogService.delete_product(product_id)
    return success(None, "Product deleted.")


@bp.post("/categories")
def create_category():
    data = CategorySchema().load(request.get_json() or {})
    return success(CategorySchema().dump(CatalogService.create_category(data)), "Category created.", 201)


@bp.get("/categories")
def list_categories():
    return success(CategorySchema(many=True).dump(CatalogService.list_categories(admin=True)))


@bp.put("/categories/<int:category_id>")
def update_category(category_id):
    data = CategorySchema(partial=True).load(request.get_json() or {})
    return success(CategorySchema().dump(CatalogService.update_category(category_id, data)), "Category updated.")


@bp.delete("/categories/<int:category_id>")
def delete_category(category_id):
    CatalogService.delete_category(category_id)
    return success(None, "Category deleted.")


@bp.get("/orders")
def list_orders():
    return success(OrderSchema(many=True).dump(OrderService.list_orders()))


@bp.get("/orders/<int:order_id>")
def get_order(order_id):
    return success(OrderSchema().dump(OrderService.get_order(order_id)))


@bp.put("/orders/<int:order_id>/status")
def update_order_status(order_id):
    data = OrderStatusUpdateSchema().load(request.get_json() or {})
    return success(OrderSchema().dump(OrderService.update_status(order_id, data)), "Order status updated.")


@bp.get("/dashboard/stats")
def dashboard_stats():
    return success(AdminService.dashboard_stats())


@bp.get("/inventory/low-stock")
def low_stock():
    threshold = int(request.args.get("threshold", 5))
    return success(ProductSchema(many=True).dump(AdminService.low_stock(threshold)))

