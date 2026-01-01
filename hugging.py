from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
import torch
import json
import re
from time import perf_counter

MODEL = "microsoft/Phi-3-mini-4k-instruct"

bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_compute_dtype=torch.float16,
    bnb_4bit_use_double_quant=True
)

tokenizer = AutoTokenizer.from_pretrained(MODEL)

model = AutoModelForCausalLM.from_pretrained(
    MODEL,
    quantization_config=bnb_config,
    device_map="cuda"
)

model.eval()
torch.set_grad_enabled(False)

# Warm-up (solo una vez)
_ = model.generate(
    **tokenizer("Warm up", return_tensors="pt").to("cuda"),
    max_new_tokens=5
)

device = "cuda" if torch.cuda.is_available() else "cpu"

system_prompt = (
    "You are a strict JSON generator.\n"
    "You MUST ONLY return valid JSON.\n"
    "You MUST NOT add new keys.\n"
    "You MUST use exactly these keys:\n"
    "brand, cpu_brand, cpu_family, cpu_model, ram_gb, storage_gb, gpu_dedicated\n"
    "You are not allowed (never) to do comments (like // or # or anyother type)"
    "Values must be:\n"
    "- strings\n"
    "- integers\n"
    "- null\n"
    "Examples:\n"
    "\n"
    "Input: \"HP Pavilion - Intel Core i5-1135G7 - 8GB RAM - 256GB SSD - Intel Iris Xe\"\n"
    "Output: {\"brand\":\"HP\",\"cpu_brand\":\"Intel\",\"cpu_family\":\"Core i5\",\"cpu_model\":\"1135G7\",\"ram_gb\":8,\"storage_gb\":256,\"gpu_dedicated\":null}\n"
    "\n"
    "Input: \"ASUS TUF Gaming - AMD Ryzen 7 7735HS - 16GB - 1TB - RTX 4050\"\n"
    "Output: {\"brand\":\"ASUS\",\"cpu_brand\":\"AMD\",\"cpu_family\":\"Ryzen 7\",\"cpu_model\":\"7735HS\",\"ram_gb\":16,\"storage_gb\":1024,\"gpu_dedicated\":\"RTX4050\"}\n"
)


def clean_json_response(response: str) -> str:
    """
    Limpia la respuesta del modelo para extraer solo el JSON válido.
    """
    # 1. Remover markdown code blocks
    response = re.sub(r'```json\s*', '', response)
    response = re.sub(r'```\s*', '', response)

    # 2. Buscar el JSON entre llaves
    json_match = re.search(r'\{.*\}', response, re.DOTALL)
    if json_match:
        response = json_match.group(0)

    # 3. Limpiar espacios extras
    response = response.strip()

    return response


def fix_common_json_errors(s: str) -> str:
    # Eliminar comentarios //
    s = re.sub(r'//.*', '', s)

    # Agregar comillas faltantes en keys
    s = re.sub(r'\n\s*([a-zA-Z_]+)\s*:', r'\n  "\1":', s)

    # Eliminar keys no permitidas
    allowed = {"brand", "cpu_brand", "cpu_family",
               "cpu_model", "ram_gb", "storage_gb", "gpu_dedicated"}
    try:
        obj = json.loads(s)
        obj = {k: obj.get(k, None) for k in allowed}
        return json.dumps(obj)
    except Exception:
        return s


