import allure
from selenium.webdriver.common.by import By
from pages.base_page import BasePage


@allure.feature("External E-commerce Reusability")
class TestAutomationExercise:
    SEARCH_INPUT = (By.ID, "search_product")
    SEARCH_BUTTON = (By.ID, "submit_search")
    SEARCH_TITLE = (By.CSS_SELECTOR, "h2.title.text-center")
    PRODUCT_NAMES = (By.CSS_SELECTOR, ".features_items .productinfo p")

    @allure.story("Search product on Automation Exercise")
    def test_search_product_blue_top(self, driver):
        base_page = BasePage(driver)
        driver.get("https://automationexercise.com/products")

        base_page.enter_text(self.SEARCH_INPUT, "Blue Top")
        base_page.click_element(self.SEARCH_BUTTON)

        title_text = base_page.get_text(self.SEARCH_TITLE)
        assert "SEARCHED PRODUCTS" in title_text.upper(), (
            f"Expected 'SEARCHED PRODUCTS' in '{title_text}'"
        )

        products = base_page.find_elements(self.PRODUCT_NAMES)
        assert len(products) > 0, "No products found in search results"
        assert "blue top" in products[0].text.lower(), (
            f"First product text '{products[0].text}' does not contain 'Blue Top'"
        )
