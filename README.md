# KanbanX

Aplicación web y API REST para la gestión de tableros Kanban, construida con **Django** y **Django REST Framework** sobre una base de datos **MySQL**.

Evaluación N.° 4 — Programación Backend: **seguridad, autenticación, permisos y documentación de APIs**. Sobre lo construido en las evaluaciones anteriores (modelo de datos, migraciones, API REST, CRUD web, `.env` y scripts SQL) se agregan login/logout con sesiones de Django, protección de vistas con `LoginRequiredMixin` y `PermissionRequiredMixin`, grupos con permisos, control de acceso en la API y documentación con Swagger y ReDoc (drf-yasg).

Las evidencias de funcionamiento están en [`evidencias_eva4.pdf`](evidencias_eva4.pdf) (Evaluación 4) y [`evidencias_eva3.pdf`](evidencias_eva3.pdf) (Evaluación 3).

## Modelo de datos

```
Usuario ──< Tablero >── miembros (M2M) ── Usuario
               │
               ├──< Columna ──< Tarea >── etiquetas (M2M) ── Etiqueta
               │                 │  └── asignado ── Usuario
               └──< Etiqueta     └──< Comentario ── autor ── Usuario
```

| Modelo | Descripción | Campos principales |
| --- | --- | --- |
| `Usuario` | Usuario del sistema. Extiende `AbstractUser` de Django, por lo que mantiene login, contraseñas y permisos | campos de `AbstractUser` (`username`, `email`, `first_name`, `last_name`…) + `telefono`, `fecha_nacimiento`, `biografia` |
| `Tablero` | Espacio de trabajo de un equipo | `nombre`, `descripcion`, `propietario` (FK Usuario), `miembros` (M2M Usuario), `archivado` |
| `Columna` | Etapa del flujo (Por hacer, En curso, Hecho…) | `tablero` (FK), `nombre`, `orden`, `limite_wip` |
| `Etiqueta` | Clasificación de tareas dentro de un tablero | `tablero` (FK), `nombre`, `color` |
| `Tarea` | Tarjeta de trabajo | `columna` (FK), `titulo`, `descripcion`, `prioridad`, `fecha_limite`, `orden`, `asignado` (FK Usuario), `etiquetas` (M2M) |
| `Comentario` | Comentario sobre una tarea | `tarea` (FK), `autor` (FK Usuario), `contenido` |

Django usa `Usuario` en lugar del `User` por defecto gracias a `AUTH_USER_MODEL = 'kanbanx.Usuario'` en `settings.py`, y en el admin se registra con `UserAdmin`, agregando los campos nuevos en la sección "Datos adicionales".

Todos los modelos (excepto `Usuario`) incluyen `created_at` y `updated_at`.
Prioridades válidas para `Tarea`: `BAJA`, `MEDIA`, `ALTA`, `URGENTE`.

## Estructura del proyecto

```
kanbanx/
├── kanbanx/                 # Aplicación
│   ├── fixtures/            # Datos iniciales (datos_iniciales.json)
│   ├── migrations/          # Migraciones del modelo
│   ├── templates/
│   │   ├── base.html            # Esqueleto común (fuentes, colores, botones)
│   │   ├── base_app.html        # Menú de navegación, mensajes y estilos del CRUD
│   │   ├── bienvenida.html      # Vista pública
│   │   ├── 403.html             # Acceso denegado (permisos insuficientes)
│   │   ├── 404.html
│   │   ├── registration/login.html
│   │   └── kanbanx/
│   │       ├── formulario.html          # Crear / editar (todas las entidades)
│   │       ├── confirmar_eliminar.html  # Confirmación de DeleteView
│   │       └── <entidad>/lista_*.html, detalle_*.html  (incluye grupos/)
│   ├── management/commands/
│   │   └── crear_grupos.py  # Crea los grupos Administradores, Editores y Lectores
│   ├── admin.py             # Registro del modelo en Django Admin
│   ├── forms.py             # ModelForm con widgets de cada entidad (+ FormularioGrupo)
│   ├── models.py            # Modelo de datos
│   ├── permisos.py          # Permisos de modelo para la API REST
│   ├── serializer.py        # Serializadores (ModelSerializer)
│   ├── tests.py             # Pruebas del CRUD web y de la API
│   ├── urls.py              # Rutas del CRUD web y de la API (DefaultRouter)
│   └── views.py             # Vista pública, ModelViewSet y CBV del CRUD
├── motor_django/            # Configuración de Django (settings.py, urls.py)
├── sql/                     # Scripts SQL de base de datos, usuario y permisos
├── .env                     # Variables de entorno reales (NO se sube a GitHub)
├── .env.example             # Plantilla de variables de entorno
├── evidencias_eva3.pdf      # Evidencias de la Evaluación 3
├── evidencias_eva4.pdf      # Evidencias de la Evaluación 4
├── manage.py
└── requirements.txt
```

