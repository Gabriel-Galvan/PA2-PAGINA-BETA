"""
CAPA: PRESENTATION (Presentacion) - Rutas de Vistas (paginas HTML)
=====================================================================
A diferencia de auth_routes.py / admin_routes.py / analysis_routes.py
(que devuelven JSON, pensados para ser consumidos por JavaScript),
este blueprint devuelve HTML: renderiza las plantillas de templates/
usando Jinja2.

Aqui es donde fisicamente viven las paginas login.html, registro.html
y principal.html que pediste en la estructura de carpetas, dentro de
la capa "presentation" de la Clean Architecture.
"""

from flask import Blueprint, redirect, render_template, url_for

blueprint_vistas = Blueprint("vistas", __name__)


@blueprint_vistas.route("/")
def index():
    return redirect(url_for("vistas.login"))


@blueprint_vistas.route("/login")
def login():
    return render_template("login.html")


@blueprint_vistas.route("/registro")
def registro():
    return render_template("registro.html")


@blueprint_vistas.route("/principal")
def principal():
    # La proteccion real ocurre en el cliente (static/js/view/PrincipalView.js
    # redirige a /login si no hay un token JWT valido) y, sobre todo, en
    # cada endpoint de la API (@token_requerido), que es donde realmente
    # importa que la peticion este autenticada.
    return render_template("principal.html")