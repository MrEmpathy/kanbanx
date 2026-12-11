"""
URL configuration for motor_django project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions

from django.contrib import admin
from django.urls import path, re_path, include
from django.contrib.auth import views as auth_views
from kanbanx import views
from kanbanx import forms

# Documentación automática de la API con drf-yasg.
# El esquema se genera a partir del router y los ViewSets de kanbanx/urls.py.
# La documentación es pública (AllowAny), pero cada endpoint sigue exigiendo
# sesión y permisos al ejecutarlo desde Swagger ("Django Login").
vista_esquema = get_schema_view(
    openapi.Info(
        title='Documentación API KanbanX',
        default_version='v1.0.0',
        description='Endpoints REST de KanbanX: usuarios, tableros, columnas, etiquetas, tareas y comentarios. '
                    'Autenticación por sesión de Django (o Basic) y permisos de modelo por grupo.',
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.bienvenida, name='bienvenida'),
    path('kanbanx/', include('kanbanx.urls')),

    path('login/', auth_views.LoginView.as_view(authentication_form=forms.FormularioLogin), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    re_path(r'^swagger(?P<format>\.json|\.yaml)$', vista_esquema.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', vista_esquema.with_ui('swagger', cache_timeout=0), name='swagger'),
    path('redoc/', vista_esquema.with_ui('redoc', cache_timeout=0), name='redoc'),
]
