"""
PUNTO DE ENTRADA / "Composition Root"
========================================
Este archivo es el UNICO lugar del backend donde se conectan todas
las capas entre si (inyeccion de dependencias manual):

    Presentation  --usa-->  Application (casos de uso)
    Application   --usa-->  Domain (interfaces abstractas)
    Infrastructure --implementa--> Domain (interfaces abstractas)

Es decir: aqui se decide que la "ClasificadorCelular" del dominio se
implementa con `ClasificadorMobileNetV2` (TensorFlow), que el
"RepositorioUsuarios" se implementa con `RepositorioUsuariosSQLite`, y
luego se le "inyectan" esas implementaciones concretas a los casos de
uso, que solo conocen las interfaces.

Para correr el servidor:
    python app.py
El servidor queda escuchando en http://localhost:5000
"""

import logging

from flask import Flask
from flask_cors import CORS

from application.use_cases.analizar_imagen import AnalizarImagenCasoDeUso
from application.use_cases.autenticar_usuario import AutenticarUsuarioCasoDeUso
from application.use_cases.gestionar_usuarios import (
    CambiarEstadoUsuarioCasoDeUso,
    CrearUsuarioCasoDeUso,
    EliminarUsuarioCasoDeUso,
    ListarUsuariosCasoDeUso,
)
from config import Config
from infrastructure.ml.clasificador_mobilenet import ClasificadorMobileNetV2
from infrastructure.persistence.sqlite_usuario_repository import RepositorioUsuariosSQLite
from infrastructure.security.auth_service import JWTAuthService
from presentation.middlewares.auth_middleware import (
    crear_decorador_rol_requerido,
    crear_decorador_token_requerido,
)
from presentation.routes.admin_routes import crear_blueprint_admin
from presentation.routes.analysis_routes import crear_blueprint_analisis
from presentation.routes.auth_routes import crear_blueprint_auth
from presentation.routes.health_routes import blueprint_salud
from presentation.routes.view_routes import blueprint_vistas

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def crear_app(config: type[Config] = Config) -> Flask:
    """
    Application Factory: crea y configura la instancia de Flask. Usar
    una factory (en vez de una variable global `app`) facilita hacer
    pruebas automatizadas con distintas configuraciones en el futuro
    (Sesion 13 del cronograma: pruebas unitarias / casos de prueba).
    """
    app = Flask(__name__)
    app.config.from_object(config)

    # CORS: permite que el frontend (servido en otro puerto/origen)
    # pueda hacer peticiones a esta API sin ser bloqueado por el navegador.
    CORS(app, origins=config.ORIGENES_PERMITIDOS, supports_credentials=True)

    # ----- INFRAESTRUCTURA (implementaciones concretas) -----
    repo_usuarios = RepositorioUsuariosSQLite(config.RUTA_BASE_DE_DATOS)
    auth_service = JWTAuthService(config.SECRET_KEY, config.HORAS_EXPIRACION_TOKEN)
    clasificador_ia = ClasificadorMobileNetV2(config.RUTA_MODELO_IA)

    # ----- CASOS DE USO (capa de aplicacion), recibiendo las interfaces -----
    caso_autenticar = AutenticarUsuarioCasoDeUso(repo_usuarios, auth_service)
    caso_listar_usuarios = ListarUsuariosCasoDeUso(repo_usuarios)
    caso_crear_usuario = CrearUsuarioCasoDeUso(repo_usuarios, auth_service)
    caso_eliminar_usuario = EliminarUsuarioCasoDeUso(repo_usuarios)
    caso_cambiar_estado_usuario = CambiarEstadoUsuarioCasoDeUso(repo_usuarios)
    caso_analizar_imagen = AnalizarImagenCasoDeUso(clasificador_ia)

    # ----- MIDDLEWARES -----
    token_requerido = crear_decorador_token_requerido(auth_service)
    rol_requerido = crear_decorador_rol_requerido()

    # ----- RUTAS (blueprints) -----
    app.register_blueprint(crear_blueprint_auth(caso_autenticar))
    app.register_blueprint(
        crear_blueprint_admin(
            caso_listar_usuarios,
            caso_crear_usuario,
            caso_eliminar_usuario,
            caso_cambiar_estado_usuario,
            token_requerido,
            rol_requerido,
        )
    )
    app.register_blueprint(crear_blueprint_analisis(caso_analizar_imagen, token_requerido))
    app.register_blueprint(blueprint_salud)
    app.register_blueprint(blueprint_vistas)

    return app


app = crear_app()

if __name__ == "__main__":
    # use_reloader=False evita que Flask cargue el modelo de IA DOS
    # VECES al arrancar (el reloader de depuracion de Flask lanza un
    # proceso hijo que reimporta todo el modulo). Si vas a editar el
    # codigo en caliente, puedes poner use_reloader=True a costa de
    # esperar el doble al iniciar.
    app.run(host="0.0.0.0", port=Config.PUERTO, debug=Config.DEBUG, use_reloader=False)