def extract_specs(text: str, device: str = device) -> dict:
    """
    Extrae especificaciones de laptops usando un LLM local.
    """
    user_prompt = f"""
    Fields to extract (return null if missing):
    - brand (string)
    - cpu_brand (string: "Intel" or "AMD")
    - cpu_model (string: model number like "14900HX")
    - ram_gb (integer)
    - storage_gb (integer)
    - gpu_dedicated (string or null)

    Remember, return EXACTLY this JSON structure:
    {{
        "brand": null,
        "cpu_brand": null,
        "cpu_model": null,
        "ram_gb": null,
        "storage_gb": null,
        "gpu_dedicated": null
    }}
    No comments. No explanations. No markdown. No extra info.    
    Text:
    {text}

    Return only JSON:
    """

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    inputs = tokenizer(prompt, return_tensors="pt").to(device)

    with torch.no_grad():
        output = model.generate(
            **inputs,
            max_new_tokens=120,
            do_sample=False,
            repetition_penalty=1.1,
            pad_token_id=tokenizer.eos_token_id
        )

    response = tokenizer.decode(
        output[0][inputs["input_ids"].shape[-1]:],
        skip_special_tokens=True
    ).strip()

    # DEBUG: Ver qué genera el modelo
    print("=== RESPUESTA CRUDA DEL MODELO ===")
    print(response)
    print("=" * 40)

    # Limpiar y parsear
    try:
        cleaned = clean_json_response(response)
        cleaned = fix_common_json_errors(cleaned)
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        print(f"❌ Error parseando JSON: {e}")
        print(f"Respuesta limpia: {cleaned}")

        # Fallback: retornar estructura vacía
        return {
            "brand": None,
            "cpu_brand": None,
            "cpu_model": None,
            "ram_gb": None,
            "storage_gb": None,
            "gpu_dedicated": None,
            "_error": "JSON parsing failed",
            "_raw_response": response[:200]  # Primeros 200 chars para debug
        }


def extract_specs_batch(texts: list[str], device: str = device) -> list[dict]:
    """
    Batch: una sola llamada a model.generate()
    """
    prompts = []

    for text in texts:
        user_prompt = f"""
        Fields to extract (return null if missing):
        - brand (string)
        - cpu_brand (string: "Intel" or "AMD")
        - cpu_family (string: e.g. "Core i9", "Core i7", "Ryzen 7", "Ryzen 9", "Xeon")
        - cpu_model (string: model number only, e.g. "14900HX", "7840HS")
        - ram_gb (integer)
        - storage_gb (integer)
        - gpu_dedicated (string or null)
        Example conversions:
        "I3 1315U" => cpu_brand: "Intel", cpu_family: "Core i3", cpu_model: "1315U"
        "I5 13420H" => cpu_brand: "Intel", cpu_family: "Core i5", cpu_model: "13420H"
        "Ryzen 7 5800H" => cpu_brand: "AMD", cpu_family: "Ryzen 7", cpu_model: "5800H"
        You only have to return EXACTLY this JSON structure:
        {{
            "brand": null,
            "cpu_brand": null,
            "cpu_family": null,
            "cpu_model": null,
            "ram_gb": null,
            "storage_gb": null,
            "gpu_dedicated": null
        }}
        Text to extact:
        {text}
        """

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        one_prompt = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True
        )

        prompts.append(one_prompt)

    # Tokenización en batch (padding automático)
    inputs = tokenizer(
        prompts,
        return_tensors="pt",
        padding=True
    ).to(device)

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=140,
            do_sample=False,
            repetition_penalty=1.1,
            pad_token_id=tokenizer.eos_token_id
        )

    results = []    # Lista de diccionarios

    for i in range(len(prompts)):
        prompt_len = inputs["input_ids"][i].shape[0]

        response = tokenizer.decode(
            outputs[i][prompt_len:],
            skip_special_tokens=True
        ).strip()

        # # DEBUG: Ver qué genera el modelo
        # print("=== RESPUESTA CRUDA DEL MODELO ===")
        # print(response)
        # print("=" * 40)

        try:
            cleaned = clean_json_response(response)
            cleaned = fix_common_json_errors(cleaned)
            parsed = json.loads(cleaned)
        except Exception:
            parsed = {
                "brand": None,
                "cpu_brand": None,
                "cpu_family": None,
                "cpu_model": None,
                "ram_gb": None,
                "storage_gb": None,
                "gpu_dedicated": None,
                "_error": "JSON parsing failed",
                "_raw_response": response[:200]
            }

        results.append(parsed)

    return results


# ======= ALTERNATIVA: Prompt Mejorado con Few-Shot =======

