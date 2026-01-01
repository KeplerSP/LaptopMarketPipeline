from scrapers.browser import iniciar_chrome
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
# Para definir el tipo de búsquedas del elemento
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException


def clean_falabella_url(url: str) -> str:
    return url.split("?")[0]


def getLinks(driver) -> dict:
    """
    Returns:
        lista de links
    """
    enlaces = driver.find_elements(By.CSS_SELECTOR, "a.pod.pod-link")

    lista_links = [enlace.get_attribute('href') for enlace in enlaces]

    cleaned_links = []

    for link in lista_links:
        url = clean_falabella_url(link)
        cleaned_links.append(url)

    return cleaned_links


def getPrice(driver, listLinks) -> dict:
    """
    Returns:
        dict: { name -> url }
    """
    precios = {}
    wait = WebDriverWait(driver, 20)    # solo crea el objeto

    for link in listLinks:
        try:
            driver.get(link)

            model_element = wait.until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "h1.product-name")
                )
            )

            model = model_element.text.strip()

            price_element = wait.until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "span.primary.senary")
                )
            )

            price_text = price_element.text
            price_clean = (
                price_text.replace("S/", "")
                .replace(" ", "")
                .replace(".", "")
                .replace(",", ".")
            )

            precios[model] = float(price_clean)

        except TimeoutException:
            print(f"Timeout en link {link}")

        except Exception as e:
            print(f"Error en link {link}: {e}")

    return precios


def scrape_falabella() -> list[dict]:
    driver = iniciar_chrome()
    url = 'https://www.falabella.com.pe/falabella-pe/category/cat40712/Laptops'
    driver.get(url)

    links = getLinks(driver)

    namePrecios = getPrice(driver, links)

    productos = []  # lista de diccionarios

    for modelo, precio in namePrecios.items():
        productos.append({
            "modelo": modelo,
            "precio": precio,
            "tienda": "falabella",
            "pais": "Peru"
        })

    driver.quit()
    return productos
