from app import create_app
from app.extensions import db
from app.models.entities import AdminUser, Category, Product, UnitType

app = create_app()

CATEGORIES = [
    ("Milk", "Fresh cow and buffalo milk for daily use.", "https://images.unsplash.com/photo-1563636619-e9143da7973b"),
    ("Paneer & Cheese", "Protein-rich paneer and cheese blocks.", "https://images.unsplash.com/photo-1486297678162-eb2a19b0a32d"),
    ("Curd & Yogurt", "Set curd, greek yogurt, and flavored yogurt.", "https://images.unsplash.com/photo-1488477181946-6428a0291777"),
    ("Ghee & Butter", "Aromatic ghee and creamy butter.", "https://images.unsplash.com/photo-1589985270826-4b7bb135bc9d"),
    ("Drinks", "Lassi, buttermilk, and flavored milk.", "https://images.unsplash.com/photo-1572490122747-3968b75cc699"),
]

PRODUCTS = [
    ("Farm Fresh Milk", "Pasteurized full cream milk.", "Milk", "64.00", None, UnitType.LITRE, "1L", 60, True, "https://images.unsplash.com/photo-1563636619-e9143da7973b"),
    ("Toned Milk", "Light milk for everyday tea and cereal.", "Milk", "34.00", None, UnitType.ML, "500ml", 80, False, "https://images.unsplash.com/photo-1559598467-f8b76c8155d0"),
    ("Malai Paneer", "Soft paneer made from fresh milk.", "Paneer & Cheese", "120.00", "109.00", UnitType.GRAM, "200g", 25, True, "https://images.unsplash.com/photo-1626200419199-391ae4be7a41"),
    ("Cheddar Cheese Block", "Aged cheddar for sandwiches and snacks.", "Paneer & Cheese", "249.00", None, UnitType.GRAM, "250g", 12, False, "https://images.unsplash.com/photo-1452195100486-9cc805987862"),
    ("Homestyle Curd", "Naturally set curd with balanced tang.", "Curd & Yogurt", "58.00", None, UnitType.GRAM, "400g", 40, True, "https://images.unsplash.com/photo-1488477181946-6428a0291777"),
    ("Greek Yogurt", "Thick high-protein yogurt.", "Curd & Yogurt", "95.00", "89.00", UnitType.GRAM, "200g", 20, False, "https://images.unsplash.com/photo-1571212515416-fca88f7f4c68"),
    ("A2 Cow Ghee", "Slow-cooked ghee with rich aroma.", "Ghee & Butter", "599.00", "549.00", UnitType.ML, "500ml", 8, True, "https://images.unsplash.com/photo-1621939514649-280e2ee25f60"),
    ("Table Butter", "Salted butter for toast and cooking.", "Ghee & Butter", "58.00", None, UnitType.GRAM, "100g", 30, False, "https://images.unsplash.com/photo-1589985270826-4b7bb135bc9d"),
    ("Mango Lassi", "Sweet mango lassi, chilled and creamy.", "Drinks", "45.00", None, UnitType.ML, "250ml", 50, True, "https://images.unsplash.com/photo-1623065422902-30a2d299bbe4"),
    ("Masala Buttermilk", "Spiced chaas for a refreshing sip.", "Drinks", "25.00", None, UnitType.ML, "200ml", 70, False, "https://images.unsplash.com/photo-1553787499-6f913324e0ad"),
    ("Chocolate Milk", "Ready-to-drink flavored milk.", "Drinks", "38.00", None, UnitType.ML, "200ml", 45, False, "https://images.unsplash.com/photo-1519864600265-abb23847ef2c"),
    ("Fresh Cream", "Rich cream for desserts and gravies.", "Ghee & Butter", "90.00", None, UnitType.GRAM, "200g", 15, False, "https://images.unsplash.com/photo-1550583724-b2692b85b150"),
]


def run():
    with app.app_context():
        db.create_all()
        categories_by_name = {}
        for name, description, image_url in CATEGORIES:
            category = Category.query.filter_by(name=name).first()
            if not category:
                category = Category(name=name, description=description, image_url=image_url)
                db.session.add(category)
            categories_by_name[name] = category
        db.session.flush()

        for name, description, category_name, price, discount_price, unit, label, stock, featured, image_url in PRODUCTS:
            product = Product.query.filter_by(name=name).first()
            if product:
                product.description = description
                product.category_id = categories_by_name[category_name].id
                product.price = price
                product.discount_price = discount_price
                product.unit_type = unit
                product.quantity_label = label
                product.stock_quantity = stock
                product.image_url = image_url
                product.is_available = True
                product.is_featured = featured
                continue
            db.session.add(
                Product(
                    name=name,
                    description=description,
                    category_id=categories_by_name[category_name].id,
                    price=price,
                    discount_price=discount_price,
                    unit_type=unit,
                    quantity_label=label,
                    stock_quantity=stock,
                    image_url=image_url,
                    is_available=True,
                    is_featured=featured,
                )
            )

        if not AdminUser.query.filter_by(email="admin@mps.local").first():
            db.session.add(AdminUser(name="MPS Admin", email="admin@mps.local", role="ADMIN"))

        db.session.commit()
        print("Seeded MPS dairy catalog.")


if __name__ == "__main__":
    run()
