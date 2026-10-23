# KanbanX

API REST para la gestión de tableros Kanban, construida con **Django** y **Django REST Framework** sobre una base de datos **MySQL**.

Evaluación N.° 2 — Programación Backend.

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
│   ├── templates/           # base.html, bienvenida.html, 404.html
│   ├── admin.py             # Registro del modelo en Django Admin
│   ├── models.py            # Modelo de datos
│   ├── serializer.py        # Serializadores (ModelSerializer)
│   ├── urls.py              # Rutas de la API (DefaultRouter)
│   └── views.py             # ModelViewSet de cada modelo
├── motor_django/            # Configuración de Django (settings.py, urls.py)
├── sql/                     # Scripts SQL de base de datos, usuario y permisos
├── .env                     # Variables de entorno (SECRET_KEY y conexión a la DB)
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
    | `sql/03_asignar_permisos.sql` | Concede privilegios sobre `kanbanx.*` y aplica `FLUSH PRIVILEGES` |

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

    Con `DEBUG=False`, Django no sirve archivos estáticos, por lo que la interfaz web de la API se ve sin estilos. Para verla con estilos en desarrollo, usar `python manage.py runserver --insecure` o `DEBUG=True` en el `.env`.

## Endpoints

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

- `http://127.0.0.1:8000/` — página de bienvenida.
- `http://127.0.0.1:8000/admin/` — Django Admin (CRUD de todos los modelos).
- Cualquier ruta inexistente muestra la página `404.html` (requiere `DEBUG=False`).

## Plantillas

Las vistas HTML heredan de `kanbanx/templates/base.html`, que contiene el esqueleto común (`<head>`, fuentes, colores, reset y estilos de botones) y define tres bloques:

| Bloque | Uso |
| --- | --- |
| `{% block titulo %}` | Título de la pestaña |
| `{% block estilos %}` | Estilos propios de cada página (se cargan después de los globales, por lo que pueden sobrescribirlos) |
| `{% block contenido %}` | Contenido del `<body>` |

`bienvenida.html` y `404.html` extienden la base con `{% extends "base.html" %}` y rellenan esos bloques.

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
