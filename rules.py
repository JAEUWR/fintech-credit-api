def evaluar_reglas_credito(ingreso_mensual: float, antiguedad_meses: int, score: int, direccion_coincide: bool) -> dict:
    motivos_rechazo = []

    # Regla 1: Ingreso mensual > $10,000 (puedes ajustar el monto)
    if ingreso_mensual < 10000:
        motivos_rechazo.append("Ingreso mensual menor al mínimo requerido ($10,000).")
    
    # Regla 2: Antigüedad bancaria > 6 meses
    if antiguedad_meses < 6:
        motivos_rechazo.append("Antigüedad bancaria menor a 6 meses.")
        
    # Regla 3: Score entre 500 y 900 (Requisito estricto de la prueba)
    if score < 500 or score > 900:
        motivos_rechazo.append(f"Score crediticio ({score}) fuera del rango aceptado (500-900).")
        
    # Regla 4: Dirección válida y consistente
    if not direccion_coincide:
        motivos_rechazo.append("La dirección del comprobante no coincide con la registrada.")

    # Si la lista de motivos está vacía, se aprueba
    aprobado = len(motivos_rechazo) == 0
    
    return {
        "aprobado": aprobado,
        "motivos_rechazo": motivos_rechazo
    }