import pytest

from pages.shop import LoginPage, ProductsPage, CartPage, CheckoutPage


pytestmark = pytest.mark.mobile


def sign_in(driver):
    login = LoginPage(driver)
    assert login.title("Sign in") == "Sign in"
    login.login("demo_user", "demo_pass")
    products = ProductsPage(driver)
    assert products.title("Products") == "Products"
    return products


@pytest.mark.parametrize("username,password,message", [
    ("demo_user", "wrong", "Invalid username or password"),
    ("", "demo_pass", "Username and password are required"),
    ("demo_user", "", "Username and password are required"),
])
def test_invalid_login_stays_on_sign_in(driver, username, password, message):
    login = LoginPage(driver)
    login.login(username, password)
    assert login.error() == message
    assert login.title("Sign in") == "Sign in"


def test_successful_login_then_logout(driver):
    products = sign_in(driver)
    assert products.cart_count() == "Cart: 0"
    products.logout()
    assert LoginPage(driver).title("Sign in") == "Sign in"


def test_empty_cart_disables_checkout(driver):
    products = sign_in(driver)
    products.open_cart()
    cart = CartPage(driver)
    assert cart.title("Cart") == "Cart"
    assert cart.total() == "Total: $0.00"
    assert not cart.can_checkout()


def test_add_remove_and_totals(driver):
    products = sign_in(driver)
    products.add("tshirt")
    products.add("tshirt")
    products.add("mug")
    assert products.cart_count() == "Cart: 3"
    products.open_cart()
    cart = CartPage(driver)
    assert cart.quantity("tshirt") == "T-shirt quantity: 2"
    assert cart.quantity("mug") == "Mug quantity: 1"
    assert cart.total() == "Total: $47.48"
    cart.remove("tshirt")
    assert cart.total() == "Total: $27.49"
    cart.remove("tshirt")
    cart.remove("mug")
    assert not cart.can_checkout()
    assert cart.total() == "Total: $0.00"


def test_checkout_validation_and_success(driver):
    products = sign_in(driver)
    products.add("mug")
    products.open_cart()
    CartPage(driver).checkout()
    checkout = CheckoutPage(driver)
    assert checkout.title("Checkout") == "Checkout"
    checkout.submit("", "12345")
    assert checkout.error() == "Name and postal code are required"
    checkout.submit("Demo Customer", "")
    assert checkout.error() == "Name and postal code are required"
    checkout.submit("Demo Customer", "12345")
    assert checkout.title("Order confirmed") == "Order confirmed"
    assert checkout.confirmation_total() == "Paid in demo: $7.50"
    checkout.back_to_shop()
    assert ProductsPage(driver).cart_count() == "Cart: 0"


def test_cart_persists_when_navigating_back_to_products(driver):
    products = sign_in(driver)
    products.add("mug")
    products.open_cart()
    CartPage(driver).continue_shopping()
    assert products.cart_count() == "Cart: 1"
    products.add("tshirt")
    products.open_cart()
    assert CartPage(driver).total() == "Total: $27.49"
