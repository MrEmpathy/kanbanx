from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.models import Group
from django.db.models import Prefetch
from django.contrib.messages.views import SuccessMessageMixin
from django.views.generic import ListView, CreateView, UpdateView, DetailView, DeleteView
from django.urls import reverse_lazy
from rest_framework import viewsets

from . import models
from . import serializer
from . import forms as fo


# =========================
# VISTA PÚBLICA
# =========================

def bienvenida(request):
    return render(request, 'bienvenida.html')


# =========================
# API REST (ViewSets)
# Autenticación por sesión (o Basic) y permisos de modelo definidos en
# REST_FRAMEWORK['DEFAULT_PERMISSION_CLASSES'] (kanbanx/permisos.py).
# Los docstrings se muestran en Swagger y ReDoc.
# =========================

class UsuarioViewSet(viewsets.ModelViewSet):
    """
    Usuarios del sistema (sin contraseña). Requiere permisos kanbanx.*_usuario.

    list: Lista los registros.
    create: Crea un registro.
    retrieve: Obtiene un registro por id.
    update: Reemplaza un registro completo.
    partial_update: Modifica algunos campos de un registro.
    destroy: Elimina un registro.
    """
    queryset = models.Usuario.objects.all()
    serializer_class = serializer.UsuarioSerializer


class TableroViewSet(viewsets.ModelViewSet):
    """
    Tableros Kanban: espacio de trabajo con propietario y miembros. Requiere permisos kanbanx.*_tablero.

    list: Lista los registros.
    create: Crea un registro.
    retrieve: Obtiene un registro por id.
    update: Reemplaza un registro completo.
    partial_update: Modifica algunos campos de un registro.
    destroy: Elimina un registro.
    """
    queryset = models.Tablero.objects.all()
    serializer_class = serializer.TableroSerializer


class ColumnaViewSet(viewsets.ModelViewSet):
    """
    Columnas (etapas del flujo) de un tablero. Requiere permisos kanbanx.*_columna.

    list: Lista los registros.
    create: Crea un registro.
    retrieve: Obtiene un registro por id.
    update: Reemplaza un registro completo.
    partial_update: Modifica algunos campos de un registro.
    destroy: Elimina un registro.
    """
    queryset = models.Columna.objects.all()
    serializer_class = serializer.ColumnaSerializer


class EtiquetaViewSet(viewsets.ModelViewSet):
    """
    Etiquetas para clasificar tareas de un tablero. Requiere permisos kanbanx.*_etiqueta.

    list: Lista los registros.
    create: Crea un registro.
    retrieve: Obtiene un registro por id.
    update: Reemplaza un registro completo.
    partial_update: Modifica algunos campos de un registro.
    destroy: Elimina un registro.
    """
    queryset = models.Etiqueta.objects.all()
    serializer_class = serializer.EtiquetaSerializer


class TareaViewSet(viewsets.ModelViewSet):
    """
    Tareas (tarjetas) ubicadas en una columna. Requiere permisos kanbanx.*_tarea.

    list: Lista los registros.
    create: Crea un registro.
    retrieve: Obtiene un registro por id.
    update: Reemplaza un registro completo.
    partial_update: Modifica algunos campos de un registro.
    destroy: Elimina un registro.
    """
    queryset = models.Tarea.objects.all()
    serializer_class = serializer.TareaSerializer


class ComentarioViewSet(viewsets.ModelViewSet):
    """
    Comentarios sobre una tarea. Requiere permisos kanbanx.*_comentario.

    list: Lista los registros.
    create: Crea un registro.
    retrieve: Obtiene un registro por id.
    update: Reemplaza un registro completo.
    partial_update: Modifica algunos campos de un registro.
    destroy: Elimina un registro.
    """
    queryset = models.Comentario.objects.all()
    serializer_class = serializer.ComentarioSerializer


