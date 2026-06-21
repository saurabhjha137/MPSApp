from datetime import datetime
from decimal import Decimal
from sqlalchemy.orm import selectinload
from app.extensions import db
from app.models.entities import CartItem, Order, OrderItem, OrderStatus, PaymentMode, PaymentStatus
from app.services.cart_service import CartService
from app.services.exceptions import NotFoundError, ValidationAppError


class OrderService:
    @staticmethod
    def create_order(data):
        cart = CartService.get_cart(data["customer_id"])
        if not cart.items:
            raise ValidationAppError("Cart is empty.")

        payment_mode = data.get("payment_mode", "CASH_ON_DELIVERY")
        if payment_mode not in [mode.value for mode in PaymentMode]:
            raise ValidationAppError("Invalid payment_mode.")

        delivery_address = data.get("delivery_address") or cart.customer.address
        if not delivery_address:
            raise ValidationAppError("Delivery address is required.")

        total = Decimal("0.00")
        order = Order(
            customer_id=cart.customer_id,
            order_number=OrderService._order_number(),
            total_amount=Decimal("0.00"),
            payment_mode=PaymentMode(payment_mode),
            delivery_address=delivery_address,
        )
        db.session.add(order)
        db.session.flush()

        for item in list(cart.items):
            product = item.product
            if not product.is_available or product.stock_quantity < item.quantity:
                raise ValidationAppError(f"Insufficient stock for {product.name}.")
            line_total = item.total_price
            total += line_total
            product.stock_quantity -= item.quantity
            db.session.add(
                OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    product_name=product.name,
                    quantity=item.quantity,
                    unit_price=item.price_at_time,
                    total_price=line_total,
                )
            )
            db.session.delete(item)

        order.total_amount = total
        db.session.commit()
        return order

    @staticmethod
    def get_order(order_id):
        order = Order.query.get(order_id)
        if not order:
            raise NotFoundError("Order not found.")
        return order

    @staticmethod
    def list_customer_orders(customer_id):
        CartService.get_cart(customer_id)
        return Order.query.options(selectinload(Order.items)).filter_by(customer_id=customer_id).order_by(Order.created_at.desc()).all()

    @staticmethod
    def list_orders():
        # selectinload fetches all order items in ONE extra query, not one per order
        return Order.query.options(selectinload(Order.items)).order_by(Order.created_at.desc()).all()

    @staticmethod
    def update_status(order_id, data):
        order = OrderService.get_order(order_id)
        if data.get("order_status") not in [status.value for status in OrderStatus]:
            raise ValidationAppError("Invalid order_status.")
        order.order_status = OrderStatus(data["order_status"])
        if data.get("payment_status"):
            if data["payment_status"] not in [status.value for status in PaymentStatus]:
                raise ValidationAppError("Invalid payment_status.")
            order.payment_status = PaymentStatus(data["payment_status"])
        db.session.commit()
        return order

    @staticmethod
    def _order_number():
        return f"MPS-{datetime.utcnow().strftime('%Y%m%d%H%M%S%f')}"

