from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

from pages.doctors_page import DoctorsPage


def test_doctors_digital_visit_flow():
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option("useAutomationExtension", False)

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

    try:
        print("Starting doctors search flow")

        page = DoctorsPage(driver)

        page.open_home()
        page.search_doctor_keyword("רופא")
        page.select_doctors_category()

        page.select_specialty("עור ומין")
        page.select_region("מרכז")
        page.select_city(city_query="תל אביב", city_full="תל אביב - יפו")
        page.select_language("עברית")
        page.select_reception_time(day="ב'", time_of_day='לפנה"צ')
        page.select_gender("זכר")
        page.enable_digital_visit()

        count = page.get_results_count()
        print(f"Results found: {count}")
        assert count > 0

        print("Flow completed successfully")

    finally:
        driver.quit()
