from app.extensions import db
from app.models.entities import Cart, Customer
from app.services.exceptions import ConflictError, NotFoundError


class CustomerService:
    @staticmethod
    def create_customer(data):
        if Customer.query.filter_by(email=data["email"]).first():
            raise ConflictError("A customer with this email already exists.")
        customer = Customer(**data)
        db.session.add(customer)
        db.session.flush()
        db.session.add(Cart(customer_id=customer.id))
        db.session.commit()
        return customer

    @staticmethod
    def get_customer_by_email(email):
        customer = Customer.query.filter_by(email=email).first()
        if not customer:
            raise NotFoundError("Customer not found.")
        return customer

    @staticmethod
    def get_customer(customer_id):
        customer = Customer.query.get(customer_id)
        if not customer:
            raise NotFoundError("Customer not found.")
        return customer

    @staticmethod
    def update_customer(customer_id, data):
        customer = CustomerService.get_customer(customer_id)
        for key, value in data.items():
            setattr(customer, key, value)
        db.session.commit()
        return customer
