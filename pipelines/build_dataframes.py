"""
Código para hacer el flujo de trabajo completo:\n

"""
import pandas as pd
from parsing.parser import parse_store_llm

# Crear dataframe con los datos ya parseados
def build_dataframe(parsed_products: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(parsed_products)

    # orden lógico de columnas
    cols = [
        "modelo_raw",
        "brand",
        "cpu_brand",
        "cpu_family",
        "cpu_model",
        "ram_gb",
        "storage_gb",
        "gpu_dedicated",
        "precio",
        "tienda",
        "pais",
    ]
    
    for col in cols:
        if col not in df.columns:
            df[col] = None

    return df[cols]


# Construtir la "match_key"
def _safe(val) -> str:
    if val is None:
        return "NONE"
    return str(val).upper().replace(" ", "")


def build_match_key(row) -> str:
    return "_".join([
        _safe(row["brand"]),
        _safe(row["cpu_brand"]),
        _safe(row["cpu_family"]),
        _safe(row["cpu_model"]),
        _safe(row["ram_gb"]),
        _safe(row["storage_gb"]),
        _safe(row["gpu_dedicated"]),
    ])

# Agregar la match_key al dataframe
def add_match_key(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["match_key"] = df.apply(build_match_key, axis=1)
    return df


def process_store(raw_products: list[dict]) -> pd.DataFrame:
    parsed = parse_store_llm(raw_products)  # preparamos la data
    df = build_dataframe(parsed)    # df de la tienda
    df = add_match_key(df)  # agregamos el campo match
    return df


def build_all_stores(raw_by_store: dict[str, list[dict]]) -> pd.DataFrame:
    dfs = []    # lista de dataframes

    for store, raw_products in raw_by_store.items():
        df_store = process_store(raw_products)
        dfs.append(df_store)

    return pd.concat(dfs, ignore_index=True)
