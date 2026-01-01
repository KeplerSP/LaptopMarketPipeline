# para instalar automáticamente chromedriver
from webdriver_manager.chrome import ChromeDriverManager
# driver de Selenium
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
# Para modificar las opciones de webdriver en Chrome
from selenium.webdriver.chrome.options import Options


def iniciar_chrome():
    """ Inicia Chrome con los parámetros indicados y devuelve el driver"""

    # Instalamos la versión de chromedriver correspondiente. Nos devuelve la ruta completa
    #ruta = ChromeDriverManager(path='./chromedriver').install() # Añadimos LOG_LEVEL , log_level=0 para una salida limpia en la terminal
    ruta = ChromeDriverManager().install()

    # OPCIONES de CHROME
    options = Options() # Instanciamos las opciones de Chrome
    user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36'
    options.add_argument(f'user-agent={user_agent}') # Define un user agent personalizado
    #options.add_argument('--windows-size=1000,1000') # Para configurar el alto y ancho de la ventana de Chrome
    options.add_argument("--headless=new") # Para ejecutar Chrome sin abrir la ventana
    options.add_argument('--start-maximized') # Para maximizar la ventana de Chrome (solo funciona si no tenemos definida un tamaño con '--windows-size= )
    options.add_argument('--disable-web-security') # Deshabilita la politica del mismo origen o Same Origin Policy
    options.add_argument('--disable-extension') # Para que no cargue las extensiones de Chrome
    options.add_argument('--disable-notifications') # Para bloquear las notificaciones de Chrome
    options.add_argument('--ignore-certificate-errors') # Para ignorar el aviso "Su conexión no es privada"
    options.add_argument('--no-sandbox') # Deshabilita el modo sandbox
    """La función 'sandbox' en el navegador Chrome se utiliza para aislar y limitar los recursos a los que un sitio web puede acceder o modificar. Esto incluye los recursos del sistema, como archivos y carpetas, así como también otros sitios web abiertos en pestañas diferentes. Al restringir el acceso a estos recursos, se pueden prevenir ataques maliciosos que intenten robar información privada o dañar el sistema. La función 'sandbox' se ejecuta en un entorno separado, lo que significa que cualquier actividad malintencionada es limitada y no puede afectar al sistema principal."""
    options.add_argument('--log-level=3') # Para que chromedriver no muestre nada en la terminal
    options.add_argument('--allow-running-insecure-content') # Desactiva el aviso de "contenido no seguro"
    options.add_argument('--no-default-browser.check') # Evita el aviso de que Chrome no es el navegador por defecto
    options.add_argument('--no-first-run') # Evita la ejecución de ciertas tareas que se realizan la primera vez que se ejecuta Chrome
    options.add_argument('--no-proxy-server') # Para no usar proxy, sino conexiones directas
    options.add_argument('--disable-blink-features=AutomationControlled') # Evita que selenium sea detectado por los boot de las páginas web
    # PARÁMETROS A OMITIR EN EL INICIO DE CHROME
    exp_opt = [
        'enable-automation', # Para que no muestre la notificación 'Un software automatizado de pruebas está controlando Chrome
        'ignore-certificate-errors', # Para ignorar errores de certificados (a veces esta caducados)
        'enable-logging' # Para que no se muestre en la terminal "DevTools listening on...."
            ]
    options.add_experimental_option('excludeSwitches', exp_opt)
    # PARÉMETROS QUE DEFINEN PREFERENCIAS EN CHROMEDRIVER
    prefs = {
            'profile.defaul_content_setting_values.notifications' : 2, # notificaciones: 0=perguntar | 1=permitir | 2=no permitir
            'intl.accept_languages' : ['es-ES', 'es'], # Para definir el idioma del navegador
            'credentials_enable_service' : False # Para evitar que Chrome nos pregunte si queremos guardar la contraseña al logearnos
            }
    options.add_experimental_option('prefs', prefs)
    # Instanciamos el servicio de chromedriver
    s = Service(ruta)
    # Intanciamos webdriver de salenium con Chrome
    driver = webdriver.Chrome(service=s, options=options)
    # devolvemos el driver
    return driver
