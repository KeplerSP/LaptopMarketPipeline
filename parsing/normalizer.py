"""
Código para darle formato adecuado y limpieza a mis campos
"""

import re
from typing import Optional

# LIMPIAR Y FORMATEAR PRECIO


def normalize_price(price) -> Optional[float]:
    if price is None:
        return None

    if isinstance(price, (int, float)):
        return float(price)

    text = str(price)

    # quitar símbolos
    text = text.replace("$", "").replace(" ", "")

    # formato latino: 1.125.000,00
    if "," in text and "." in text:
        text = text.replace(".", "").replace(",", ".")

    try:
        return float(text)
    except ValueError:
        return None


# ----------- NORMALIZACIÓN DE LA DATA OBTENIDA POR EL LLM -----------


# Lista canónica de marcas
CANONICAL_BRANDS = ["MSI", "HP", "ASUS", "Lenovo", "Dell", "Acer", "Apple"]

# Familia CPU conocida por fabricante
CPU_FAMILIES = {
    "Intel": ["Core i3", "Core i5", "Core i7", "Core i9", "Core Ultra"],
    "AMD": ["Ryzen 5", "Ryzen 7", "Ryzen 9"]
}

# Sufijos válidos para modelo de CPU
VALID_MODEL_SUFFIXES = ["U", "H", "HX", "HS"]

# ---------------------------
# * 0. Raw Model Name
# ---------------------------


def clean_model_name(name: str) -> str:
    if not name:
        return ""

    # Reemplaza comillas raras, símbolos y acentos
    replacements = {
        '”': '"', '“': '"', '’': "'", '‘': "'",
        '®': '', '™': '', '´': "'", '¿': '', '°': '',
    }
    for old, new in replacements.items():
        name = name.replace(old, new)

    # Elimina comas innecesarias dentro de la descripción
    name = name.replace(',', '')

    # Normaliza espacios múltiples
    name = re.sub(r'\s+', ' ', name)

    # Elimina cualquier caracter raro que no sea alfanumérico o símbolos básicos
    name = re.sub(r'[^a-zA-Z0-9\s\-.:"]+', '', name)

    # Asegura comillas estándar alrededor de pulgadas
    name = re.sub(r'(\d+)(["])', r'\1"', name)

    # remover extras comerciales
    name = re.sub(
        r"\b(FULL HD|FHD|WUXGA|OLED|IPS|TOUCH|144HZ|165HZ|240HZ|300HZ)\b.*",
        "",
        name,
        flags=re.IGNORECASE
    )

    return name.strip()


# ---------------------------
# * 1. Brand
# ---------------------------


def normalize_brand(raw_value):
    if not raw_value or not isinstance(raw_value, str):
        return None
    raw_value = raw_value.strip().upper()
    for brand in CANONICAL_BRANDS:
        if brand.upper() in raw_value:
            return brand
    return None

# ---------------------------
# * 2. CPU Brand
# ---------------------------


def normalize_cpu_brand(raw_value):
    if not raw_value or not isinstance(raw_value, str):
        return None
    raw_value = raw_value.strip().lower()
    if "intel" in raw_value:
        return "Intel"
    elif "amd" in raw_value:
        return "AMD"
    return None


# ---------------------------
# * 3. CPU Family
# ---------------------------


def normalize_cpu_family(raw_text: str) -> str | None:
    """
    Detecta SOLO familias explícitas de CPU.
    Si no aparece claramente, devuelve None.
    """
    if not raw_text or not isinstance(raw_text, str):
        return None

    text = raw_text.lower()

    # Intel Core Ultra
    if re.search(r'\b(core\s*)?ultra\b', text):
        return "Core Ultra"

    # Intel Core iX
    match = re.search(r'\b(i[3579])\b', text)
    if match:
        return f"Core {match.group(1).lower()}".replace("i", "i")

    # Intel nuevo naming: "Core 7", "Core 5", etc.
    match = re.search(r'\bcore\s*(3|5|7|9)\b', text)
    if match:
        return f"Core i{match.group(1)}"

    # AMD Ryzen
    match = re.search(r'\bryzen\s*(3|5|7|9)\b', text)
    if match:
        return f"Ryzen {match.group(1)}"

    # Apple Silicon
    if re.search(r'\bm[1-5]\b', text):
        return "Apple Silicon"

    return None


# ---------------------------
# * 4. CPU Model
# ---------------------------


def normalize_cpu_model(raw_value, cpu_family=None):
    if not raw_value or not isinstance(raw_value, str):
        return None

    raw_value = raw_value.strip().upper()

    # Quitar la familia si se sabe
    if cpu_family:
        raw_value = re.sub(re.escape(cpu_family.upper()), "",
                           raw_value, flags=re.IGNORECASE).strip()

    # Buscar patrón de modelo: números de 2-5 dígitos + opcional sufijo de letras
    match = re.search(r"\b(\d{2,5}[A-Z]{0,3})\b", raw_value)
    if match:
        return match.group(1)

    # fallback: si no se encuentra patrón, devolver primera "palabra" alfanumérica
    fallback = re.search(r"\b([A-Z0-9]+)\b", raw_value)
    if fallback:
        return fallback.group(1)

    return None


# ---------------------------
# * 5. RAM
# ---------------------------


def normalize_ram_gb(raw_value):
    if raw_value is None:
        return None

    if isinstance(raw_value, (int, float)):
        value = int(raw_value)

    elif isinstance(raw_value, str):
        # Extraer número
        match = re.search(r"\d+", raw_value.replace(" ", ""))
        if match:
            value = int(match.group())
        else:
            return None
    else:
        return None

    # Rango realista para laptops
    if value < 4 or value > 256:
        return None

    # La RAM real siempre es múltiplo de 4
    if value % 4 != 0:
        return None

    return value

# ---------------------------
# * 6. Storage
# ---------------------------


def normalize_storage_gb(raw_value):
    if raw_value is None:
        return None
    if isinstance(raw_value, int):
        value = raw_value
    elif isinstance(raw_value, str):
        val = raw_value.strip().upper()
        # Detectar TB
        tb_match = re.search(r"(\d+)\s*TB", val)
        if tb_match:
            value = int(tb_match.group(1)) * 1024
        else:
            # Detectar GB
            gb_match = re.search(r"(\d+)\s*GB", val)
            if gb_match:
                value = int(gb_match.group(1))
            else:
                # Solo número suelto
                num_match = re.search(r"\d+", val)
                if num_match:
                    value = int(num_match.group())
                else:
                    return None
    else:
        return None

    return value

# ---------------------------
# * 7. GPU dedicada
# ---------------------------


def normalize_gpu_dedicated(raw_value):
    if not raw_value or not isinstance(raw_value, str):
        return None

    val = raw_value.upper().replace(" ", "")
    # Detectar modelos Nvidia
    match = re.search(r"RTX\d{3,4}", val)
    if match:
        return match.group()
    # Detectar AMD Radeon modelos
    match = re.search(r"RX\d{3,4}", val)
    if match:
        return match.group()
    # Integradas u otros
    return None
