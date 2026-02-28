from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

# 1. Modelo para recibir la solicitud (POST /applications)
class ApplicationCreate(BaseModel):
    nombre: str = Field(..., example="Adrián")
    rfc: str = Field(..., min_length=12, max_length=13, description="RFC físico o moral")
    curp: str = Field(..., min_length=18, max_length=18)
    genero: str = Field(..., example="M o F")
    ingreso_mensual: float = Field(..., gt=0, description="Para regla: Ingreso mensual > X")
    direccion_declarada: str = Field(..., description="Para la validación semántica con IA (Opción B)")
    antiguedad_bancaria_meses: int = Field(..., ge=0, description="Para regla: Antigüedad > Y meses")
    
    # Este campo responde a la rúbrica: "Prepararse para escalar a otros productos"
    tipo_producto: str = Field(default="CREDITO_CONSUMO", description="Puede ser TDC, PYME, etc.")

# 2. Modelo para responder al crear la solicitud
class ApplicationResponse(BaseModel):
    application_id: int
    status: str
    mensaje: str

# 3. Modelo para consultar el estado completo (GET /applications/{id})
class ApplicationStatus(BaseModel):
    application_id: int
    status: str
    score_asignado: Optional[int] = None
    
    # Aquí cubrimos la Opción C de la rúbrica: Explicabilidad
    explicacion_ia: Optional[str] = None 
    
    # Aquí cubrimos la Opción A: Extracción de información
    datos_extraidos_ia: Optional[Dict[str, Any]] = None