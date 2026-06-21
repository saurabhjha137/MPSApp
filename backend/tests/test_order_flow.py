from app.models.entities import Product


def test_customer_cart_order_flow_reduces_stock(client, app):
    customer = client.post(
        "/api/customers",
        json={"name": "Test Buyer", "email": "buyer@example.com", "phone": "9999999999", "address": "123 Dairy Lane"},
    )
    assert customer.status_code == 201
    customer_id = customer.get_json()["data"]["id"]

    products = client.get("/api/products")
    assert products.status_code == 200
    product_id = products.get_json()["data"][0]["id"]

    cart_item = client.post("/api/cart/items", json={"customer_id": customer_id, "product_id": product_id, "quantity": 2})
    assert cart_item.status_code == 201

    order = client.post("/api/orders", json={"customer_id": customer_id, "payment_mode": "CASH_ON_DELIVERY"})
    assert order.status_code == 201
    assert order.get_json()["data"]["total_amount"] == "128.00"

    cart = client.get(f"/api/cart/{customer_id}")
    assert cart.get_json()["data"]["items"] == []

    with app.app_context():
        assert Product.query.get(product_id).stock_quantity == 8


def test_admin_stats_endpoint(client):
    response = client.get("/api/admin/dashboard/stats")
    assert response.status_code == 200
    assert response.get_json()["data"]["products"] == 1


def test_find_customer_by_email(client):
    created = client.post(
        "/api/customers",
        json={"name": "Lookup Buyer", "email": "lookup@example.com", "phone": "9999999998", "address": "44 Dairy Lane"},
    )
    assert created.status_code == 201

    response = client.get("/api/customers", query_string={"email": "lookup@example.com"})
    assert response.status_code == 200
    assert response.get_json()["data"]["email"] == "lookup@example.com"