def extract_specs_fewshot(text: str) -> dict:
    """
    Versión con ejemplos (few-shot learning) para mejorar precisión.
    """
    user_prompt = f"""
    Extract laptop specifications and return ONLY a JSON object.

    Examples:

    Input: "HP Pavilion - Intel Core i5-1135G7 - 8GB RAM - 256GB SSD - Intel Iris Xe"
    Output: {{"brand":"HP","cpu_brand":"Intel","cpu_model":"1135G7","ram_gb":8,"storage_gb":256,"gpu_dedicated":null}}

    Input: "ASUS TUF Gaming - AMD Ryzen 7 7735HS - 16GB - 512GB - RTX 4050"
    Output: {{"brand":"ASUS","cpu_brand":"AMD","cpu_model":"7735HS","ram_gb":16,"storage_gb":512,"gpu_dedicated":"RTX4050"}}

    Now extract from this text:
    {text}

    JSON:
    """

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

    with torch.no_grad():
        output = model.generate(
            **inputs,
            max_new_tokens=120,
            do_sample=False,
            repetition_penalty=1.1,
            pad_token_id=tokenizer.eos_token_id
        )

    response = tokenizer.decode(
        output[0][inputs["input_ids"].shape[-1]:],
        skip_special_tokens=True
    ).strip()

    print("=== RESPUESTA (FEW-SHOT) ===")
    print(response)
    print("=" * 40)

    try:
        cleaned = clean_json_response(response)
        cleaned = fix_common_json_errors(cleaned)
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return {
            "brand": None,
            "cpu_brand": None,
            "cpu_model": None,
            "ram_gb": None,
            "storage_gb": None,
            "gpu_dedicated": None,
            "_error": "JSON parsing failed",
            "_raw_response": response[:200]
        }


# ======= PRUEBAS =======

if __name__ == "__main__":

    # print("🚀 Device:", device)

    # Casos de prueba
    test_cases = [
        'MSI Thin - I5 13420H - 32GB Ram DDR5 - 1TB SSD - 15.6” Full HD - Nvidia GeForce RTX 4060 8GB',
        "Lenovo Ideapad 5 16IRU9 - Intel Core Ultra 7 150U 10 Núcleos - 16GB Ram DDR5 6600MHz - 1TB SSD - 16” Full HD+ (1920x1200) - Touch",
        'Lenovo Legion 5 15IRX10 - I9 14900HX 24 Núcleos - 64GB Ram DDR5 5600MHz - 1TB SSD - 15.1" 2.5K (2560x1600) OLED 165Hz - Nvidia GeForce RTX 5070 8GB',
        "ASUS Vivobook X1404V - I3 1315U 6 Núcleos - 12GB Ram - 256GB SSD - 14” Full HD",
        "Lenovo Loq 15ARP9 - AMD Ryzen 7 7435HS 8 Núcleos - 32GB Ram DDR5 5600MHz - 1TB SSD - Nvidia GeForce RTX 4070 8GB - 15.6” Full HD 144Hz"
    ]

    print("\n\n🧪 PRUEBA 1: Batch Processing ---> Un conjunto laptops")
    print("=" * 60)
    inicio = perf_counter()     # INCIAR CRONÓMETRO
    # results_batch = extract_specs_batch(test_cases)
    results_batch = extract_specs_batch(test_cases)
    fin = perf_counter()    # TERMINAR CRONÓMETRO
    print(f"Tiempo transcurrido: {fin - inicio:.6f} segundos")
    print("\n✅ Resultados batch:")
    for i, r in enumerate(results_batch, 1):
        print(f"\n{i}. {r.get('brand', 'N/A')} - {r.get('cpu_model', 'N/A')}")

    # print("\n\n🧪 PRUEBA 2: Con Few-Shot Learning ---> Una sola laptop")
    # print("=" * 60)
    # inicio = perf_counter()     # INCIAR CRONÓMETRO
    # result2 = extract_specs_fewshot(test_cases[1])
    # fin = perf_counter()    # TERMINAR CRONÓMETRO
    # print(f"Tiempo transcurrido: {fin - inicio:.6f} segundos")
    # print("\n✅ Resultado:")
    # print(json.dumps(result2, indent=2, ensure_ascii=False))
