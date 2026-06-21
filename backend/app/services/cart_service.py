from app.extensions import db
from app.models.entities import Cart, CartItem, Customer, Product
from app.services.exceptions import NotFoundError, ValidationAppError


class CartService:
    @staticmethod
    def get_cart(customer_id):
        customer = Customer.query.get(customer_id)
        if not customer:
            raise NotFoundError("Customer not found.")
        if not customer.cart:
            customer.cart = Cart(customer_id=customer.id)
            db.session.commit()
        return customer.cart

    @staticmethod
    def add_item(data):
        cart = CartService.get_cart(data["customer_id"])
        product = Product.query.get(data["product_id"])
        if not product or not product.is_available:
            raise NotFoundError("Product not found or unavailable.")
        quantity = data["quantity"]
        if product.stock_quantity < quantity:
            raise ValidationAppError("Requested quantity exceeds stock.")
        item = CartItem.query.filter_by(cart_id=cart.id, product_id=product.id).first()
        if item:
            next_quantity = item.quantity + quantity
            if product.stock_quantity < next_quantity:
                raise ValidationAppError("Requested quantity exceeds stock.")
            item.quantity = next_quantity
            item.price_at_time = product.selling_price
        else:
            item = CartItem(
                cart_id=cart.id,
                product_id=product.id,
                quantity=quantity,
                price_at_time=product.selling_price,
            )
            db.session.add(item)
        db.session.commit()
        return item

    @staticmethod
    def update_item(item_id, quantity):
        item = CartItem.query.get(item_id)
        if not item:
            raise NotFoundError("Cart item not found.")
        if quantity < 1:
            raise ValidationAppError("Quantity must be at least 1.")
        if item.product.stock_quantity < quantity:
            raise ValidationAppError("Requested quantity exceeds stock.")
        item.quantity = quantity
        item.price_at_time = item.product.selling_price
        db.session.commit()
        return item

    @staticmethod
    def delete_item(item_id):
        item = CartItem.query.get(item_id)
        if not item:
            raise NotFoundError("Cart item not found.")
        db.session.delete(item)
        db.session.commit()

