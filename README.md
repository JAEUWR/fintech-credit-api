# API de Evaluación Crediticia - Fintech

Este proyecto es una prueba de concepto (PoC) para un sistema de aprobación de créditos al consumo, diseñado para reducir tiempos de evaluación, minimizando errores manuales y proveyendo trazabilidad mediante Inteligencia Artificial y un motor de reglas.

## A. Diseño

### 1. Arquitectura
```mermaid
graph TD
    Client[Cliente / Frontend] -->|REST API| FastAPI[Backend FastAPI]
    FastAPI -->|Lectura/Escritura| DB[(Diccionario en Memoria / PoC)]
    FastAPI -->|Prompting & Extracción| AI[Google Gemini 2.5 Flash]
    FastAPI -->|Evaluar| Rules[Motor de Reglas]

```

### 2. Modelo de Datos

```mermaid
erDiagram
    SOLICITUD ||--|{ DOCUMENTO : contiene
    SOLICITUD {
        int id PK
        string nombre
        string rfc
        string curp
        float ingreso_mensual
        string direccion_declarada
        string status
        int score_asignado
        string explicacion_ia
    }
    DOCUMENTO {
        string direccion_extraida
        string vigencia
        boolean direccion_coincide
    }

```

### 3. Diagrama de Flujo

```mermaid
sequenceDiagram
    participant Cliente
    participant API as FastAPI
    participant IA as Gemini 2.5
    participant Reglas as Motor de Reglas

    Cliente->>API: POST /applications
    API-->>Cliente: Retorna ID (PENDIENTE)
    Cliente->>API: POST /documents (Sube PDF/txt)
    API->>IA: Envía texto para extracción
    IA-->>API: JSON (Dirección, Vigencia, Match Semántico)
    API->>Reglas: Evalúa Ingresos, Antigüedad, Score e IA
    Reglas-->>API: Aprobado / Rechazado
    API-->>Cliente: Respuesta Final y Explicabilidad

```

## C. Documento Técnico

### Decisiones Técnicas

* **Framework:** Se eligió **FastAPI** por su alto rendimiento, soporte asíncrono (ideal para no bloquear el hilo principal durante las llamadas a la IA) y la autogeneración de documentación (Swagger).
* **Validación de Datos:** Uso de **Pydantic** para garantizar cargas útiles estrictas, minimizando validaciones manuales.
* **Integración de IA:** Se optó por **Google Gemini** para unificar en una sola llamada la extracción de datos, validación semántica y generación de explicabilidad estructurada, lo que optimiza la latencia del servicio.
* **Manejo de Excepciones:** Se implementaron bloques `try-except` con valores por defecto (*fallback*) para asegurar que la API no se caiga si el servicio del LLM no está disponible.

### Qué dejaría para Producción

1. **Migración de SDK de IA:** Migraría del paquete deprecado `google.generativeai` al nuevo `google.genai` para asegurar soporte a largo plazo, tal como recomienda la documentación oficial.
2. **Procesamiento Asíncrono Real:** Movería la llamada al LLM y el OCR a una cola de tareas en segundo plano (ej. Celery + RabbitMQ) para devolver una respuesta inmediata al cliente y evitar *timeouts* en la subida de documentos.
3. **Persistencia y Almacenamiento:** Migraría el diccionario en memoria a una base de datos relacional (**PostgreSQL**) y almacenaría los documentos físicos en **AWS S3** o **Google Cloud Storage**.
4. **Escalabilidad (Strategy Pattern):** Para escalar a otros productos (TDC, PYMES), el código base no requiere cambios mayores. El endpoint delegaría la evaluación a clases de reglas específicas dependiendo del `tipo_producto` recibido, manteniendo el código limpio y mantenible.

```

