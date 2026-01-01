"""
Código para realizar el verdadero "parsing" a los datos extraidos
"""

from parsing.LLM_extractor import extract_laptop_specs

from parsing.normalizer import (
    clean_model_name,
    normalize_brand,
    normalize_cpu_brand,
    normalize_cpu_family,
    normalize_cpu_model,
    normalize_ram_gb,
    normalize_storage_gb,
    normalize_gpu_dedicated
)


def clean_raw_products(rawProducts: list[str]) -> list[str]:
    """
    Limpia y normaliza los nombres de los modelos de laptop.
    """
    cleantedProducts = []
    for p in rawProducts:
        clean = clean_model_name(p)
        cleantedProducts.append(clean)

    return cleantedProducts


def parse_store_llm(raw_products: list[dict], batch_size: int = 4) -> list[dict]:
    """
    Normalizamos los datos obtenidos por el LLM
    """
    # Obtenemos la lista de modelos de todas las laptops scrapeadas
    modelos_raw = [p.get("modelo", "") for p in raw_products]

    # Limpiamos los modelos
    modelos = clean_raw_products(modelos_raw)

    # obtenemos las especifícaciones de todas las laptops
    batch_results = extract_laptop_specs(modelos, batch_size=batch_size)

    parsed_products = []

    for raw, llm_res in zip(raw_products, batch_results):
        
        try:
            # Aplicamos la normalización a cada campo
            brand = normalize_brand(llm_res.get("brand"))
            cpu_brand = normalize_cpu_brand(llm_res.get("cpu_brand"))
            cpu_family = normalize_cpu_family(llm_res.get("cpu_family"))
            cpu_model = normalize_cpu_model(llm_res.get("cpu_model"))
            ram_gb = normalize_ram_gb(llm_res.get("ram_gb"))
            storage_gb = normalize_storage_gb(llm_res.get("storage_gb"))
            gpu_dedicated = normalize_gpu_dedicated(llm_res.get("gpu_dedicated"))
            
            parsed = {
                "modelo_raw": raw.get("modelo", "Not defined model"),
                "brand": brand,
                "cpu_brand": cpu_brand,
                "cpu_family": cpu_family,
                "cpu_model": cpu_model,
                "ram_gb": ram_gb,
                "storage_gb": storage_gb,
                "gpu_dedicated": gpu_dedicated,
                "precio": raw.get("precio"),
                "tienda": raw.get("tienda"),
                "pais": raw.get("pais"),
            }
            parsed_products.append(parsed)
            
        except Exception as e:
            print("Error parsing. Reason:\n", e)
        
    return parsed_products

