import google.generativeai as genai
import json

# Configura tu clave
genai.configure(api_key="TU_API_KEY_AQUI")

# Usamos el modelo que es bueno con texto estructurado
model = genai.GenerativeModel('models/gemini-2.5-flash')

def extraer_datos_comprobante(texto_documento: str, direccion_declarada: str) -> dict:
    """
    Cumple con Opción A (Extracción) y Opción B (Validación Semántica)
    """
    prompt = f"""
    Eres un analista de crédito experto. Revisa el siguiente texto extraído de un comprobante de domicilio:
    "{texto_documento}"
    
    Tareas:
    1. Extrae la dirección completa.
    2. Extrae la fecha de vigencia o periodo de facturación.
    3. Extrae el nombre del titular.
    4. Compara la dirección extraída con esta dirección declarada por el cliente: "{direccion_declarada}".
       ¿Coinciden semánticamente? (Ignora diferencias menores como abreviaturas, 'Av.' vs 'Avenida'). Responde true o false.

    Devuelve ÚNICAMENTE un JSON válido con esta estructura, sin formato Markdown ni texto extra:
    {{
        "direccion_extraida": "...",
        "vigencia": "...",
        "nombre_titular": "...",
        "direccion_coincide": true/false
    }}
    """
    
    try:
        response = model.generate_content(prompt)
        # Limpiamos la respuesta por si el modelo agrega ```json al principio
        texto_limpio = response.text.replace('```json', '').replace('```', '').strip()
        return json.loads(texto_limpio)
    except Exception as e:
        print(f"Error con la IA: {e}")
        # Retorno de seguridad (Fallback) en caso de que la IA falle
        return {
            "direccion_extraida": "No detectada",
            "vigencia": "No detectada",
            "nombre_titular": "No detectado",
            "direccion_coincide": False
        }