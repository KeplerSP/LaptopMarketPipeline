"""
Extractor de especificaciones usando LLM (HuggingFace local)
"""
from hugging import extract_specs_batch


def extract_laptop_specs(modelos: list[str], batch_size: int = 20) -> list[dict]:
    """
    Extrae especifícaciones de una o varias laptops usando batching\n
    """
    all_results = []

    # Procesamos en grupos de 'batch_size' elementos
    for i in range(0, len(modelos), batch_size):
        batch = modelos[i:i + batch_size]   # seleccionamos max.4 laptops

        results = extract_specs_batch(batch)  # obtenemos lista de diccionarios

        all_results.extend(results)  # anexamos las listas

    return all_results


# Para una laptop
def extract_one_laptop(modelo: str) -> dict:
    """
    Extrae especifícaciones de una única laptop
    """
    return extract_laptop_specs([modelo])[0]
