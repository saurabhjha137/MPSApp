from app.models.entities import Product


def _customer_token(client):
    """Register a test customer and return (customer_id, auth_headers)."""
    reg = client.post("/api/auth/register", json={
        "name": "Test Buyer", "email": "buyer@example.com", "password": "pass1234"
    })
    assert reg.status_code == 201
    data = reg.get_json()["data"]
    token = data["token"]
    customer_id = data["customer"]["id"]
    return customer_id, {"Authorization": f"Bearer {token}"}


def test_customer_cart_order_flow_reduces_stock(client, app):
    customer_id, headers = _customer_token(client)

    products = client.get("/api/products")
    assert products.status_code == 200
    product_id = products.get_json()["data"][0]["id"]

    cart_item = client.post("/api/cart/items",
                            json={"customer_id": customer_id, "product_id": product_id, "quantity": 2},
                            headers=headers)
    assert cart_item.status_code == 201

    order = client.post("/api/orders",
                        json={"customer_id": customer_id, "payment_mode": "CASH_ON_DELIVERY", "delivery_address": "123 Dairy Lane"},
                        headers=headers)
    assert order.status_code == 201
    assert order.get_json()["data"]["total_amount"] == "128.00"

    cart = client.get(f"/api/cart/{customer_id}", headers=headers)
    assert cart.get_json()["data"]["items"] == []

    with app.app_context():
        assert Product.query.get(product_id).stock_quantity == 8


def test_admin_stats_endpoint(client):
    reg = client.post("/api/admin/auth/register", json={
        "name": "Test Admin", "email": "testadmin@mps.local", "password": "pass1234"
    })
    assert reg.status_code == 201

    login = client.post("/api/admin/auth/login", json={"email": "testadmin@mps.local", "password": "pass1234"})
    assert login.status_code == 200
    token = login.get_json()["data"]["token"]

    response = client.get("/api/admin/dashboard/stats", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.get_json()["data"]["products"] == 1


def test_find_customer_by_email(client):
    _, headers = _customer_token(client)

    response = client.get("/api/customers", query_string={"email": "buyer@example.com"}, headers=headers)
    assert response.status_code == 200
    assert response.get_json()["data"]["email"] == "buyer@example.com"
