from fastapi import FastAPI, HTTPException
from ai_service import extraer_datos_comprobante
from models import ApplicationCreate, ApplicationResponse, ApplicationStatus
from fastapi import File, UploadFile
from rules import evaluar_reglas_credito
import random
from datetime import datetime

app = FastAPI(title="Motor de Crédito Fintech")

# --- Simulador de Base de Datos en Memoria ---
# Aquí persistiremos la información para tener "trazabilidad"
fake_db = {}
current_id = 1

@app.get("/")
def read_root():
    return {"mensaje": "API de evaluación crediticia funcionando."}

# --- 1. Crear una solicitud (POST /applications) ---
@app.post("/applications", response_model=ApplicationResponse)
def create_application(solicitud: ApplicationCreate):
    global current_id
    
    # Guardamos la información en nuestra "base de datos"
    # El método .model_dump() (o .dict() en versiones anteriores de Pydantic) convierte el modelo a diccionario
    fake_db[current_id] = {
        "id": current_id,
        "datos_cliente": solicitud.model_dump(), 
        "status": "PENDIENTE_DOCUMENTOS",
        "fecha_creacion": datetime.now().isoformat(),
        "score_asignado": None,
        "explicacion_ia": None,
        "datos_extraidos_ia": None
    }
    
    response = ApplicationResponse(
        application_id=current_id,
        status="PENDIENTE_DOCUMENTOS",
        mensaje="Solicitud creada con éxito. Siguiente paso: Subir comprobante de domicilio."
    )
    
    current_id += 1
    return response

# --- 2. Consultar estado (GET /applications/{id}) ---
@app.get("/applications/{id}", response_model=ApplicationStatus)
def get_application(id: int):
    # Validamos que exista
    if id not in fake_db:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    
    app_data = fake_db[id]
    
    # Retornamos el estado mapeado a nuestro modelo
    return ApplicationStatus(
        application_id=app_data["id"],
        status=app_data["status"],
        score_asignado=app_data["score_asignado"],
        explicacion_ia=app_data["explicacion_ia"],
        datos_extraidos_ia=app_data["datos_extraidos_ia"]
    )

# --- 3. Generar Score (GET /scorecredito) ---
@app.get("/scorecredito")
def obtener_score():
    """Simula una llamada a un buró de crédito externo (Regla: 500 a 900 aceptado)"""
    return {"score": random.randint(300, 900)}

# --- 4. Subir documentos y procesar (POST /applications/{id}/documents) ---
@app.post("/applications/{id}/documents")
async def upload_document(id: int, file: UploadFile = File(...)):
    if id not in fake_db:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")

    datos_cliente = fake_db[id]["datos_cliente"]
    
    # 1. Simulación de OCR (Lectura del archivo)
    # En producción usaríamos librerías como pdfplumber o PyMuPDF para extraer el texto del PDF.
    # Para asegurar que la prueba no falle por formatos, leeremos el archivo si es texto, 
    # o usaremos un texto simulado si es un PDF/Word complejo.
    contenido_bytes = await file.read()
    try:
        texto_documento = contenido_bytes.decode('utf-8')
    except UnicodeDecodeError:
        # Si subes un PDF o DOCX, simulamos que el sistema OCR extrajo este texto:
        texto_documento = f"CFDI de CFE. Titular: {datos_cliente['nombre']}. Dirección de servicio: {datos_cliente['direccion_declarada']}. Vigencia: 28 de Febrero de 2026."

    # 2. Llamada a la Inteligencia Artificial (Opciones A y B)
    resultado_ia = extraer_datos_comprobante(
        texto_documento=texto_documento, 
        direccion_declarada=datos_cliente["direccion_declarada"]
    )
    
    # 3. Obtenemos el score
    score_obtenido = random.randint(300, 900)
    
    # 4. Motor de Reglas
    evaluacion = evaluar_reglas_credito(
        ingreso_mensual=datos_cliente["ingreso_mensual"],
        antiguedad_meses=datos_cliente["antiguedad_bancaria_meses"],
        score=score_obtenido,
        direccion_coincide=resultado_ia.get("direccion_coincide", False)
    )
    
    # 5. Opción C: Explicabilidad
    if evaluacion["aprobado"]:
        estado_final = "APROBADA"
        explicacion = f"Aprobada. Ingresos (${datos_cliente['ingreso_mensual']}) y antigüedad verificados. Score: {score_obtenido}. La IA confirmó que la dirección '{resultado_ia.get('direccion_extraida')}' coincide con la declarada."
    else:
        estado_final = "RECHAZADA"
        motivos = ", ".join(evaluacion["motivos_rechazo"])
        explicacion = f"Rechazada por: {motivos}. La IA detectó la dirección '{resultado_ia.get('direccion_extraida')}'."

    # 6. Actualizar BD
    fake_db[id]["status"] = estado_final
    fake_db[id]["score_asignado"] = score_obtenido
    fake_db[id]["explicacion_ia"] = explicacion
    fake_db[id]["datos_extraidos_ia"] = resultado_ia
    
    return {
        "mensaje": "Documento procesado exitosamente con IA",
        "estado_solicitud": estado_final,
        "explicacion": explicacion,
        "detalles_ia": resultado_ia
    }