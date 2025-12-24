import time

from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class LabServicesPage(BasePage):
    BASE_URL = "https://www.meuhedet.co.il/"

    SEARCH_INPUT = (By.ID, "global-search-input-box")
    LAB_CATEGORY = (By.ID, "sector_toggle_link_103")

    REGION_OPENER = (By.ID, "input_opener_23651")
    DAY_TIME_OPENER = (By.ID, "input_opener_23652")

    def open_home(self):
        self.open(self.BASE_URL)
        print("Home page loaded")

    def search_lab_services(self, text="שירותי מעבדה"):
        self.type_text(*self.SEARCH_INPUT, text=text, msg="Lab services search entered")
        self.click_retry(*self.LAB_CATEGORY, msg="Lab services category selected")

    def set_region(self, region="דרום"):
        self.click_retry(*self.REGION_OPENER, msg="Region filter opened")
        self.click_retry(By.XPATH, f"//span[normalize-space()='{region}']", msg="Region set")

    def set_city(self, city="שדרות"):
        self.click_retry(By.CSS_SELECTOR, "#facet_drop_23651 .multiselect__tags", msg="City filter opened")
        self.type_text(By.CSS_SELECTOR, "#facet_drop_23651 input.multiselect__input", city, msg="City entered", clear=True)
        self.click_retry(By.XPATH, f"//span[normalize-space()='{city}']", msg="City selected")

    def set_day_and_time(self, day="ב'", time_of_day='לפנה"צ'):
        self.click_retry(*self.DAY_TIME_OPENER, msg="Day and time filter opened")
        self.click_retry(By.XPATH, f"//span[normalize-space()=\"{day}\"]", msg="Day selected")
        self.click_retry(By.XPATH, f"//span[normalize-space()='{time_of_day}']", msg="Time selected")

    def filter_has_appointments(self):
        self.click_retry(By.XPATH, "//span[contains(normalize-space(),'זימון תור')]", msg="Appointment availability filter applied")

    def open_specific_lab_page(self, city="שדרות"):
        print("Opening lab page")

        xpath = (
            f"//span[contains(normalize-space(),'בדיקות') and "
            f"contains(normalize-space(),'מעבדה') and "
            f"contains(normalize-space(),'{city}')]"
        )

        last_exc = None
        for _ in range(6):
            try:
                title_span = self.wait.until(EC.element_to_be_clickable((By.XPATH, xpath)))
                a = title_span.find_element(By.XPATH, "./ancestor::a[1]")
                self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", a)
                self.driver.execute_script("arguments[0].click();", a)

                self.wait.until(EC.url_contains("/poi/location/"))
                print("Lab page loaded")
                return
            except StaleElementReferenceException as e:
                last_exc = e
                time.sleep(0.4)

        raise last_exc

    def click_appointment_button(self):
        self.click_retry(
            By.XPATH,
            "//a[contains(@href,'/umbraco/surface/AuthSurface/ProviderPageAuth')]",
            msg="Appointment button clicked"
        )

    def go_to_authentication(self):
        self.click_retry(By.XPATH, "//button[normalize-space()='הזדהות']", msg="Authentication screen opened")

    # ---------- NEW: robust auth locators ----------

    def _id_input(self):
        # מנסה כמה סלקטורים נפוצים (IDs משתנים)
        candidates = [
            (By.ID, "input_uniq_23"),
            (By.CSS_SELECTOR, "input[type='tel']"),
            (By.CSS_SELECTOR, "input[type='text']"),
            (By.XPATH, "//input[contains(@placeholder,'תעודת') or contains(@placeholder,'זהות') or contains(@aria-label,'תעודת') or contains(@aria-label,'זהות')]"),
            (By.XPATH, "//input[contains(@name,'id') or contains(@id,'id')]"),
        ]
        for by, sel in candidates:
            els = self.driver.find_elements(by, sel)
            if els:
                return (by, sel)
        # fallback: תמתין לראשון שיזוהה
        return candidates[0]

    def _birthdate_input(self):
        candidates = [
            (By.ID, "dp_input_25"),
            (By.CSS_SELECTOR, "input[type='date']"),
            (By.XPATH, "//input[contains(@placeholder,'תאריך') or contains(@aria-label,'תאריך')]"),
            (By.XPATH, "//input[contains(@name,'birth') or contains(@id,'birth') or contains(@name,'date') or contains(@id,'date')]"),
        ]
        for by, sel in candidates:
            els = self.driver.find_elements(by, sel)
            if els:
                return (by, sel)
        return candidates[0]

    def fill_id_and_birthdate(self, id_number: str, birth_date: str):
        # ת"ז
        by1, sel1 = self._id_input()
        el1 = self.wait.until(EC.element_to_be_clickable((by1, sel1)))
        el1.clear()
        el1.send_keys(id_number)
        print("ID number entered")

        # תאריך לידה
        by2, sel2 = self._birthdate_input()
        el2 = self.wait.until(EC.element_to_be_clickable((by2, sel2)))
        el2.clear()
        el2.send_keys(birth_date)
        print("Birth date entered")

    def submit_authentication(self):
        # כפתור המשך לפי טקסט — הכי יציב
        self.click_retry(By.XPATH, "//button[normalize-space()='המשך']", msg="Continue clicked")
