# KanbanX

Aplicación web y API REST para la gestión de tableros Kanban, construida con **Django** y **Django REST Framework** sobre una base de datos **MySQL**.

Evaluación N.° 3 — Programación Backend: CRUD manual con vistas basadas en clases (CBV) y navegación dentro de la aplicación, sobre lo construido en las evaluaciones anteriores (modelo de datos, migraciones, API REST, `.env` y scripts SQL).

Las evidencias de funcionamiento están en [`evidencias_eva3.pdf`](evidencias_eva3.pdf).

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
│   │   ├── 404.html
│   │   ├── registration/login.html
│   │   └── kanbanx/
│   │       ├── formulario.html          # Crear / editar (todas las entidades)
│   │       ├── confirmar_eliminar.html  # Confirmación de DeleteView
│   │       └── <entidad>/lista_*.html, detalle_*.html
│   ├── admin.py             # Registro del modelo en Django Admin
│   ├── forms.py             # ModelForm con widgets de cada entidad
│   ├── models.py            # Modelo de datos
│   ├── serializer.py        # Serializadores (ModelSerializer)
│   ├── tests.py             # Pruebas del CRUD web y de la API
│   ├── urls.py              # Rutas del CRUD web y de la API (DefaultRouter)
│   └── views.py             # Vista pública, ModelViewSet y CBV del CRUD
├── motor_django/            # Configuración de Django (settings.py, urls.py)
├── sql/                     # Scripts SQL de base de datos, usuario y permisos
├── .env                     # Variables de entorno (SECRET_KEY y conexión a la DB)
├── evidencias_eva3.pdf      # Evidencias de la Evaluación 3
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

4. **Variables de entorno:** el archivo `.env` (junto a `manage.py`) contiene la `SECRET_KEY` y los datos de conexión. Ajustar `DB_HOST` y `DB_PASSWORD` según el servidor MySQL que se use. Variables que debe tener:

    ```
    SECRET_KEY='cadena_de_caracteres_django_secret_key'
    DEBUG=False
    ALLOWED_HOSTS=127.0.0.1,localhost

    DB_NAME=kanbanx
    DB_USER=kanbanx
    DB_PASSWORD=mi_password
    DB_HOST=localhost
    DB_PORT=3306
    ```

    Para generar una `SECRET_KEY` nueva:

    ```
    python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
    ```

    `settings.py` lee estos valores con `config()` de `python-decouple`, por lo que no hay credenciales escritas en el código.

5. **Aplicar migraciones:**

    ```
    python manage.py migrate
    ```

    Si se modifica el modelo de datos, generar una nueva migración antes con `python manage.py makemigrations`.

6. **Crear el usuario administrador:**

    ```
    python manage.py createsuperuser
    ```

7. **Cargar los datos iniciales** desde `kanbanx/fixtures/datos_iniciales.json`: un tablero de ejemplo con las columnas *Por hacer*, *En curso* y *Hecho*, y las etiquetas *Bug*, *Mejora* y *Documentación*.

    ```
    python manage.py loaddata datos_iniciales
    ```

    > El tablero de ejemplo tiene como propietario al usuario con `id = 1`, por lo que este paso debe hacerse **después** de crear el superusuario en una base recién creada.

8. **Iniciar el servidor:**

    ```
    python manage.py runserver
    ```

    Abrir `http://127.0.0.1:8000/`, presionar **Iniciar sesión** y entrar con el superusuario creado en el paso 6.

    Las plantillas del CRUD tienen sus estilos dentro del HTML, por lo que se ven bien con cualquier valor de `DEBUG`. Con `DEBUG=False`, Django no sirve archivos estáticos, por lo que la interfaz web de la API (`/kanbanx/`) se ve sin estilos. Para verla con estilos en desarrollo, usar `python manage.py runserver --insecure` o `DEBUG=True` en el `.env`.

9. **Ejecutar las pruebas** (crean y eliminan la base `test_kanbanx`):

    ```
    python manage.py test kanbanx
    ```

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

### Rutas

Registradas en `kanbanx/urls.py`, bajo el prefijo `/kanbanx/` (`{entidad}` = `tablero`, `columna`, `etiqueta`, `tarea`, `comentario`, `usuario`; `{entidades}` = su plural):

| Vista | URL | `name` |
| --- | --- | --- |
| ListView | `/kanbanx/{entidades}/listado_{entidades}` | `listado_{entidades}` |
| CreateView | `/kanbanx/{entidades}/crear_{entidad}` | `crear_{entidad}` |
| DetailView | `/kanbanx/{entidades}/<pk>/detalle_{entidad}` | `detalle_{entidad}` |
| UpdateView | `/kanbanx/{entidades}/<pk>/editar_{entidad}` | `editar_{entidad}` |
| DeleteView | `/kanbanx/{entidades}/<pk>/eliminar_{entidad}` | `eliminar_{entidad}` |

Ejemplo: `http://127.0.0.1:8000/kanbanx/tareas/listado_tareas`, `http://127.0.0.1:8000/kanbanx/tareas/3/editar_tarea`.

Las rutas del CRUD se declaran **antes** que `include(enrutador.urls)` para que el router de la API no las confunda con `/recurso/{id}/`.

En `motor_django/urls.py` están además `/` (bienvenida), `/login/` (`LoginView`) y `/logout/` (`LogoutView`).

### Vistas

- Todas las CBV del CRUD usan `LoginRequiredMixin`: la **única vista pública es la página de bienvenida**. Si se intenta entrar sin sesión, Django redirige a `/login/?next=...`.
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
- Dentro de la aplicación, `base_app.html` muestra un menú superior con Tableros, Columnas, Tareas, Etiquetas, Comentarios, Usuarios y API REST, marca la sección activa y tiene el botón **Salir**.
- Cada listado tiene **+ Agregar** y, por fila, **Ver / Editar / Eliminar**. Cada detalle tiene **Volver / Editar / Eliminar** y enlaces a los registros relacionados (por ejemplo, tablero → columna → tarea → comentario).
- Formularios y confirmaciones tienen **Cancelar** y **← Volver al listado**.

## Evidencias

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
- `http://127.0.0.1:8000/admin/` — Django Admin (CRUD de todos los modelos).
- Cualquier ruta inexistente muestra la página `404.html` (requiere `DEBUG=False`).

## Plantillas

Las vistas HTML heredan de `kanbanx/templates/base.html`, que contiene el esqueleto común (`<head>`, fuentes, colores, reset y estilos de botones) y define tres bloques:

| Bloque | Uso |
| --- | --- |
| `{% block titulo %}` | Título de la pestaña |
| `{% block estilos %}` | Estilos propios de cada página (se cargan después de los globales, por lo que pueden sobrescribirlos) |
| `{% block contenido %}` | Contenido del `<body>` |

`bienvenida.html`, `404.html` y `registration/login.html` extienden la base con `{% extends "base.html" %}` y rellenan esos bloques.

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
