"""
Prompt for the orientation detection fallback (0 / 90 / 180 / 270 degrees CW).
"""

ORIENTATION_PROMPT = (
    "Analiza la orientación de esta imagen de una hoja de anotación oficial de baloncesto FIBA.\n"
    "Una planilla FIBA correctamente orientada está en formato VERTICAL (portrait), con:\n"
    "- El encabezado (FIBA / título / datos del partido) arriba.\n"
    "- Las tablas de equipos (Equipo A arriba, Equipo B abajo) a la izquierda.\n"
    "- La columna de anotación progresiva a la derecha.\n"
    "- El pie de página (marcador final y firmas) abajo.\n"
    "- Todo el texto legible normalmente de izquierda a derecha.\n\n"
    "Indica cuántos grados EN SENTIDO HORARIO (clockwise) debe rotarse esta imagen para quedar derecha:\n"
    "- \"0\": ya está vertical derecha.\n"
    "- \"90\": está acostada hacia la izquierda (encabezado en el borde izquierdo); rotar 90° horario la endereza.\n"
    "- \"180\": está vertical pero boca abajo (encabezado abajo); rotar 180° la endereza.\n"
    "- \"270\": está acostada hacia la derecha (encabezado en el borde derecho); rotar 270° horario (90° antihorario) la endereza.\n\n"
    "Responde únicamente un objeto JSON válido con la clave \"rotation_cw\" cuyo valor sea \"0\", \"90\", \"180\" o \"270\"."
)
