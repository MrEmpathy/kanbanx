from django.urls import path, include
from rest_framework import routers
from kanbanx import views

enrutador = routers.DefaultRouter()

enrutador.register(r'usuarios', views.UsuarioViewSet)
enrutador.register(r'tableros', views.TableroViewSet)
enrutador.register(r'columnas', views.ColumnaViewSet)
enrutador.register(r'etiquetas', views.EtiquetaViewSet)
enrutador.register(r'tareas', views.TareaViewSet)
enrutador.register(r'comentarios', views.ComentarioViewSet)

# Las rutas del CRUD web se declaran antes que las de la API para que
# el router no las interprete como /recurso/{id}/.
urlpatterns = [
    # Usuarios
    path('usuarios/listado_usuarios', views.ListadoUsuarios.as_view(), name='listado_usuarios'),
    path('usuarios/crear_usuario', views.CrearUsuario.as_view(), name='crear_usuario'),
    path('usuarios/<int:pk>/detalle_usuario', views.DetalleUsuario.as_view(), name='detalle_usuario'),
    path('usuarios/<int:pk>/editar_usuario', views.ActualizarUsuario.as_view(), name='editar_usuario'),
    path('usuarios/<int:pk>/eliminar_usuario', views.EliminarUsuario.as_view(), name='eliminar_usuario'),

    # Tableros
    path('tableros/listado_tableros', views.ListadoTableros.as_view(), name='listado_tableros'),
    path('tableros/crear_tablero', views.CrearTablero.as_view(), name='crear_tablero'),
    path('tableros/<int:pk>/detalle_tablero', views.DetalleTablero.as_view(), name='detalle_tablero'),
    path('tableros/<int:pk>/editar_tablero', views.ActualizarTablero.as_view(), name='editar_tablero'),
    path('tableros/<int:pk>/eliminar_tablero', views.EliminarTablero.as_view(), name='eliminar_tablero'),

    # Columnas
    path('columnas/listado_columnas', views.ListadoColumnas.as_view(), name='listado_columnas'),
    path('columnas/crear_columna', views.CrearColumna.as_view(), name='crear_columna'),
    path('columnas/<int:pk>/detalle_columna', views.DetalleColumna.as_view(), name='detalle_columna'),
    path('columnas/<int:pk>/editar_columna', views.ActualizarColumna.as_view(), name='editar_columna'),
    path('columnas/<int:pk>/eliminar_columna', views.EliminarColumna.as_view(), name='eliminar_columna'),

    # Etiquetas
    path('etiquetas/listado_etiquetas', views.ListadoEtiquetas.as_view(), name='listado_etiquetas'),
    path('etiquetas/crear_etiqueta', views.CrearEtiqueta.as_view(), name='crear_etiqueta'),
    path('etiquetas/<int:pk>/detalle_etiqueta', views.DetalleEtiqueta.as_view(), name='detalle_etiqueta'),
    path('etiquetas/<int:pk>/editar_etiqueta', views.ActualizarEtiqueta.as_view(), name='editar_etiqueta'),
    path('etiquetas/<int:pk>/eliminar_etiqueta', views.EliminarEtiqueta.as_view(), name='eliminar_etiqueta'),

    # Tareas
    path('tareas/listado_tareas', views.ListadoTareas.as_view(), name='listado_tareas'),
    path('tareas/crear_tarea', views.CrearTarea.as_view(), name='crear_tarea'),
    path('tareas/<int:pk>/detalle_tarea', views.DetalleTarea.as_view(), name='detalle_tarea'),
    path('tareas/<int:pk>/editar_tarea', views.ActualizarTarea.as_view(), name='editar_tarea'),
    path('tareas/<int:pk>/eliminar_tarea', views.EliminarTarea.as_view(), name='eliminar_tarea'),

    # Comentarios
    path('comentarios/listado_comentarios', views.ListadoComentarios.as_view(), name='listado_comentarios'),
    path('comentarios/crear_comentario', views.CrearComentario.as_view(), name='crear_comentario'),
    path('comentarios/<int:pk>/detalle_comentario', views.DetalleComentario.as_view(), name='detalle_comentario'),
    path('comentarios/<int:pk>/editar_comentario', views.ActualizarComentario.as_view(), name='editar_comentario'),
    path('comentarios/<int:pk>/eliminar_comentario', views.EliminarComentario.as_view(), name='eliminar_comentario'),

    # Grupos y permisos
    path('grupos/listado_grupos', views.ListadoGrupos.as_view(), name='listado_grupos'),
    path('grupos/crear_grupo', views.CrearGrupo.as_view(), name='crear_grupo'),
    path('grupos/<int:pk>/detalle_grupo', views.DetalleGrupo.as_view(), name='detalle_grupo'),
    path('grupos/<int:pk>/editar_grupo', views.ActualizarGrupo.as_view(), name='editar_grupo'),
    path('grupos/<int:pk>/eliminar_grupo', views.EliminarGrupo.as_view(), name='eliminar_grupo'),

    # API REST
    path('', include(enrutador.urls)),
]
