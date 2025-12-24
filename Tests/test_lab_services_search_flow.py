from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from pages.lab_services_page import LabServicesPage


def test_lab_services_search_flow():
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.maximize_window()

    try:
        print("Starting lab appointment flow")

        page = LabServicesPage(driver)

        page.open_home()
        page.search_lab_services("שירותי מעבדה")
        page.set_region("דרום")
        page.set_city("שדרות")
        page.set_day_and_time(day="ב'", time_of_day='לפנה"צ')
        page.filter_has_appointments()

        page.open_specific_lab_page()
        page.click_appointment_button()

        page.go_to_authentication()
        page.fill_id_and_birthdate("123456782", "07/09/1995")
        page.submit_authentication()

        print("Flow completed successfully")

    finally:
        driver.quit()
