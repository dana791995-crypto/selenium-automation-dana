from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


def test_lab_services_search_flow():
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    wait = WebDriverWait(driver, 25)
    driver.maximize_window()

    def click(by, value, msg=None):
        wait.until(EC.element_to_be_clickable((by, value))).click()
        if msg:
            print(msg)

    def type_text(by, value, text, msg=None):
        el = wait.until(EC.element_to_be_clickable((by, value)))
        el.clear()
        el.send_keys(text)
        if msg:
            print(msg)

    try:
        print("Starting lab appointment flow")

        driver.get("https://www.meuhedet.co.il/")
        print("Home page loaded")

        # Search for lab services
        type_text(By.ID, "global-search-input-box", "שירותי מעבדה", "Lab services search entered")
        click(By.ID, "sector_toggle_link_103", "Lab services category selected")

        # Apply filters
        click(By.ID, "input_opener_23651", "Region filter opened")
        click(By.XPATH, "//span[normalize-space()='דרום']", "Region set to South")

        click(By.CSS_SELECTOR, "#facet_drop_23651 .multiselect__tags", "City filter opened")
        type_text(By.CSS_SELECTOR, "#facet_drop_23651 input.multiselect__input", "שדרות", "City entered")
        click(By.XPATH, "//span[normalize-space()='שדרות']", "City selected")

        click(By.ID, "input_opener_23652", "Day and time filter opened")
        click(By.XPATH, "//span[normalize-space()=\"ב'\"]", "Day selected")
        click(By.XPATH, "//span[normalize-space()='לפנה\"צ']", "Time selected")

        click(By.XPATH, "//span[contains(normalize-space(),'זימון תור')]", "Appointment availability filter applied")

        # Open specific lab page
        print("Opening lab page")
        title_span = wait.until(EC.element_to_be_clickable((
            By.XPATH,
            "//span[contains(normalize-space(),'בדיקות') and contains(normalize-space(),'מעבדה') and contains(normalize-space(),'שדרות')]"
        )))
        title_span.find_element(By.XPATH, "./ancestor::a[1]").click()

        wait.until(EC.url_contains("/poi/location/"))
        print("Lab page loaded")

        # Appointment flow
        click(
            By.XPATH,
            "//a[contains(@href,'/umbraco/surface/AuthSurface/ProviderPageAuth')]",
            "Appointment button clicked"
        )

        click(By.XPATH, "//button[normalize-space()='הזדהות']", "Authentication screen opened")

        type_text(By.ID, "input_uniq_23", "123456782", "ID number entered")
        type_text(By.ID, "dp_input_25", "07/09/1995", "Birth date entered")

        click(By.XPATH, "//button[normalize-space()='המשך']", "Continue clicked")

        print("Flow completed successfully")

    finally:
        driver.quit()