## Instalación

1. **Crear y activar el ambiente virtual** (Windows / PowerShell):

    ```powershell
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip
    ```

2. **Instalar dependencias:**

    ```
    pip install -r requirements.txt
    ```

3. **Configurar la base de datos MySQL** ejecutando, en orden, los scripts de la carpeta `sql/` con un usuario administrador (por ejemplo `root`):

    | Script | Acción |
    | --- | --- |
    | `sql/01_crear_base_datos.sql` | Crea la base de datos `kanbanx` (utf8mb4) |
    | `sql/02_crear_usuario.sql` | Crea el usuario remoto `kanbanx` |
    | `sql/03_asignar_permisos.sql` | Concede privilegios sobre `kanbanx.*` (y sobre `test_kanbanx.*`, usada por `manage.py test`) y aplica `FLUSH PRIVILEGES` |

    > Antes de ejecutar `02_crear_usuario.sql`, reemplazar `'mi_password'` por la contraseña que se usará en el `.env`.

4. **Variables de entorno:** copiar `.env.example` como `.env` (junto a `manage.py`) y completar la `SECRET_KEY` y los datos de conexión. Ajustar `DB_HOST` y `DB_PASSWORD` según el servidor MySQL que se use.

    ```powershell
    Copy-Item .env.example .env
    ```

    | Variable | Uso |
    | --- | --- |
    | `SECRET_KEY` | Clave secreta de Django (firma sesiones y tokens CSRF) |
    | `DEBUG` | `False` en entrega/producción |
    | `ALLOWED_HOSTS` | Hosts permitidos, separados por coma |
    | `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | Conexión a MySQL |
    | `SESSION_COOKIE_AGE` | Duración de la sesión en segundos (por defecto 3600) |
    | `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` | `True` solo si el sitio se sirve por HTTPS |

    Para generar una `SECRET_KEY` nueva:

    ```
    python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
    ```

    `settings.py` lee estos valores con `config()` de `python-decouple`, por lo que no hay credenciales escritas en el código. El `.env` está en `.gitignore` y nunca se sube al repositorio; solo se versiona `.env.example`, con valores de ejemplo.

5. **Aplicar migraciones:**

    ```
    python manage.py migrate
    ```

    Si se modifica el modelo de datos, generar una nueva migración antes con `python manage.py makemigrations`.

6. **Crear el usuario administrador:**

    ```
    python manage.py createsuperuser
    ```

7. **Crear los grupos y sus permisos** (ver [Grupos y permisos](#grupos-y-permisos)):

    ```
    python manage.py crear_grupos
    ```

8. **Cargar los datos iniciales** desde `kanbanx/fixtures/datos_iniciales.json`: un tablero de ejemplo con las columnas *Por hacer*, *En curso* y *Hecho*, y las etiquetas *Bug*, *Mejora* y *Documentación*.

    ```
    python manage.py loaddata datos_iniciales
    ```

    > El tablero de ejemplo tiene como propietario al usuario con `id = 1`, por lo que este paso debe hacerse **después** de crear el superusuario en una base recién creada.

9. **Iniciar el servidor:**

    ```
    python manage.py runserver
    ```

    Abrir `http://127.0.0.1:8000/`, presionar **Iniciar sesión** y entrar con el superusuario creado en el paso 6. Desde **Grupos** (o desde `/admin/`) se pueden asignar usuarios a cada grupo.

    Las plantillas del CRUD tienen sus estilos dentro del HTML, por lo que se ven bien con cualquier valor de `DEBUG`. Con `DEBUG=False`, Django no sirve archivos estáticos, por lo que la interfaz web de la API (`/kanbanx/`) se ve sin estilos. Para verla con estilos en desarrollo, usar `python manage.py runserver --insecure` o `DEBUG=True` en el `.env`.

