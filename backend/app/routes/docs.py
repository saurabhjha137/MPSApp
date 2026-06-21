from flask import Blueprint
from app.utils.responses import success

bp = Blueprint("docs", __name__)


@bp.get("/api/health")
def health():
    return success({"service": "MPS API", "status": "healthy"})


@bp.get("/api/openapi.json")
def openapi():
    return {
        "openapi": "3.0.3",
        "info": {"title": "MPS - Milk Products Store API", "version": "1.0.0"},
        "servers": [{"url": "http://localhost:7000"}],
        "paths": {
            "/api/products": {"get": {"summary": "List customer-visible products"}},
            "/api/products/{id}": {"get": {"summary": "Get one product"}},
            "/api/categories": {"get": {"summary": "List active categories"}},
            "/api/customers": {"post": {"summary": "Create customer"}},
            "/api/cart/items": {"post": {"summary": "Add item to cart"}},
            "/api/cart/{customer_id}": {"get": {"summary": "Get customer cart"}},
            "/api/orders": {"post": {"summary": "Create order from cart"}},
            "/api/admin/products": {"get": {"summary": "List all products"}, "post": {"summary": "Create product"}},
            "/api/admin/categories": {"get": {"summary": "List all categories"}, "post": {"summary": "Create category"}},
            "/api/admin/orders": {"get": {"summary": "List all orders"}},
            "/api/admin/dashboard/stats": {"get": {"summary": "Get dashboard stats"}},
            "/api/admin/inventory/low-stock": {"get": {"summary": "Get low-stock products"}},
        },
    }
