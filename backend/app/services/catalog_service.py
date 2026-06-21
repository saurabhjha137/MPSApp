from sqlalchemy.orm import selectinload
from app.extensions import db
from app.models.entities import Category, Product, UnitType
from app.services.exceptions import NotFoundError, ValidationAppError


class CatalogService:
    @staticmethod
    def list_products(args, admin=False):
        # selectinload fetches all categories in ONE extra query instead of one per product (N+1)
        query = Product.query.options(selectinload(Product.category))
        if not admin:
            query = query.filter(Product.is_available.is_(True))

        search = args.get("search")
        category_id = args.get("category_id")
        available = args.get("available")
        sort = args.get("sort")

        if search:
            query = query.filter(Product.name.ilike(f"%{search}%"))
        if category_id:
            query = query.filter(Product.category_id == int(category_id))
        if available is not None:
            query = query.filter(Product.is_available.is_(str(available).lower() == "true"))
        if sort == "price_desc":
            query = query.order_by(Product.price.desc())
        elif sort == "price_asc":
            query = query.order_by(Product.price.asc())
        else:
            query = query.order_by(Product.created_at.desc())

        page = max(int(args.get("page", 1)), 1)
        per_page = min(max(int(args.get("per_page", 12)), 1), 100)
        return query.paginate(page=page, per_page=per_page, error_out=False)

    @staticmethod
    def get_product(product_id):
        product = Product.query.get(product_id)
        if not product:
            raise NotFoundError("Product not found.")
        return product

    @staticmethod
    def create_product(data):
        CatalogService._validate_category(data["category_id"])
        data["unit_type"] = CatalogService._normalize_unit(data["unit_type"])
        product = Product(**data)
        db.session.add(product)
        db.session.commit()
        return product

    @staticmethod
    def update_product(product_id, data):
        product = CatalogService.get_product(product_id)
        if "category_id" in data:
            CatalogService._validate_category(data["category_id"])
        if "unit_type" in data:
            data["unit_type"] = CatalogService._normalize_unit(data["unit_type"])
        for key, value in data.items():
            setattr(product, key, value)
        db.session.commit()
        return product

    @staticmethod
    def delete_product(product_id):
        product = CatalogService.get_product(product_id)
        db.session.delete(product)
        db.session.commit()

    @staticmethod
    def list_categories(admin=False):
        query = Category.query
        if not admin:
            query = query.filter(Category.is_active.is_(True))
        return query.order_by(Category.name.asc()).all()

    @staticmethod
    def create_category(data):
        category = Category(**data)
        db.session.add(category)
        db.session.commit()
        return category

    @staticmethod
    def update_category(category_id, data):
        category = Category.query.get(category_id)
        if not category:
            raise NotFoundError("Category not found.")
        for key, value in data.items():
            setattr(category, key, value)
        db.session.commit()
        return category

    @staticmethod
    def delete_category(category_id):
        category = Category.query.get(category_id)
        if not category:
            raise NotFoundError("Category not found.")
        db.session.delete(category)
        db.session.commit()

    @staticmethod
    def _validate_category(category_id):
        if not Category.query.get(category_id):
            raise ValidationAppError("Category does not exist.")

    @staticmethod
    def _normalize_unit(unit_type):
        if unit_type not in [unit.value for unit in UnitType]:
            raise ValidationAppError("Invalid unit_type.")
        return UnitType(unit_type)
