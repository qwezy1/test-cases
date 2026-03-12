import logging
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler('test_report.log', encoding='utf-8', mode='w'),
        logging.StreamHandler()
    ]
)

class SauceDemoTester:
    """Класс для тестирования демо-магазина Sauce Labs"""
    
    BASE_URL = "https://www.saucedemo.com"
    VALID_USER = "standard_user"
    VALID_PASS = "secret_sauce"
    

    SELECTORS = {
        "username": "#user-name",
        "password": "#password",
        "login_btn": "#login-button",
        "error_msg": "[data-test='error']",
        "inventory_item": ".inventory_item",
        "add_to_cart": ".btn_inventory",
        "cart_badge": ".shopping_cart_badge",
        "cart_link": ".shopping_cart_link",
        "menu_btn": "#react-burger-menu-btn",
        "logout_link": "#logout_sidebar_link",
        "sort_dropdown": "[data-test='product-sort-container'] select"
    }

    def __init__(self):
        options = webdriver.ChromeOptions()
        options.add_argument("--start-maximized")
        options.add_argument("--disable-blink-features=AutomationControlled")
        self.driver = webdriver.Chrome(options=options)
        self.wait = WebDriverWait(self.driver, 15)
        self.test_results = {"passed": 0, "failed": 0}
        logging.info("Инициализация тестера завершена")

    def _log_step(self, message: str, success: bool = True):
        status = "good" if success else "bad"
        logging.info(f"{status} {message}")
        if success:
            self.test_results["passed"] += 1
        else:
            self.test_results["failed"] += 1

    def test_login_valid(self):
        """TC-01: Успешная авторизация"""
        logging.info("\n Тест: Успешный вход в систему")
        try:
            self.driver.get(self.BASE_URL)
            self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, self.SELECTORS["username"]))).send_keys(self.VALID_USER)
            self.driver.find_element(By.CSS_SELECTOR, self.SELECTORS["password"]).send_keys(self.VALID_PASS)
            self.driver.find_element(By.CSS_SELECTOR, self.SELECTORS["login_btn"]).click()
            
            
            self.wait.until(EC.url_contains("/inventory.html"))
            items = self.driver.find_elements(By.CSS_SELECTOR, self.SELECTORS["inventory_item"])
            assert len(items) > 0, "Товары не отображаются"
            self._log_step(f"Авторизация успешна, найдено товаров: {len(items)}")
            return True
        except Exception as e:
            self._log_step(f"Ошибка авторизации: {e}", success=False)
            return False

    def test_login_invalid(self):
        """TC-02: Вход с неверным паролем"""
        logging.info("\nТест: Неверные учётные данные")
        try:
            self.driver.get(self.BASE_URL)
            self.driver.find_element(By.CSS_SELECTOR, self.SELECTORS["username"]).send_keys(self.VALID_USER)
            self.driver.find_element(By.CSS_SELECTOR, self.SELECTORS["password"]).send_keys("wrong_password")
            self.driver.find_element(By.CSS_SELECTOR, self.SELECTORS["login_btn"]).click()
            

            error = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, self.SELECTORS["error_msg"])))
            assert error.is_displayed(), "Сообщение об ошибке не показано"
            self._log_step("Корректно отображено сообщение об ошибке")
            return True
        except Exception as e:
            self._log_step(f"Тест не прошёл: {e}", success=False)
            return False

    def test_add_to_cart(self):
        """TC-03: Добавление товара в корзину"""
        logging.info("\n Тест: Добавление товара в корзину")
        try:

            if not self.test_login_valid():
                raise Exception("Не удалось авторизоваться для теста корзины")
            
            add_btn = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, self.SELECTORS["add_to_cart"])))
            add_btn.click()
            
            
            badge = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, self.SELECTORS["cart_badge"])))
            assert badge.text == "1", f"Ожидался счётчик '1', получено '{badge.text}'"
            self._log_step("Товар успешно добавлен в корзину")
            return True
        except Exception as e:
            self._log_step(f"Ошибка при добавлении в корзину: {e}", success=False)
            return False

    def test_menu_navigation(self):
        """TC-04: Проверка меню (Logout)"""
        logging.info("\n Тест: Навигация по меню")
        try:
        
            self.driver.get(self.BASE_URL)
            self.test_login_valid() 
            
            
            menu_btn = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, self.SELECTORS["menu_btn"])))
            menu_btn.click()
            logout_link = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, self.SELECTORS["logout_link"])))
            logout_link.click()
            
            
            self.wait.until(EC.url_to_be(self.BASE_URL))
            self._log_step("Logout выполнен, возврат на страницу входа")
            return True
        except Exception as e:
            self._log_step(f"Ошибка навигации: {e}", success=False)
            return False

    def test_sorting(self):
        """TC-05: Сортировка товаров"""
        logging.info("\nТест: Сортировка товаров по цене")
        try:
            self.driver.get(f"{self.BASE_URL}/inventory.html")
            

            dropdown = self.driver.find_element(By.CSS_SELECTOR, self.SELECTORS["sort_dropdown"])
            dropdown.send_keys("lohi") 
            
            time.sleep(2)
            

            items = self.driver.find_elements(By.CSS_SELECTOR, self.SELECTORS["inventory_item"])
            assert len(items) > 0, "Товары исчезли после сортировки"
            self._log_step(f"Сортировка применена, товаров на странице: {len(items)}")
            return True
        except Exception as e:
            self._log_step(f"Ошибка сортировки: {e}", success=False)
            return False

    def run_all_tests(self):
        """Запуск всех тест-кейсов"""
        logging.info(" Запуск тестовой серии для Sauce Demo")
        logging.info("="*60)
        
        tests = [
            self.test_login_valid,
            self.test_login_invalid,
            self.test_add_to_cart,
            self.test_menu_navigation,
            self.test_sorting
        ]
        
        for test_func in tests:
            try:
                test_func()
                time.sleep(1.5) 
            except Exception as e:
                logging.error(f" Критическая ошибка в {test_func.__name__}: {e}")
        
        logging.info("\n" + "="*60)
        logging.info(" ИТОГОВЫЙ ОТЧЁТ")
        logging.info(f" Пройдено: {self.test_results['passed']}")
        logging.info(f" Провалено: {self.test_results['failed']}")
        total = self.test_results['passed'] + self.test_results['failed']
        if total > 0:
            success_rate = self.test_results['passed'] / total * 100
            logging.info(f" Успешность: {success_rate:.1f}%")
        logging.info("="*60)

    def cleanup(self):
        """Закрытие браузера"""
        if self.driver:
            logging.info("Закрытие браузера")
            self.driver.quit()

if __name__ == "__main__":
    tester = SauceDemoTester()
    try:
        tester.run_all_tests()
    finally:
        tester.cleanup()