from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario
from .models import Tablero
from .models import Columna
from .models import Etiqueta
from .models import Tarea
from .models import Comentario

class UsuarioAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Datos adicionales', {'fields': ('telefono', 'fecha_nacimiento', 'biografia')}),
    )


# Register your models here.
admin.site.register(Usuario, UsuarioAdmin)
admin.site.register(Tablero)
admin.site.register(Columna)
admin.site.register(Etiqueta)
admin.site.register(Tarea)
admin.site.register(Comentario)
