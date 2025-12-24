from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class DoctorsPage(BasePage):
    BASE_URL = "https://www.meuhedet.co.il/"

    # locators
    SEARCH_INPUT = (By.ID, "global-search-input-box")
    DOCTORS_CATEGORY = (By.ID, "sector_toggle_link_100")

    SERVICE_OPENER = (By.ID, "input_opener_23641")
    REGION_OPENER = (By.ID, "input_opener_23651")
    LANGUAGE_OPENER = (By.ID, "input_opener_23642")
    RECEPTION_OPENER = (By.ID, "input_opener_23652")
    GENDER_OPENER = (By.ID, "input_opener_23643")

    RESULTS_SELECTOR = (By.CSS_SELECTOR, ".doctor-card, .cardWrap, [class*='doctor']")

    def open_home(self):
        self.open(self.BASE_URL)
        self.wait_visible(*self.SEARCH_INPUT)
        print("Home page loaded")

    def search_doctor_keyword(self, keyword="רופא"):
        # אחרי ההקלדה הדף יכול לרענן תוצאות/DOM -> לא עושים שום find_element אחרי זה בלי wait
        self.type_text(*self.SEARCH_INPUT, text=keyword, msg="Doctor search entered", clear=False)
        # מחכים רגע קטן שהחיפוש “יתיישב”
        self.wait.until(EC.presence_of_element_located(self.DOCTORS_CATEGORY))

    def select_doctors_category(self):
        # כאן בד"כ נופל stale -> משתמשים ב-retry
        self.click_retry(*self.DOCTORS_CATEGORY, msg="Doctors category selected")

    def select_specialty(self, name="עור ומין"):
        self.click_retry(*self.SERVICE_OPENER, msg="Service field opened")
        self.click_retry(By.XPATH, f"//span[normalize-space()='{name}']", msg="Specialty selected")

    def select_region(self, name="מרכז"):
        self.click_retry(*self.REGION_OPENER, msg="Region filter opened")
        self.click_retry(By.XPATH, f"//span[normalize-space()='{name}']", msg="Region selected")

    def select_city(self, city_query="תל אביב", city_full="תל אביב - יפו"):
        self.click_retry(By.XPATH, "//span[contains(normalize-space(),'חיפוש יישוב')]", msg="City search opened")
        self.type_text(By.CSS_SELECTOR, "input.multiselect__input", city_query, msg="City typed", clear=True)
        self.click_retry(By.XPATH, f"//span[contains(normalize-space(),'{city_full}')]", msg="City selected")

    def select_language(self, name="עברית"):
        self.click_retry(*self.LANGUAGE_OPENER, msg="Language filter opened")
        self.click_retry(By.XPATH, f"//span[normalize-space()='{name}']", msg="Language selected")

    def select_reception_time(self, day="ב'", time_of_day='לפנה"צ'):
        self.click_retry(*self.RECEPTION_OPENER, msg="Reception time filter opened")
        self.click_retry(By.XPATH, f"//span[normalize-space()=\"{day}\"]", msg="Day selected")
        self.click_retry(By.XPATH, f"//span[normalize-space()='{time_of_day}']", msg="Time selected")

    def select_gender(self, name="זכר"):
        self.click_retry(*self.GENDER_OPENER, msg="Gender filter opened")
        self.click_retry(By.XPATH, f"//span[normalize-space()='{name}']", msg="Gender selected")

    def enable_digital_visit(self):
        self.click_retry(By.XPATH, "//span[contains(normalize-space(),'ביקור דיגיטלי')]", msg="Digital visit enabled")

    def get_results_count(self):
        # אם התוצאות נטענות מחדש, זה יציב יותר
        results = self.wait.until(lambda d: d.find_elements(*self.RESULTS_SELECTOR))
        return len(results)
