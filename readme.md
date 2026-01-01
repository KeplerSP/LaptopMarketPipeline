# Pipeline de un webcraping sobre el mercado de laptops

Proyecto de **web scraping, extracción semántica con LLM y análisis exploratorio de datos** enfocado en laptops gamer y de consumo, recopilando información desde tiendas reales de retail y generando visualizaciones comparativas de precios y componentes.

El objetivo principal es **desarrollar un pipeline completo de datos**:
scraping → parsing → normalización → análisis → visualización.

---

## Características del proyecto

* Scraping de múltiples tiendas
* Extracción de specificaciones desde texto libre usando LLM
* Normalización de marcas, CPUs y GPUs
* Análisis visual de precios y componentes
* Exportación a CSV

---

## Estructura del proyecto

```
📁 parsing/
│   ├── LLM_extractor.py   # Extracción semántica con LLM (JSON)
│   ├── normalizer.py      # Limpieza y estandarización de campos
│   └── parser.py          # Orquestación parsing → normalización
│
📁 pipelines/
│   └── build_dataframes.py  # Construcción del DataFrame unificado
│
📁 scrapers/
│   ├── browser.py         # Utilidades de navegación / requests
│   ├── falabella.py       # Scraper Falabella
│   ├── oechsle.py         # Scraper Oechsle
│   └── romaElectro.py     # Scraper Roma Electro
│
├── hugging.py             # Carga y configuración del modelo LLM
├── main.py                # Pipeline principal + visualizaciones
├── requirements.txt
└── README.md
```

---

## Extracción con LLM

Se utiliza el modelo:

> **`microsoft/Phi-3-mini-4k-instruct`**

para extraer información estructurada desde strings como:

```
"Gamer Rog Zephyrus G16 Intel Core Ultra 9 RTX5070Ti 32GB RAM 1TB SSD"
```

### Campos extraídos

* `brand`
* `cpu_brand`
* `cpu_family`
* `cpu_model`
* `ram_gb`
* `storage_gb`
* `gpu_dedicated`

El LLM **no normaliza**, solo extrae. La validación y limpieza se realizó de forma por código de determinísta.

---

## Pipeline general

```
Scrapers
   ↓
Texto crudo (títulos)
   ↓
LLM_extractor.py  → JSON estructurado
   ↓
normalizer.py    → valores consistentes
   ↓
build_dataframes.py
   ↓
Análisis + visualización (main.py)
```

---

## Análisis y visualizaciones

El script `main.py` genera automáticamente **5 gráficos**:

### 1. Precio promedio por marca (Top 10)

> Comparación de marcas más caras en promedio.

![texto alternativo](graphs-matplot/Figure_1.png)

---

### 2. Precio promedio según CPU Brand

> Intel vs AMD u otros fabricantes.

![texto alternativo](graphs-matplot/Figure_2.png)

---

### 3. Precio promedio por familia de CPU

> Análisis por gamas (i5, i7, Ryzen 7, Ultra, etc.).


![texto alternativo](graphs-matplot/Figure_3.png)

---

### 4. GPUs dedicadas más comunes (Top 8)

> Popularidad de GPUs dedicadas en el mercado.


![texto alternativo](graphs-matplot/Figure_4.png)

---

### 5. Precio promedio por país (en soles)

> Comparación internacional (precios convertidos a PEN).

![texto alternativo](graphs-matplot/Figure_5.png)

---

## Tecnologías utilizadas

### Scraping

* `selenium`
* `webdriver-manager`

### NLP / LLM

* `transformers`
* `torch`
* `accelerate`
* `bitsandbytes`

### Análisis y visualización

* `pandas`
* `matplotlib`
* `seaborn`

---

## Conversión de moneda

Actualmente se aplica una conversión simple:

* **Argentina → Soles (PEN)** usando un factor fijo

```python
df["precio_soles"] = df.apply(
    lambda row: row["precio"] * 0.0023
    if row["pais"].lower() == "argentina" else row["precio"],
    axis=1
)
```

> Esto es **solo demostrativo**. En producción se recomienda usar una API de tipo de cambio.

---

## ¿Cómo ejecutar?

1. Instalar dependencias:

```bash
pip install -r requirements.txt
```

2. Ejecutar el pipeline:

```bash
python main.py
```

3. Resultado:

* Archivo `all_data.csv`
* 5 gráficos generados en pantalla (y opcionalmente guardables)

---

## Notas técnicas importantes

* El LLM está **cuantizado en 4-bit** para bajo consumo
* Regex se usa **solo para validación y normalización**, no para inferencia
* El diseño prioriza **precisión semántica sobre heurísticas frágiles**

---
