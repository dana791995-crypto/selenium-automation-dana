from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

BASE_URL = "https://www.meuhedet.co.il/"


def test_doctors_digital_visit_flow():
    # Browser configuration
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option("useAutomationExtension", False)

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    wait = WebDriverWait(driver, 25)

    def click(by, value, msg=None):
        wait.until(EC.element_to_be_clickable((by, value))).click()
        if msg:
            print(msg)

    def type_text(by, value, text, msg=None, clear=True):
        el = wait.until(EC.element_to_be_clickable((by, value)))
        if clear:
            el.clear()
        el.send_keys(text)
        if msg:
            print(msg)

    try:
        print("Starting doctors search flow")

        driver.get(BASE_URL)
        wait.until(EC.presence_of_element_located((By.ID, "global-search-input-box")))
        print("Home page loaded")

        # Search for doctors
        type_text(By.ID, "global-search-input-box", "רופא", msg="Doctor search entered", clear=False)

        # Doctors category
        click(By.ID, "sector_toggle_link_100", "Doctors category selected")

        # Specialty: עור ומין
        click(By.ID, "input_opener_23641", "Service field opened")
        click(By.XPATH, "//span[normalize-space()='עור ומין']", "Specialty selected")

        # Region: מרכז
        click(By.ID, "input_opener_23651", "Region filter opened")
        click(By.XPATH, "//span[normalize-space()='מרכז']", "Region selected")

        # City: תל אביב - יפו
        click(By.XPATH, "//span[contains(normalize-space(),'חיפוש יישוב')]", "City search opened")
        type_text(By.CSS_SELECTOR, "input.multiselect__input", "תל אביב", msg="City typed", clear=True)
        click(By.XPATH, "//span[contains(normalize-space(),'תל אביב - יפו')]", "City selected")

        # Language: עברית
        click(By.ID, "input_opener_23642", "Language filter opened")
        click(By.XPATH, "//span[normalize-space()='עברית']", "Language selected")

        # Reception times: day + morning
        click(By.ID, "input_opener_23652", "Reception time filter opened")
        click(By.XPATH, "//span[normalize-space()=\"ב'\"]", "Day selected")
        click(By.XPATH, "//span[normalize-space()='לפנה\"צ']", "Time selected")

        # Gender: זכר
        click(By.ID, "input_opener_23643", "Gender filter opened")
        click(By.XPATH, "//span[normalize-space()='זכר']", "Gender selected")

        # Digital visit
        click(By.XPATH, "//span[contains(normalize-space(),'ביקור דיגיטלי')]", "Digital visit enabled")

        # Results validation
        results = wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, ".doctor-card, .cardWrap, [class*='doctor']"))
        print(f"Results found: {len(results)}")
        assert len(results) > 0

        print("Flow completed successfully")

    finally:
        driver.quit()
