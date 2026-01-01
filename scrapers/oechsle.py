from scrapers.browser import iniciar_chrome
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
# Para definir el tipo de búsquedas del elemento
from selenium.webdriver.common.by import By

import re


def getLinks(driver) -> dict:
    """
    Returns:
        lista de links
    """
    enlaces = driver.find_elements(
        By.CSS_SELECTOR, "a.resultItem__link.resultItem__detail--link")

    lista_links = [enlace.get_attribute('href') for enlace in enlaces]
    return lista_links


def getPrice(driver, listLinks) -> dict:
    """
    Returns:
        dict: { name -> url }
    """
    resultados = {}

    for link in listLinks:
        driver.get(link)

        try:
            model_elements = driver.find_elements(
                By.CSS_SELECTOR, "div.fn.productName")

            model = model_elements[1].text

            precios_p = driver.find_elements(
                By.CSS_SELECTOR, "#containerPrice > p.price")

            if len(precios_p) > 1:
                precio_text = precios_p[1].text
            elif len(precios_p) == 1:
                precio_text = precios_p[0].text
            else:
                precio_text = "0"

            # Extraer solo los dígitos y el punto decimal
            match = re.search(r"[\d,.]+", precio_text)
            if match:
                price_number = float(match.group().replace(",", ""))
            else:
                price_number = None

            resultados[model] = price_number

        except Exception as e:
            print(f"Error en link {link}: {e}")

    return resultados


def scrape_oechsle() -> list[dict]:
    driver = iniciar_chrome()
    url = 'https://www.oechsle.pe/tecnologia/computo/laptops'
    driver.get(url)

    links = getLinks(driver)

    namePrecios = getPrice(driver, links)

    productos = []  # lista de diccionarios

    for modelo, precio in namePrecios.items():
        productos.append({
            "modelo": modelo,
            "precio": precio,
            "tienda": "oechsle",
            "pais": "Peru"
        })

    driver.quit()
    return productos
