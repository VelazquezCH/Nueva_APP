from datetime import datetime

ruta = "error.txt"

def escribir_error(errores):
    with open(ruta, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now()}] {str(errores)}\n")