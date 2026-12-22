from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class ProductPage:
    TITLE = (By.CSS_SELECTOR, ".features_items h2.title")
    SEARCH_FIELD = (By.ID, "search_product")
    SEARCH_BUTTON = (By.ID, "submit_search")
    PRODUCT_NAMES = (By.CSS_SELECTOR, ".productinfo p")

    def __init__(self, driver, base_url: str):
        self.driver = driver
        self.url = f"{base_url.rstrip('/')}/products"
        self.wait = WebDriverWait(driver, 10)

    def open(self):
        self.driver.get(self.url)
        self.wait.until(
            EC.visibility_of_element_located(self.TITLE)
        )

    def search(self, query: str):
        search_field = self.wait.until(
            EC.element_to_be_clickable(self.SEARCH_FIELD)
        )
        search_field.clear()
        search_field.send_keys(query)

        self.wait.until(
            EC.element_to_be_clickable(self.SEARCH_BUTTON)
        ).click()

        # Wait for the results page state instead of reading the old heading.
        self.wait.until(
            EC.text_to_be_present_in_element(
                self.TITLE, "SEARCHED PRODUCTS"
            )
        )

    def title_text(self) -> str:
        heading = self.wait.until(
            EC.visibility_of_element_located(self.TITLE)
        )
        return heading.text

    def product_names(self) -> list[str]:
        elements = self.wait.until(
            EC.visibility_of_all_elements_located(self.PRODUCT_NAMES)
        )
        return [element.text for element in elements]
