/* =====================================================================
   model/ApiClient.js
   =====================================================================
   CAPA: MODEL (la "M" de MVVM)
   --------------------------------
   Esta es la pieza mas basica del Modelo: sabe COMO hablar por HTTP
   con el backend Flask, pero no sabe nada de pantallas, botones ni
   formularios (eso es responsabilidad de la capa View). Tampoco
   decide reglas de negocio (eso vive en la capa ViewModel).

   Todas las demas piezas del Modelo (AuthModel.js, AnalisisModel.js)
   usan esta clase para no repetir codigo de fetch/headers/errores.
   ===================================================================== */

const ApiClient = {
  // Como Flask sirve esta misma pagina (templates + API en el mismo
  // origen), las rutas son relativas. Si en el futuro el backend se
  // despliega en otro dominio, basta cambiar este valor.
  BASE_URL: "",

  /**
   * Realiza una peticion HTTP generica con JSON.
   * @param {string} ruta - ej: "/api/auth/login"
   * @param {object} opciones - { metodo, cuerpo, autenticado }
   */
  async solicitarJSON(ruta, { metodo = "GET", cuerpo = null, autenticado = false } = {}) {
    const encabezados = { "Content-Type": "application/json" };
    if (autenticado) {
      const token = AuthModel.obtenerToken();
      if (token) encabezados["Authorization"] = `Bearer ${token}`;
    }

    const respuesta = await fetch(this.BASE_URL + ruta, {
      method: metodo,
      headers: encabezados,
      body: cuerpo ? JSON.stringify(cuerpo) : null,
    });

    const datos = await respuesta.json().catch(() => ({}));
    if (!respuesta.ok) {
      throw new Error(datos.error || `Error ${respuesta.status}`);
    }
    return datos;
  },

  /**
   * Sube un archivo (multipart/form-data), usado para enviar la
   * imagen citologica al endpoint /api/analizar. Aqui NO se pone
   * "Content-Type" manualmente: el navegador lo arma solo con el
   * boundary correcto para multipart.
   */
  async subirArchivo(ruta, campoArchivo, archivo, { autenticado = true } = {}) {
    const formulario = new FormData();
    formulario.append(campoArchivo, archivo);

    const encabezados = {};
    if (autenticado) {
      const token = AuthModel.obtenerToken();
      if (token) encabezados["Authorization"] = `Bearer ${token}`;
    }

    const respuesta = await fetch(this.BASE_URL + ruta, {
      method: "POST",
      headers: encabezados,
      body: formulario,
    });

    const datos = await respuesta.json().catch(() => ({}));
    if (!respuesta.ok) {
      throw new Error(datos.error || `Error ${respuesta.status}`);
    }
    return datos;
  },
};