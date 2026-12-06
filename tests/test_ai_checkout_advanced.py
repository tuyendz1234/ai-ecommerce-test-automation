import pytest
import allure
from selenium.webdriver.common.by import By
from pages.login_page import LoginPage
from pages.base_page import BasePage

@allure.feature("Checkout Advanced")
class TestCheckoutAdvanced:

    @allure.story("Checkout with missing Last Name")
    def test_checkout_missing_lastname(self, driver):
        login_page = LoginPage(driver)
        base_page = BasePage(driver)
        
        login_page.open()
        login_page.login("standard_user", "secret_sauce")
        
        base_page.click_element((By.CSS_SELECTOR, "[data-test='add-to-cart-sauce-labs-backpack']"))
        base_page.click_element((By.CSS_SELECTOR, ".shopping_cart_link"))
        base_page.click_element((By.ID, "checkout"))
        
        base_page.enter_text((By.ID, "first-name"), "Tuyen")
        base_page.enter_text((By.ID, "postal-code"), "100000")
        base_page.click_element((By.ID, "continue"))
        
        error_text = base_page.get_text((By.CSS_SELECTOR, "[data-test='error']"))
        assert "Error: Last Name is required" in error_text

    @allure.story("Checkout with missing Postal Code")
    def test_checkout_missing_postal_code(self, driver):
        login_page = LoginPage(driver)
        base_page = BasePage(driver)
        
        login_page.open()
        login_page.login("standard_user", "secret_sauce")
        
        base_page.click_element((By.CSS_SELECTOR, "[data-test='add-to-cart-sauce-labs-backpack']"))
        base_page.click_element((By.CSS_SELECTOR, ".shopping_cart_link"))
        base_page.click_element((By.ID, "checkout"))
        
        base_page.enter_text((By.ID, "first-name"), "Tuyen")
        base_page.enter_text((By.ID, "last-name"), "Nguyen")
        base_page.click_element((By.ID, "continue"))
        
        error_text = base_page.get_text((By.CSS_SELECTOR, "[data-test='error']"))
        assert "Error: Postal Code is required" in error_text

    @allure.story("Checkout price calculation verification")
    def test_checkout_price_calculation(self, driver):
        login_page = LoginPage(driver)
        base_page = BasePage(driver)
        
        login_page.open()
        login_page.login("standard_user", "secret_sauce")
        
        base_page.click_element((By.CSS_SELECTOR, "[data-test='add-to-cart-sauce-labs-backpack']"))
        base_page.click_element((By.CSS_SELECTOR, "[data-test='add-to-cart-sauce-labs-bike-light']"))
        base_page.click_element((By.CSS_SELECTOR, ".shopping_cart_link"))
        base_page.click_element((By.ID, "checkout"))
        
        base_page.enter_text((By.ID, "first-name"), "Tuyen")
        base_page.enter_text((By.ID, "last-name"), "Nguyen")
        base_page.enter_text((By.ID, "postal-code"), "100000")
        base_page.click_element((By.ID, "continue"))
        
        subtotal_text = base_page.get_text((By.CSS_SELECTOR, "[data-test='subtotal-label']"))
        tax_text = base_page.get_text((By.CSS_SELECTOR, "[data-test='tax-label']"))
        total_text = base_page.get_text((By.CSS_SELECTOR, "[data-test='total-label']"))
        
        subtotal = float(subtotal_text.split("$")[1])
        tax = float(tax_text.split("$")[1])
        total = float(total_text.split("$")[1])
        
        assert round(subtotal + tax, 2) == round(total, 2)

    @allure.story("Cancel checkout process")
    def test_checkout_cancel_button(self, driver):
        login_page = LoginPage(driver)
        base_page = BasePage(driver)
        
        login_page.open()
        login_page.login("standard_user", "secret_sauce")
        
        base_page.click_element((By.CSS_SELECTOR, "[data-test='add-to-cart-sauce-labs-backpack']"))
        base_page.click_element((By.CSS_SELECTOR, ".shopping_cart_link"))
        base_page.click_element((By.ID, "checkout"))
        base_page.click_element((By.ID, "cancel"))
        
        assert "/cart.html" in driver.current_url
