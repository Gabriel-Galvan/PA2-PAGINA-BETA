"""
CAPA: PRESENTATION / Configuracion transversal
=================================================
Configuracion centralizada del backend. Lee variables de entorno si
existen (recomendado en produccion) y si no, usa valores por defecto
pensados para correr el proyecto localmente durante el curso.

NOTA DE SEGURIDAD: en un despliegue real, SECRET_KEY debe venir de una
variable de entorno y nunca quedar hardcodeada en el repositorio. Aqui
se deja un valor por defecto solo para que el proyecto academico
funcione "out of the box".
"""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Config:
    # Clave usada para firmar los tokens JWT de sesion.
    SECRET_KEY = os.environ.get("SECRET_KEY", "clave-secreta-academica-cambiar-en-produccion")

    # Horas que dura una sesion antes de que el token expire y haya que volver a iniciar sesion.
    HORAS_EXPIRACION_TOKEN = int(os.environ.get("HORAS_EXPIRACION_TOKEN", "8"))

    # Ruta del archivo SQLite (PB: 'archivo SQL lite' para usuarios/login).
    RUTA_BASE_DE_DATOS = os.environ.get(
        "RUTA_BASE_DE_DATOS", os.path.join(BASE_DIR, "database", "cervix_app.db")
    )

    # Ruta del modelo de IA entrenado (PB-08: modelo exportado para produccion).
    # Formato .keras (nativo de Keras 3 / TF 2.12+). Para usar el .h5 anterior,
    # cambia la extension de vuelta a .h5 y ajusta el nombre del archivo.
    RUTA_MODELO_IA = os.environ.get(
        "RUTA_MODELO_IA", os.path.join(BASE_DIR, "modelo_cancer_cervical.keras")
    )

    # Origenes permitidos para CORS: la app frontend (servida con un
    # servidor estatico local, ver frontend/README.md) y file:// para
    # cuando se abre el index.html directamente con doble clic.
    ORIGENES_PERMITIDOS = os.environ.get(
        "ORIGENES_PERMITIDOS",
        "http://localhost:5500,http://127.0.0.1:5500,http://localhost:5173,null",
    ).split(",")

    DEBUG = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    PUERTO = int(os.environ.get("PUERTO", "5000"))