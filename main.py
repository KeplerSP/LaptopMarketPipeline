# Scraping a tiendas
from scrapers.romaElectro import scrape_romaelectro
from scrapers.falabella import scrape_falabella
from scrapers.oechsle import scrape_oechsle

# Procesar datos
from pipelines.build_dataframes import build_all_stores
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd


def main():
    # ----------------------------
    # Scraping
    # ----------------------------
    data_roma = scrape_romaelectro()
    data_falabella = scrape_falabella()
    data_oechsle = scrape_oechsle()

    raw_data = {
        "romaElectro": data_roma,
        "falabella": data_falabella,
        "oechsle": data_oechsle,
    }
    
    # --------------------------------------
    # Limpieza y preparación de los datos
    # --------------------------------------

    df = build_all_stores(raw_data)
    
    df.to_csv("all_data.csv", index=False)
    
    # df = pd.read_csv('all_data.csv')
    
    # ----------------------------
    # Transformación de precios a soles
    # ----------------------------
    df["precio_soles"] = df.apply(
        lambda row: row["precio"] *
        0.0023 if str(row["pais"]).lower() == "argentina" else row["precio"],
        axis=1
    )

    # Filtrar filas con precio válido
    df_plot = df[df["precio_soles"].notna()].copy()

    # Configuración general
    sns.set(style="whitegrid")

    # ======================================================
    # 1. Precio promedio por marca (Top 10)
    # ======================================================
    brand_price = (
        df_plot.groupby("brand")["precio_soles"]
        .mean()
        .dropna()
        .sort_values()
        .tail(10)
    )

    plt.figure(figsize=(10, 5))
    sns.barplot(
        x=brand_price.values,
        y=brand_price.index,
        palette="viridis"
    )
    plt.title("Precio promedio por marca (Top 10)")
    plt.xlabel("Precio promedio (Soles)")
    plt.ylabel("Marca")
    plt.tight_layout()
    plt.show()

    # ======================================================
    # 2. Precio promedio según CPU Brand
    # ======================================================
    cpu_brand_price = (
        df_plot.groupby("cpu_brand")["precio_soles"]
        .mean()
        .dropna()
    )

    plt.figure(figsize=(6, 4))
    sns.barplot(
        x=cpu_brand_price.index,
        y=cpu_brand_price.values,
        palette="Set2"
    )
    plt.title("Precio promedio según CPU Brand")
    plt.xlabel("CPU Brand")
    plt.ylabel("Precio promedio (Soles)")
    plt.tight_layout()
    plt.show()

    # ======================================================
    # 3. Precio promedio por familia de CPU
    # ======================================================
    cpu_family_price = (
        df_plot.groupby("cpu_family")["precio_soles"]
        .mean()
        .dropna()
        .sort_values()
    )

    plt.figure(figsize=(10, 5))
    sns.barplot(
        x=cpu_family_price.index,
        y=cpu_family_price.values,
        palette="coolwarm"
    )
    plt.title("Precio promedio por familia de CPU")
    plt.xlabel("Familia de CPU")
    plt.ylabel("Precio promedio (Soles)")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.show()

    # ======================================================
    # 4. GPUs dedicadas más comunes (Top 8)
    # ======================================================
    gpu_counts = (
        df_plot["gpu_dedicated"]
        .dropna()
        .value_counts()
        .head(8)
    )

    plt.figure(figsize=(10, 5))
    sns.barplot(
        x=gpu_counts.index,
        y=gpu_counts.values,
        palette="magma"
    )
    plt.title("GPUs dedicadas más comunes")
    plt.xlabel("GPU")
    plt.ylabel("Cantidad de laptops")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.show()

    # ======================================================
    # 5. Precio promedio por país (en soles)
    # ======================================================
    country_price = (
        df_plot.groupby("pais")["precio_soles"]
        .mean()
        .dropna()
    )

    plt.figure(figsize=(6, 4))
    sns.barplot(
        x=country_price.index,
        y=country_price.values,
        palette="pastel"
    )
    plt.title("Precio promedio por país (en soles)")
    plt.xlabel("País")
    plt.ylabel("Precio promedio (Soles)")
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
