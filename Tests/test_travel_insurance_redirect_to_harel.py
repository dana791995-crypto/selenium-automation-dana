import allure
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from pages.harel_travel_page import HarelTravelPage


@allure.title("Travel Insurance - Redirect to Harel + Wizard Flow")
def test_travel_insurance_redirect_to_harel():
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.maximize_window()

    try:
        page = HarelTravelPage(driver, timeout=30)

        page.open_meuhedet_and_click_purchase()
        page.click_purchase_new_customer()
        page.select_destination_europe()
        page.fill_dates_dynamic()
        page.fill_traveler_details()
        page.assert_coverages_and_coverage_36()

    finally:
        driver.quit()
