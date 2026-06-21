import pytest
from app import create_app
from app.config import TestingConfig
from app.extensions import db
from app.models.entities import Category, Product, UnitType


@pytest.fixture()
def app():
    app = create_app(TestingConfig)
    with app.app_context():
        db.create_all()
        category = Category(name="Milk", description="Fresh milk")
        db.session.add(category)
        db.session.flush()
        db.session.add(
            Product(
                name="Farm Fresh Milk",
                description="Daily milk",
                category_id=category.id,
                price="64.00",
                unit_type=UnitType.LITRE,
                quantity_label="1L",
                stock_quantity=10,
                is_available=True,
            )
        )
        db.session.commit()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()