10. **Ejecutar las pruebas** (crean y eliminan la base `test_kanbanx`):

    ```
    python manage.py test kanbanx
    ```

## Autenticación, permisos y documentación (Evaluación 4)

### Login y logout (sesiones de Django)

| Ruta | Vista | Descripción |
| --- | --- | --- |
| `/login/` | `LoginView` (con `FormularioLogin`) | Valida usuario y contraseña, crea la sesión y redirige a `LOGIN_REDIRECT_URL` (`listado_tableros`) o a `?next=` |
| `/logout/` | `LogoutView` (solo `POST`, botón **Salir**) | Elimina la sesión y redirige a `LOGOUT_REDIRECT_URL` (`bienvenida`) |

La autenticación usa el sistema de sesiones de Django (`SessionMiddleware` + `AuthenticationMiddleware`): al iniciar sesión se crea un registro en la tabla `django_session` y el navegador recibe la cookie `sessionid`. Configuración en `settings.py`:

| Ajuste | Valor | Efecto |
| --- | --- | --- |
| `SESSION_ENGINE` | `django.contrib.sessions.backends.db` | La sesión se guarda en la base de datos |
| `SESSION_COOKIE_AGE` | `3600` (desde `.env`) | La sesión expira tras 1 hora |
| `SESSION_EXPIRE_AT_BROWSER_CLOSE` | `True` | La sesión termina al cerrar el navegador |
| `SESSION_COOKIE_HTTPONLY` | `True` | JavaScript no puede leer la cookie de sesión |
| `SESSION_COOKIE_SECURE` / `CSRF_COOKIE_SECURE` | desde `.env` | Cookies solo por HTTPS en producción |
| `LOGIN_URL` | `login` | Destino cuando una vista exige sesión |

Todos los formularios `POST` (incluido el logout) llevan `{% csrf_token %}`.

### Protección de vistas

Todas las CBV del CRUD heredan de `LoginRequiredMixin` **y** `PermissionRequiredMixin`, con el permiso de modelo que corresponde a la acción:

| Vista | `permission_required` |
| --- | --- |
| `Listado*`, `Detalle*` | `kanbanx.view_<modelo>` |
| `Crear*` | `kanbanx.add_<modelo>` |
| `Actualizar*` | `kanbanx.change_<modelo>` |
| `Eliminar*` | `kanbanx.delete_<modelo>` |
| CRUD de grupos | `auth.view_group`, `auth.add_group`, `auth.change_group`, `auth.delete_group` |

- **Sin sesión** → redirección a `/login/?next=<ruta>` (302).
- **Con sesión pero sin permiso** → `403 Forbidden` con la plantilla `403.html` ("Acceso denegado").
- En las plantillas, los botones **Agregar / Editar / Eliminar** y las opciones del menú solo se muestran si el usuario tiene el permiso (`{% if perms.kanbanx.add_tarea %}`), y el menú muestra los grupos del usuario conectado.
- La única vista pública es la bienvenida (`/`).

### Grupos y permisos

Django crea automáticamente los permisos `view_`, `add_`, `change_` y `delete_` de cada modelo. El comando `python manage.py crear_grupos` (`kanbanx/management/commands/crear_grupos.py`) crea o actualiza tres grupos:

| Grupo | Permisos | Puede |
| --- | --- | --- |
| **Administradores** | Los 24 permisos de `kanbanx` + los 4 de `auth.group` | Todo, incluida la administración de grupos y usuarios |
| **Editores** | `view`/`add`/`change` de tableros, columnas, etiquetas, tareas y comentarios; `delete` de tareas y comentarios; `view_usuario` | Trabajar en los tableros, pero no eliminar tableros, columnas ni etiquetas, ni gestionar usuarios o grupos |
| **Lectores** | `view` de tableros, columnas, etiquetas, tareas y comentarios | Solo consultar |

Los grupos se administran desde la aplicación en **Grupos** (`/kanbanx/grupos/listado_grupos`, `FormularioGrupo` con checkboxes de permisos y usuarios) o desde Django Admin (`/admin/auth/group/`). Un usuario recibe los permisos de todos sus grupos; un superusuario los tiene todos. Un usuario sin grupo puede iniciar sesión, pero recibe 403 en todas las vistas del CRUD.

