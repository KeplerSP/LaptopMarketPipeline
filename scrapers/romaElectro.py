from scrapers.browser import iniciar_chrome
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
# Para definir el tipo de búsquedas del elemento
from selenium.webdriver.common.by import By


def getNameLink(driver) -> dict:
    """
    Returns:
        dict: { name -> url }
    """
    # Buscar todos los <a> con clase item-link
    enlaces = driver.find_elements(By.CSS_SELECTOR, "a.item-link")

    resultado = {}

    for enlace in enlaces:
        title = enlace.get_attribute("title")
        href = enlace.get_attribute("href")

        if title and href:
            resultado[title] = href

    return resultado


def getPrice(driver, nameLink) -> dict:
    """
    Returns:
        dict: { name -> url }
    """
    precios = {}

    for name, link in nameLink.items():
        driver.get(link)

        try:
            price_element = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "price_display"))
            )
            precio = price_element.text.strip()
            
            # LIMPIAR MONEDA
            precio_limpio = (
                precio.replace("$", "")
                    .replace(".", "")
                    .replace(",", ".")
                    .strip()
            )

            precio_float = float(precio_limpio)

            precios[name] = precio_float
            
        except Exception:
            precios[name] = None    # Precio no encontrado

    return precios


def scrape_romaelectro() -> list[dict]:
    driver = iniciar_chrome()
    url = 'https://www.romaelectro.com.ar/productos?gad_source=1&gad_campaignid=21648003487&gbraid=0AAAAA-Fu7Q3Uk8C4PKvi8BozeStLq1Qhv&mpage=6'
    driver.get(url)

    nameLink = getNameLink(driver)

    namePrecios = getPrice(driver, nameLink)

    productos = []  # lista de diccionarios

    for modelo, url in nameLink.items():
        productos.append({
            "modelo": modelo,
            "precio": namePrecios.get(modelo, "No encontrado"),
            "tienda": "romaElectro",
            "pais": "Argentina"
        })

    driver.quit()
    return productos
