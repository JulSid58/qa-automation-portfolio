"""Page objects with stable Android resource IDs, no sleeps or XPath."""
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def locator(resource):
    return (AppiumBy.ID, f"com.portfolio.qashop:id/{resource}")


class Screen:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)

    def visible(self, resource):
        return self.wait.until(EC.visibility_of_element_located(locator(resource)))

    def text(self, resource):
        return self.visible(resource).text

    def enter(self, resource, value):
        element = self.visible(resource)
        element.clear()
        if value:
            element.send_keys(value)

    def tap(self, resource):
        self.wait.until(EC.element_to_be_clickable(locator(resource))).click()

    def hide_keyboard(self):
        if self.driver.is_keyboard_shown():
            self.driver.hide_keyboard()

    def title(self, expected):
        self.wait.until(EC.text_to_be_present_in_element(locator("heading"), expected))
        return self.text("heading")


class LoginPage(Screen):
    def login(self, username, password):
        self.enter("username", username)
        self.enter("password", password)
        self.hide_keyboard()
        self.tap("login")

    def error(self):
        return self.text("error_message")


class ProductsPage(Screen):
    def add(self, product):
        self.tap(f"add_{product}")

    def cart_count(self):
        return self.text("cart_badge")

    def open_cart(self):
        self.tap("open_cart")

    def logout(self):
        self.tap("logout")


class CartPage(Screen):
    def quantity(self, product):
        return self.text(f"{product}_quantity")

    def remove(self, product):
        self.tap(f"remove_{product}")

    def total(self):
        return self.text("cart_total")

    def can_checkout(self):
        return self.visible("checkout").is_enabled()

    def checkout(self):
        self.tap("checkout")

    def continue_shopping(self):
        self.tap("continue_shopping")


class CheckoutPage(Screen):
    def submit(self, name, postal):
        self.enter("shipping_name", name)
        self.enter("shipping_zip", postal)
        self.hide_keyboard()
        self.tap("place_order")

    def error(self):
        return self.text("error_message")

    def confirmation_total(self):
        return self.text("confirmation_total")

    def back_to_shop(self):
        self.tap("back_to_shop")
