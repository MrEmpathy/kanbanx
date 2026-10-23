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

urlpatterns = [
    path('', include(enrutador.urls))
]
