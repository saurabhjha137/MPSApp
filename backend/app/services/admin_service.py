from sqlalchemy import func
from app.extensions import db
from app.models.entities import Customer, Order, OrderStatus, Product


class AdminService:
    @staticmethod
    def dashboard_stats():
        # Single SQL aggregation instead of loading all rows into Python
        revenue = db.session.query(func.sum(Order.total_amount)).scalar() or 0

        # Combine the two order counts into one query using conditional aggregation
        order_counts = db.session.query(
            func.count(Order.id).label("total"),
            func.count(Order.id).filter(Order.order_status == OrderStatus.PENDING).label("pending"),
        ).one()

        return {
            "products": Product.query.count(),
            "customers": Customer.query.count(),
            "orders": order_counts.total,
            "pending_orders": order_counts.pending,
            "revenue": round(float(revenue), 2),
            "low_stock_products": Product.query.filter(Product.stock_quantity <= 5).count(),
        }

    @staticmethod
    def low_stock(threshold=5):
        return Product.query.filter(Product.stock_quantity <= threshold).order_by(Product.stock_quantity.asc()).all()