# =========================
# CRUD WEB (CBV)
# Todas requieren sesión iniciada (LoginRequiredMixin) y el permiso del
# modelo correspondiente (PermissionRequiredMixin):
#   Listado/Detalle -> view_  | Crear -> add_ | Actualizar -> change_ | Eliminar -> delete_
# Sin sesión se redirige al login; con sesión pero sin permiso se responde
# 403 (plantilla 403.html).
# Crear y editar comparten la plantilla formulario.html;
# eliminar usa confirmar_eliminar.html.
# =========================

FORMULARIO = 'kanbanx/formulario.html'
CONFIRMAR_ELIMINAR = 'kanbanx/confirmar_eliminar.html'


# ---------- USUARIOS ----------

class ListadoUsuarios(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'kanbanx.view_usuario'
    model = models.Usuario
    template_name = 'kanbanx/usuarios/lista_usuarios.html'
    ordering = ['username']


class DetalleUsuario(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    permission_required = 'kanbanx.view_usuario'
    model = models.Usuario
    template_name = 'kanbanx/usuarios/detalle_usuario.html'
    context_object_name = 'usuario'


class CrearUsuario(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    permission_required = 'kanbanx.add_usuario'
    form_class = fo.FormularioCrearUsuario
    model = models.Usuario
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_usuarios')
    success_message = 'Usuario "%(username)s" creado correctamente.'
    extra_context = {'titulo': 'Agregar Usuario', 'url_volver': 'listado_usuarios'}


class ActualizarUsuario(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    permission_required = 'kanbanx.change_usuario'
    form_class = fo.FormularioUsuario
    model = models.Usuario
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_usuarios')
    success_message = 'Usuario "%(username)s" actualizado correctamente.'
    extra_context = {'titulo': 'Editar Usuario', 'url_volver': 'listado_usuarios'}


class EliminarUsuario(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, DeleteView):
    permission_required = 'kanbanx.delete_usuario'
    model = models.Usuario
    template_name = CONFIRMAR_ELIMINAR
    success_url = reverse_lazy('listado_usuarios')
    success_message = 'Usuario eliminado correctamente.'
    extra_context = {'titulo': 'Eliminar Usuario', 'url_volver': 'listado_usuarios'}


# ---------- TABLEROS ----------

class ListadoTableros(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'kanbanx.view_tablero'
    model = models.Tablero
    template_name = 'kanbanx/tableros/lista_tableros.html'

    def get_queryset(self):
        return super().get_queryset().select_related('propietario').prefetch_related('miembros')


class DetalleTablero(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    permission_required = 'kanbanx.view_tablero'
    model = models.Tablero
    template_name = 'kanbanx/tableros/detalle_tablero.html'
    context_object_name = 'tablero'


class CrearTablero(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    permission_required = 'kanbanx.add_tablero'
    form_class = fo.FormularioTablero
    model = models.Tablero
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_tableros')
    success_message = 'Tablero "%(nombre)s" creado correctamente.'
    extra_context = {'titulo': 'Agregar Tablero', 'url_volver': 'listado_tableros'}

    def get_initial(self):
        # El usuario conectado aparece como propietario por defecto
        return {'propietario': self.request.user}


class ActualizarTablero(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    permission_required = 'kanbanx.change_tablero'
    form_class = fo.FormularioTablero
    model = models.Tablero
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_tableros')
    success_message = 'Tablero "%(nombre)s" actualizado correctamente.'
    extra_context = {'titulo': 'Editar Tablero', 'url_volver': 'listado_tableros'}


class EliminarTablero(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, DeleteView):
    permission_required = 'kanbanx.delete_tablero'
    model = models.Tablero
    template_name = CONFIRMAR_ELIMINAR
    success_url = reverse_lazy('listado_tableros')
    success_message = 'Tablero eliminado correctamente.'
    extra_context = {
        'titulo': 'Eliminar Tablero',
        'url_volver': 'listado_tableros',
        'advertencia': 'Se eliminarán también sus columnas, etiquetas, tareas y comentarios.'
    }


# ---------- COLUMNAS ----------

class ListadoColumnas(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'kanbanx.view_columna'
    model = models.Columna
    template_name = 'kanbanx/columnas/lista_columnas.html'

    def get_queryset(self):
        return super().get_queryset().select_related('tablero')


class DetalleColumna(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    permission_required = 'kanbanx.view_columna'
    model = models.Columna
    template_name = 'kanbanx/columnas/detalle_columna.html'
    context_object_name = 'columna'


class CrearColumna(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    permission_required = 'kanbanx.add_columna'
    form_class = fo.FormularioColumna
    model = models.Columna
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_columnas')
    success_message = 'Columna "%(nombre)s" creada correctamente.'
    extra_context = {'titulo': 'Agregar Columna', 'url_volver': 'listado_columnas'}


class ActualizarColumna(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    permission_required = 'kanbanx.change_columna'
    form_class = fo.FormularioColumna
    model = models.Columna
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_columnas')
    success_message = 'Columna "%(nombre)s" actualizada correctamente.'
    extra_context = {'titulo': 'Editar Columna', 'url_volver': 'listado_columnas'}


class EliminarColumna(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, DeleteView):
    permission_required = 'kanbanx.delete_columna'
    model = models.Columna
    template_name = CONFIRMAR_ELIMINAR
    success_url = reverse_lazy('listado_columnas')
    success_message = 'Columna eliminada correctamente.'
    extra_context = {
        'titulo': 'Eliminar Columna',
        'url_volver': 'listado_columnas',
        'advertencia': 'Se eliminarán también las tareas de esta columna.'
    }


# ---------- ETIQUETAS ----------

class ListadoEtiquetas(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'kanbanx.view_etiqueta'
    model = models.Etiqueta
    template_name = 'kanbanx/etiquetas/lista_etiquetas.html'

    def get_queryset(self):
        return super().get_queryset().select_related('tablero')


class DetalleEtiqueta(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    permission_required = 'kanbanx.view_etiqueta'
    model = models.Etiqueta
    template_name = 'kanbanx/etiquetas/detalle_etiqueta.html'
    context_object_name = 'etiqueta'


class CrearEtiqueta(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    permission_required = 'kanbanx.add_etiqueta'
    form_class = fo.FormularioEtiqueta
    model = models.Etiqueta
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_etiquetas')
    success_message = 'Etiqueta "%(nombre)s" creada correctamente.'
    extra_context = {'titulo': 'Agregar Etiqueta', 'url_volver': 'listado_etiquetas'}


class ActualizarEtiqueta(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    permission_required = 'kanbanx.change_etiqueta'
    form_class = fo.FormularioEtiqueta
    model = models.Etiqueta
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_etiquetas')
    success_message = 'Etiqueta "%(nombre)s" actualizada correctamente.'
    extra_context = {'titulo': 'Editar Etiqueta', 'url_volver': 'listado_etiquetas'}


class EliminarEtiqueta(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, DeleteView):
    permission_required = 'kanbanx.delete_etiqueta'
    model = models.Etiqueta
    template_name = CONFIRMAR_ELIMINAR
    success_url = reverse_lazy('listado_etiquetas')
    success_message = 'Etiqueta eliminada correctamente.'
    extra_context = {'titulo': 'Eliminar Etiqueta', 'url_volver': 'listado_etiquetas'}


# ---------- TAREAS ----------

class ListadoTareas(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'kanbanx.view_tarea'
    model = models.Tarea
    template_name = 'kanbanx/tareas/lista_tareas.html'

    def get_queryset(self):
        return super().get_queryset().select_related('columna__tablero', 'asignado')


class DetalleTarea(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    permission_required = 'kanbanx.view_tarea'
    model = models.Tarea
    template_name = 'kanbanx/tareas/detalle_tarea.html'
    context_object_name = 'tarea'


class CrearTarea(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    permission_required = 'kanbanx.add_tarea'
    form_class = fo.FormularioTarea
    model = models.Tarea
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_tareas')
    success_message = 'Tarea "%(titulo)s" creada correctamente.'
    extra_context = {'titulo': 'Agregar Tarea', 'url_volver': 'listado_tareas'}


class ActualizarTarea(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    permission_required = 'kanbanx.change_tarea'
    form_class = fo.FormularioTarea
    model = models.Tarea
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_tareas')
    success_message = 'Tarea "%(titulo)s" actualizada correctamente.'
    extra_context = {'titulo': 'Editar Tarea', 'url_volver': 'listado_tareas'}


class EliminarTarea(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, DeleteView):
    permission_required = 'kanbanx.delete_tarea'
    model = models.Tarea
    template_name = CONFIRMAR_ELIMINAR
    success_url = reverse_lazy('listado_tareas')
    success_message = 'Tarea eliminada correctamente.'
    extra_context = {
        'titulo': 'Eliminar Tarea',
        'url_volver': 'listado_tareas',
        'advertencia': 'Se eliminarán también sus comentarios.'
    }


# ---------- COMENTARIOS ----------

class ListadoComentarios(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'kanbanx.view_comentario'
    model = models.Comentario
    template_name = 'kanbanx/comentarios/lista_comentarios.html'

    def get_queryset(self):
        return super().get_queryset().select_related('tarea', 'autor')


class DetalleComentario(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    permission_required = 'kanbanx.view_comentario'
    model = models.Comentario
    template_name = 'kanbanx/comentarios/detalle_comentario.html'
    context_object_name = 'comentario'


class CrearComentario(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    permission_required = 'kanbanx.add_comentario'
    form_class = fo.FormularioComentario
    model = models.Comentario
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_comentarios')
    success_message = 'Comentario creado correctamente.'
    extra_context = {'titulo': 'Agregar Comentario', 'url_volver': 'listado_comentarios'}

    def get_initial(self):
        return {'autor': self.request.user}


class ActualizarComentario(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    permission_required = 'kanbanx.change_comentario'
    form_class = fo.FormularioComentario
    model = models.Comentario
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_comentarios')
    success_message = 'Comentario actualizado correctamente.'
    extra_context = {'titulo': 'Editar Comentario', 'url_volver': 'listado_comentarios'}


class EliminarComentario(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, DeleteView):
    permission_required = 'kanbanx.delete_comentario'
    model = models.Comentario
    template_name = CONFIRMAR_ELIMINAR
    success_url = reverse_lazy('listado_comentarios')
    success_message = 'Comentario eliminado correctamente.'
    extra_context = {'titulo': 'Eliminar Comentario', 'url_volver': 'listado_comentarios'}


# ---------- GRUPOS Y PERMISOS ----------
# Administración de grupos (django.contrib.auth.models.Group) desde el CRUD
# web: nombre, permisos asignados y usuarios que pertenecen al grupo.

class ListadoGrupos(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'auth.view_group'
    template_name = 'kanbanx/grupos/lista_grupos.html'
    context_object_name = 'grupos'
    queryset = Group.objects.prefetch_related('permissions', 'user_set').order_by('name')


class DetalleGrupo(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    permission_required = 'auth.view_group'
    model = Group
    template_name = 'kanbanx/grupos/detalle_grupo.html'
    context_object_name = 'grupo'
    queryset = Group.objects.prefetch_related(
        'permissions__content_type',
        Prefetch('user_set', queryset=models.Usuario.objects.order_by('username')),
    )


class CrearGrupo(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    permission_required = 'auth.add_group'
    model = Group
    form_class = fo.FormularioGrupo
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_grupos')
    success_message = 'Grupo "%(name)s" creado correctamente.'
    extra_context = {'titulo': 'Agregar Grupo', 'url_volver': 'listado_grupos'}


class ActualizarGrupo(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    permission_required = 'auth.change_group'
    model = Group
    form_class = fo.FormularioGrupo
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_grupos')
    success_message = 'Grupo "%(name)s" actualizado correctamente.'
    extra_context = {'titulo': 'Editar Grupo', 'url_volver': 'listado_grupos'}


class EliminarGrupo(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, DeleteView):
    permission_required = 'auth.delete_group'
    model = Group
    template_name = CONFIRMAR_ELIMINAR
    success_url = reverse_lazy('listado_grupos')
    success_message = 'Grupo eliminado correctamente.'
    extra_context = {
        'titulo': 'Eliminar Grupo',
        'url_volver': 'listado_grupos',
        'advertencia': 'Los usuarios del grupo perderán los permisos que este les otorgaba.'
    }
