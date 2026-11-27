from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin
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
# =========================

class UsuarioViewSet(viewsets.ModelViewSet):
    queryset = models.Usuario.objects.all()
    serializer_class = serializer.UsuarioSerializer


class TableroViewSet(viewsets.ModelViewSet):
    queryset = models.Tablero.objects.all()
    serializer_class = serializer.TableroSerializer


class ColumnaViewSet(viewsets.ModelViewSet):
    queryset = models.Columna.objects.all()
    serializer_class = serializer.ColumnaSerializer


class EtiquetaViewSet(viewsets.ModelViewSet):
    queryset = models.Etiqueta.objects.all()
    serializer_class = serializer.EtiquetaSerializer


class TareaViewSet(viewsets.ModelViewSet):
    queryset = models.Tarea.objects.all()
    serializer_class = serializer.TareaSerializer


class ComentarioViewSet(viewsets.ModelViewSet):
    queryset = models.Comentario.objects.all()
    serializer_class = serializer.ComentarioSerializer


# =========================
# CRUD WEB (CBV)
# Todas requieren sesión iniciada (LoginRequiredMixin).
# Crear y editar comparten la plantilla formulario.html;
# eliminar usa confirmar_eliminar.html.
# =========================

FORMULARIO = 'kanbanx/formulario.html'
CONFIRMAR_ELIMINAR = 'kanbanx/confirmar_eliminar.html'


# ---------- USUARIOS ----------

class ListadoUsuarios(LoginRequiredMixin, ListView):
    model = models.Usuario
    template_name = 'kanbanx/usuarios/lista_usuarios.html'
    ordering = ['username']


class DetalleUsuario(LoginRequiredMixin, DetailView):
    model = models.Usuario
    template_name = 'kanbanx/usuarios/detalle_usuario.html'
    context_object_name = 'usuario'


