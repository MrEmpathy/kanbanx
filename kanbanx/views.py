from django.shortcuts import render
from rest_framework import viewsets

from . import models
from . import serializer


# Create your views here.
def bienvenida(request):
    return render(request, 'bienvenida.html')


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