### Seguridad en la API REST

En `REST_FRAMEWORK` (`settings.py`):

- `DEFAULT_AUTHENTICATION_CLASSES`: `SessionAuthentication` (la misma sesión del login web) y `BasicAuthentication`.
- `DEFAULT_PERMISSION_CLASSES`: `kanbanx.permisos.PermisosModeloConLectura`, que extiende `DjangoModelPermissions` para exigir también `view_<modelo>` en `GET`. Así la API respeta los mismos grupos que el CRUD web: sin sesión → 403; un Lector puede hacer `GET` pero recibe 403 en `POST`, `PUT`, `PATCH` y `DELETE`.

### Documentación de la API (drf-yasg)

| URL | Formato |
| --- | --- |
| `http://127.0.0.1:8000/swagger/` | Swagger UI: lista los endpoints y permite probarlos (**Django Login** usa la sesión) |
| `http://127.0.0.1:8000/redoc/` | ReDoc: documentación navegable de endpoints, parámetros y modelos |
| `http://127.0.0.1:8000/swagger.json` / `swagger.yaml` | Esquema OpenAPI 2.0 |

El esquema se genera con `get_schema_view` (`motor_django/urls.py`) a partir del router de `kanbanx/urls.py`; las descripciones de cada operación salen de los docstrings de los `ModelViewSet`. La documentación es pública, pero ejecutar un endpoint desde Swagger sigue exigiendo sesión y permisos.

### Credenciales y SECRET_KEY

- `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` y los datos de la base se leen del `.env` con `python-decouple`; no hay credenciales en el código.
- `.env` está en `.gitignore`; se entrega `.env.example` con valores de ejemplo.
- Los scripts SQL usan la contraseña de ejemplo `'mi_password'`, que se reemplaza al ejecutarlos.
- Las contraseñas de usuarios se guardan cifradas (PBKDF2) por `UserCreationForm` / `create_user`, y el serializador de `Usuario` no expone el campo `password`.

## CRUD web (Evaluación 3)

Todas las entidades del modelo de datos tienen un CRUD web completo con vistas basadas en clases nativas de Django. **No se omitió ninguna vista.**

| Entidad | ListView | DetailView | CreateView | UpdateView | DeleteView | Formulario (`forms.py`) |
| --- | --- | --- | --- | --- | --- | --- |
| Tablero | `ListadoTableros` | `DetalleTablero` | `CrearTablero` | `ActualizarTablero` | `EliminarTablero` | `FormularioTablero` |
| Columna | `ListadoColumnas` | `DetalleColumna` | `CrearColumna` | `ActualizarColumna` | `EliminarColumna` | `FormularioColumna` |
| Etiqueta | `ListadoEtiquetas` | `DetalleEtiqueta` | `CrearEtiqueta` | `ActualizarEtiqueta` | `EliminarEtiqueta` | `FormularioEtiqueta` |
| Tarea | `ListadoTareas` | `DetalleTarea` | `CrearTarea` | `ActualizarTarea` | `EliminarTarea` | `FormularioTarea` |
| Comentario | `ListadoComentarios` | `DetalleComentario` | `CrearComentario` | `ActualizarComentario` | `EliminarComentario` | `FormularioComentario` |
| Usuario | `ListadoUsuarios` | `DetalleUsuario` | `CrearUsuario` | `ActualizarUsuario` | `EliminarUsuario` | `FormularioCrearUsuario` / `FormularioUsuario` |
| Grupo | `ListadoGrupos` | `DetalleGrupo` | `CrearGrupo` | `ActualizarGrupo` | `EliminarGrupo` | `FormularioGrupo` |

### Rutas

Registradas en `kanbanx/urls.py`, bajo el prefijo `/kanbanx/` (`{entidad}` = `tablero`, `columna`, `etiqueta`, `tarea`, `comentario`, `usuario`, `grupo`; `{entidades}` = su plural):

| Vista | URL | `name` |
| --- | --- | --- |
| ListView | `/kanbanx/{entidades}/listado_{entidades}` | `listado_{entidades}` |
| CreateView | `/kanbanx/{entidades}/crear_{entidad}` | `crear_{entidad}` |
| DetailView | `/kanbanx/{entidades}/<pk>/detalle_{entidad}` | `detalle_{entidad}` |
| UpdateView | `/kanbanx/{entidades}/<pk>/editar_{entidad}` | `editar_{entidad}` |
| DeleteView | `/kanbanx/{entidades}/<pk>/eliminar_{entidad}` | `eliminar_{entidad}` |