class CrearUsuario(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    form_class = fo.FormularioCrearUsuario
    model = models.Usuario
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_usuarios')
    success_message = 'Usuario "%(username)s" creado correctamente.'
    extra_context = {'titulo': 'Agregar Usuario', 'url_volver': 'listado_usuarios'}


class ActualizarUsuario(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    form_class = fo.FormularioUsuario
    model = models.Usuario
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_usuarios')
    success_message = 'Usuario "%(username)s" actualizado correctamente.'
    extra_context = {'titulo': 'Editar Usuario', 'url_volver': 'listado_usuarios'}


class EliminarUsuario(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
    model = models.Usuario
    template_name = CONFIRMAR_ELIMINAR
    success_url = reverse_lazy('listado_usuarios')
    success_message = 'Usuario eliminado correctamente.'
    extra_context = {'titulo': 'Eliminar Usuario', 'url_volver': 'listado_usuarios'}


# ---------- TABLEROS ----------

class ListadoTableros(LoginRequiredMixin, ListView):
    model = models.Tablero
    template_name = 'kanbanx/tableros/lista_tableros.html'

    def get_queryset(self):
        return super().get_queryset().select_related('propietario').prefetch_related('miembros')


class DetalleTablero(LoginRequiredMixin, DetailView):
    model = models.Tablero
    template_name = 'kanbanx/tableros/detalle_tablero.html'
    context_object_name = 'tablero'


class CrearTablero(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    form_class = fo.FormularioTablero
    model = models.Tablero
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_tableros')
    success_message = 'Tablero "%(nombre)s" creado correctamente.'
    extra_context = {'titulo': 'Agregar Tablero', 'url_volver': 'listado_tableros'}

    def get_initial(self):
        # El usuario conectado aparece como propietario por defecto
        return {'propietario': self.request.user}


class ActualizarTablero(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    form_class = fo.FormularioTablero
    model = models.Tablero
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_tableros')
    success_message = 'Tablero "%(nombre)s" actualizado correctamente.'
    extra_context = {'titulo': 'Editar Tablero', 'url_volver': 'listado_tableros'}


class EliminarTablero(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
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

class ListadoColumnas(LoginRequiredMixin, ListView):
    model = models.Columna
    template_name = 'kanbanx/columnas/lista_columnas.html'

    def get_queryset(self):
        return super().get_queryset().select_related('tablero')


class DetalleColumna(LoginRequiredMixin, DetailView):
    model = models.Columna
    template_name = 'kanbanx/columnas/detalle_columna.html'
    context_object_name = 'columna'


class CrearColumna(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    form_class = fo.FormularioColumna
    model = models.Columna
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_columnas')
    success_message = 'Columna "%(nombre)s" creada correctamente.'
    extra_context = {'titulo': 'Agregar Columna', 'url_volver': 'listado_columnas'}


class ActualizarColumna(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    form_class = fo.FormularioColumna
    model = models.Columna
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_columnas')
    success_message = 'Columna "%(nombre)s" actualizada correctamente.'
    extra_context = {'titulo': 'Editar Columna', 'url_volver': 'listado_columnas'}


class EliminarColumna(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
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

class ListadoEtiquetas(LoginRequiredMixin, ListView):
    model = models.Etiqueta
    template_name = 'kanbanx/etiquetas/lista_etiquetas.html'

    def get_queryset(self):
        return super().get_queryset().select_related('tablero')


class DetalleEtiqueta(LoginRequiredMixin, DetailView):
    model = models.Etiqueta
    template_name = 'kanbanx/etiquetas/detalle_etiqueta.html'
    context_object_name = 'etiqueta'


class CrearEtiqueta(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    form_class = fo.FormularioEtiqueta
    model = models.Etiqueta
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_etiquetas')
    success_message = 'Etiqueta "%(nombre)s" creada correctamente.'
    extra_context = {'titulo': 'Agregar Etiqueta', 'url_volver': 'listado_etiquetas'}


class ActualizarEtiqueta(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    form_class = fo.FormularioEtiqueta
    model = models.Etiqueta
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_etiquetas')
    success_message = 'Etiqueta "%(nombre)s" actualizada correctamente.'
    extra_context = {'titulo': 'Editar Etiqueta', 'url_volver': 'listado_etiquetas'}


class EliminarEtiqueta(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
    model = models.Etiqueta
    template_name = CONFIRMAR_ELIMINAR
    success_url = reverse_lazy('listado_etiquetas')
    success_message = 'Etiqueta eliminada correctamente.'
    extra_context = {'titulo': 'Eliminar Etiqueta', 'url_volver': 'listado_etiquetas'}


# ---------- TAREAS ----------

class ListadoTareas(LoginRequiredMixin, ListView):
    model = models.Tarea
    template_name = 'kanbanx/tareas/lista_tareas.html'

    def get_queryset(self):
        return super().get_queryset().select_related('columna__tablero', 'asignado')


class DetalleTarea(LoginRequiredMixin, DetailView):
    model = models.Tarea
    template_name = 'kanbanx/tareas/detalle_tarea.html'
    context_object_name = 'tarea'


class CrearTarea(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    form_class = fo.FormularioTarea
    model = models.Tarea
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_tareas')
    success_message = 'Tarea "%(titulo)s" creada correctamente.'
    extra_context = {'titulo': 'Agregar Tarea', 'url_volver': 'listado_tareas'}


class ActualizarTarea(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    form_class = fo.FormularioTarea
    model = models.Tarea
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_tareas')
    success_message = 'Tarea "%(titulo)s" actualizada correctamente.'
    extra_context = {'titulo': 'Editar Tarea', 'url_volver': 'listado_tareas'}


class EliminarTarea(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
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

class ListadoComentarios(LoginRequiredMixin, ListView):
    model = models.Comentario
    template_name = 'kanbanx/comentarios/lista_comentarios.html'

    def get_queryset(self):
        return super().get_queryset().select_related('tarea', 'autor')


class DetalleComentario(LoginRequiredMixin, DetailView):
    model = models.Comentario
    template_name = 'kanbanx/comentarios/detalle_comentario.html'
    context_object_name = 'comentario'


class CrearComentario(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    form_class = fo.FormularioComentario
    model = models.Comentario
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_comentarios')
    success_message = 'Comentario creado correctamente.'
    extra_context = {'titulo': 'Agregar Comentario', 'url_volver': 'listado_comentarios'}

    def get_initial(self):
        return {'autor': self.request.user}


class ActualizarComentario(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    form_class = fo.FormularioComentario
    model = models.Comentario
    template_name = FORMULARIO
    success_url = reverse_lazy('listado_comentarios')
    success_message = 'Comentario actualizado correctamente.'
    extra_context = {'titulo': 'Editar Comentario', 'url_volver': 'listado_comentarios'}


class EliminarComentario(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
    model = models.Comentario
    template_name = CONFIRMAR_ELIMINAR
    success_url = reverse_lazy('listado_comentarios')
    success_message = 'Comentario eliminado correctamente.'
    extra_context = {'titulo': 'Eliminar Comentario', 'url_volver': 'listado_comentarios'}
