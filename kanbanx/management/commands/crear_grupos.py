from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

# Modelos de la aplicación kanbanx (nombre en minúsculas, como en los permisos)
MODELOS = ['usuario', 'tablero', 'columna', 'etiqueta', 'tarea', 'comentario']
TRABAJO = ['tablero', 'columna', 'etiqueta', 'tarea', 'comentario']

# Grupo -> lista de (app_label, codename)
GRUPOS = {
    # Control total de la aplicación y administración de grupos
    'Administradores': (
        [('kanbanx', f'{accion}_{modelo}')
         for modelo in MODELOS for accion in ('view', 'add', 'change', 'delete')]
        + [('auth', f'{accion}_group') for accion in ('view', 'add', 'change', 'delete')]
    ),
    # Trabajan en los tableros: ven, crean y editan; solo eliminan tareas y comentarios
    'Editores': (
        [('kanbanx', f'{accion}_{modelo}') for modelo in TRABAJO for accion in ('view', 'add', 'change')]
        + [('kanbanx', 'delete_tarea'), ('kanbanx', 'delete_comentario'), ('kanbanx', 'view_usuario')]
    ),
    # Solo lectura de los tableros
    'Lectores': [('kanbanx', f'view_{modelo}') for modelo in TRABAJO],
}


class Command(BaseCommand):
    help = 'Crea (o actualiza) los grupos Administradores, Editores y Lectores con sus permisos.'

    def handle(self, *args, **options):
        for nombre, permisos in GRUPOS.items():
            grupo, creado = Group.objects.get_or_create(name=nombre)
            objetos = []
            for app_label, codename in permisos:
                try:
                    objetos.append(Permission.objects.get(content_type__app_label=app_label, codename=codename))
                except Permission.DoesNotExist:
                    self.stderr.write(f'No existe el permiso {app_label}.{codename}; ejecuta primero "migrate".')
            grupo.permissions.set(objetos)
            estado = 'creado' if creado else 'actualizado'
            self.stdout.write(self.style.SUCCESS(f'Grupo "{nombre}" {estado} con {len(objetos)} permisos.'))
