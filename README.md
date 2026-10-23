# KanbanX

API REST para la gestión de tableros Kanban, construida con **Django** y **Django REST Framework** sobre una base de datos **MySQL**.

Evaluación N.° 2 — Programación Backend.

## Modelo de datos

```
User (Django) ──< Tablero >── miembros (M2M) ── User
                    │
                    ├──< Columna ──< Tarea >── etiquetas (M2M) ── Etiqueta
                    │                 │  └── asignado ── User
                    └──< Etiqueta     └──< Comentario ── autor ── User
```

| Modelo | Descripción | Campos principales |
| --- | --- | --- |
| `Tablero` | Espacio de trabajo de un equipo | `nombre`, `descripcion`, `propietario` (FK User), `miembros` (M2M User), `archivado` |
| `Columna` | Etapa del flujo (Por hacer, En curso, Hecho…) | `tablero` (FK), `nombre`, `orden`, `limite_wip` |
| `Etiqueta` | Clasificación de tareas dentro de un tablero | `tablero` (FK), `nombre`, `color` |
| `Tarea` | Tarjeta de trabajo | `columna` (FK), `titulo`, `descripcion`, `prioridad`, `fecha_limite`, `orden`, `asignado` (FK User), `etiquetas` (M2M) |
| `Comentario` | Comentario sobre una tarea | `tarea` (FK), `autor` (FK User), `contenido` |

Todos los modelos incluyen `created_at` y `updated_at`.
Prioridades válidas para `Tarea`: `BAJA`, `MEDIA`, `ALTA`, `URGENTE`.

## Estructura del proyecto

```
kanbanx/
├── kanbanx/                 # Aplicación
│   ├── migrations/          # Migraciones del modelo
│   ├── templates/           # bienvenida.html, 404.html
│   ├── admin.py             # Registro del modelo en Django Admin
│   ├── models.py            # Modelo de datos
│   ├── serializer.py        # Serializadores (ModelSerializer)
│   ├── urls.py              # Rutas de la API (DefaultRouter)
│   └── views.py             # ModelViewSet de cada modelo
├── motor_django/            # Configuración de Django (settings.py, urls.py)
├── sql/                     # Scripts SQL de base de datos, usuario y permisos
├── .env.example             # Plantilla de variables de entorno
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

4. **Variables de entorno:** copiar `.env.example` a `.env` (junto a `manage.py`) y completar los valores:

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

7. **Iniciar el servidor:**

    ```
    python manage.py runserver
    ```

    Con `DEBUG=False`, Django no sirve archivos estáticos, por lo que la interfaz web de la API se ve sin estilos. Para verla con estilos en desarrollo, usar `python manage.py runserver --insecure` o `DEBUG=True` en el `.env`.

## Endpoints

URL base de la API: `http://127.0.0.1:8000/kanbanx/`

| Recurso | Lista / Crear | Detalle / Editar / Eliminar |
| --- | --- | --- |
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

Otras rutas:

- `http://127.0.0.1:8000/` — página de bienvenida.
- `http://127.0.0.1:8000/admin/` — Django Admin (CRUD de todos los modelos).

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