Ejemplo: `http://127.0.0.1:8000/kanbanx/tareas/listado_tareas`, `http://127.0.0.1:8000/kanbanx/tareas/3/editar_tarea`.

Las rutas del CRUD se declaran **antes** que `include(enrutador.urls)` para que el router de la API no las confunda con `/recurso/{id}/`.

En `motor_django/urls.py` están además `/` (bienvenida), `/login/` (`LoginView`), `/logout/` (`LogoutView`), `/swagger/` y `/redoc/`.

### Vistas

- Todas las CBV del CRUD usan `LoginRequiredMixin` y `PermissionRequiredMixin` (ver [Protección de vistas](#protección-de-vistas)): la **única vista pública es la página de bienvenida**. Si se intenta entrar sin sesión, Django redirige a `/login/?next=...`.
- `CreateView` y `UpdateView` usan `form_class` (el formulario de `forms.py`) y comparten la plantilla `kanbanx/formulario.html`, que recibe el título y la URL de retorno con `extra_context`.
- `DeleteView` muestra primero `kanbanx/confirmar_eliminar.html` (GET) y solo elimina al confirmar (POST).
- Después de crear, editar o eliminar se redirige al listado (`success_url = reverse_lazy(...)`) y se muestra un mensaje con `SuccessMessageMixin`.
- Al crear un tablero o un comentario, el usuario conectado aparece como propietario/autor por defecto (`get_initial`).

### Formularios (`kanbanx/forms.py`)

Todos los formularios están en `forms.py` (ninguno en `views.py`), heredan de `ModelForm`, declaran explícitamente `fields` y personalizan cada control con `widgets` y atributos HTML (`class`, `placeholder`, `rows`, `min`, `type`, `size`…):

| Widget | Se usa en |
| --- | --- |
| `TextInput` | nombres, títulos, teléfono, color (`type="color"`) |
| `Textarea` (`rows`) | descripciones, biografía, contenido del comentario |
| `NumberInput` (`min`) | orden, límite WIP |
| `DateInput` (`type="date"`) | fecha límite, fecha de nacimiento |
| `EmailInput` | email del usuario |
| `PasswordInput` | contraseñas al crear usuario y en el login |
| `Select` / `SelectMultiple` | claves foráneas, prioridad, miembros |
| `CheckboxInput` / `CheckboxSelectMultiple` | archivado, usuario activo, etiquetas de la tarea |

`FormularioCrearUsuario` hereda de `UserCreationForm` (que es un `ModelForm`) para guardar la contraseña cifrada; `FormularioUsuario` edita al usuario sin tocar la contraseña. `FormularioLogin` personaliza los controles del login.

### Navegación

- La página de bienvenida tiene el botón **Iniciar sesión** (o **Ir a mis tableros** si ya hay sesión) y **Crear tu primer tablero**.
- Dentro de la aplicación, `base_app.html` muestra un menú superior con Tableros, Columnas, Tareas, Etiquetas, Comentarios, Usuarios, Grupos, API REST, Swagger y ReDoc (cada sección solo si el usuario tiene permiso de verla), marca la sección activa y tiene el botón **Salir**.
- Cada listado tiene **+ Agregar** y, por fila, **Ver / Editar / Eliminar**. Cada detalle tiene **Volver / Editar / Eliminar** y enlaces a los registros relacionados (por ejemplo, tablero → columna → tarea → comentario).
- Formularios y confirmaciones tienen **Cancelar** y **← Volver al listado**.

## Evidencias

[`evidencias_eva4.pdf`](evidencias_eva4.pdf) incluye login exitoso, logout exitoso, acceso a recursos protegidos, acceso denegado por permisos insuficientes (web y API), administración de grupos y permisos, Swagger y ReDoc. Cada captura muestra la URL visitada y el registro del servidor (`runserver`) con el método, la ruta y el código de respuesta (200, 302, 403).

[`evidencias_eva3.pdf`](evidencias_eva3.pdf) incluye la vista pública, la navegación, ListView, DetailView, CreateView, UpdateView y DeleteView. Cada captura muestra la URL visitada y las líneas del terminal de `runserver` con el método HTTP, la ruta y el código de respuesta (200, 302).

## Endpoints de la API

URL base de la API: `http://127.0.0.1:8000/kanbanx/`

| Recurso | Lista / Crear | Detalle / Editar / Eliminar |
| --- | --- | --- |
| Usuarios | `/kanbanx/usuarios/` | `/kanbanx/usuarios/{id}/` |
| Tableros | `/kanbanx/tableros/` | `/kanbanx/tableros/{id}/` |
| Columnas | `/kanbanx/columnas/` | `/kanbanx/columnas/{id}/` |
| Etiquetas | `/kanbanx/etiquetas/` | `/kanbanx/etiquetas/{id}/` |
| Tareas | `/kanbanx/tareas/` | `/kanbanx/tareas/{id}/` |
| Comentarios | `/kanbanx/comentarios/` | `/kanbanx/comentarios/{id}/` |

Todos los endpoints requieren sesión iniciada (o autenticación Basic) y el permiso de modelo correspondiente (ver [Seguridad en la API REST](#seguridad-en-la-api-rest)). La documentación interactiva está en `/swagger/` y `/redoc/`.

Cada recurso usa un `ModelViewSet`, que expone:

| Método | Ruta | Acción |
| --- | --- | --- |
| `GET` | `/recurso/` | Listar registros |
| `POST` | `/recurso/` | Crear registro |
| `GET` | `/recurso/{id}/` | Obtener un registro |
| `PUT` | `/recurso/{id}/` | Reemplazar un registro completo |
| `PATCH` | `/recurso/{id}/` | Modificar campos de un registro |
| `DELETE` | `/recurso/{id}/` | Eliminar un registro |

> El serializador de `Usuario` no incluye el campo `password`, para no exponer el hash de la contraseña. Las contraseñas se asignan con `createsuperuser` o desde Django Admin.

Otras rutas:

- `http://127.0.0.1:8000/` — página de bienvenida (pública).
- `http://127.0.0.1:8000/login/` y `/logout/` — inicio y cierre de sesión.
- `http://127.0.0.1:8000/admin/` — Django Admin (CRUD de todos los modelos, usuarios y grupos).
- `http://127.0.0.1:8000/swagger/` y `/redoc/` — documentación de la API.
- Una vista sin permiso suficiente muestra la página `403.html`.
- Cualquier ruta inexistente muestra la página `404.html` (requiere `DEBUG=False`).

## Plantillas

Las vistas HTML heredan de `kanbanx/templates/base.html`, que contiene el esqueleto común (`<head>`, fuentes, colores, reset y estilos de botones) y define tres bloques:

| Bloque | Uso |
| --- | --- |
| `{% block titulo %}` | Título de la pestaña |
| `{% block estilos %}` | Estilos propios de cada página (se cargan después de los globales, por lo que pueden sobrescribirlos) |
| `{% block contenido %}` | Contenido del `<body>` |

`bienvenida.html`, `403.html`, `404.html` y `registration/login.html` extienden la base con `{% extends "base.html" %}` y rellenan esos bloques.

Las pantallas del CRUD extienden `base_app.html`, que a su vez extiende `base.html` y agrega el menú de navegación, los mensajes de confirmación y los estilos de tablas y formularios. Sus páginas rellenan `{% block contenido_app %}` (y opcionalmente `{% block estilos_app %}`).

### Formato de fechas

Configurado globalmente en `REST_FRAMEWORK` (`settings.py`):

- Fechas (`fecha_limite`): salida `dd-mm-aaaa`; entrada `dd-mm-aaaa` o ISO 8601 (`aaaa-mm-dd`).
- Fecha y hora (`created_at`, `updated_at`): salida `aaaa-mm-dd hh:mm:ss`.

### Ejemplo: crear una tarea

```
POST /kanbanx/tareas/
Content-Type: application/json

{
    "columna": 1,
    "titulo": "Integrar login con Google",
    "descripcion": "Usar OAuth 2.0",
    "prioridad": "ALTA",
    "fecha_limite": "31-12-2026",
    "asignado": 1,
    "etiquetas": [1]
}
```

## Mantener dependencias

Cada vez que se instale una librería nueva, actualizar el archivo de requerimientos:

```
pip freeze > requirements.txt
```
