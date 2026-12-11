import io

from django.contrib.auth.models import Group, Permission
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from . import models


class CrudWebTests(TestCase):
    """Recorre el CRUD web (CBV) de todas las entidades."""

    def setUp(self):
        self.admin = models.Usuario.objects.create_superuser('admin', 'admin@kanbanx.cl', 'admin1234')
        self.client.login(username='admin', password='admin1234')
        self.tablero = models.Tablero.objects.create(nombre='Tablero', propietario=self.admin)
        self.columna = models.Columna.objects.create(tablero=self.tablero, nombre='Por hacer', orden=1)
        self.etiqueta = models.Etiqueta.objects.create(tablero=self.tablero, nombre='Bug', color='#FF6B4A')
        self.tarea = models.Tarea.objects.create(columna=self.columna, titulo='Tarea 1')
        self.comentario = models.Comentario.objects.create(tarea=self.tarea, autor=self.admin, contenido='Hola')

    def crud(self, nombre, plural, objeto, datos_crear, datos_editar, campo, valor):
        modelo = type(objeto)
        # ListView y DetailView
        self.assertEqual(self.client.get(reverse(f'listado_{plural}')).status_code, 200)
        self.assertEqual(self.client.get(reverse(f'detalle_{nombre}', args=[objeto.pk])).status_code, 200)
        # CreateView
        self.assertEqual(self.client.get(reverse(f'crear_{nombre}')).status_code, 200)
        total = modelo.objects.count()
        r = self.client.post(reverse(f'crear_{nombre}'), datos_crear)
        self.assertRedirects(r, reverse(f'listado_{plural}'))
        self.assertEqual(modelo.objects.count(), total + 1)
        nuevo = modelo.objects.latest('pk')
        # UpdateView
        self.assertEqual(self.client.get(reverse(f'editar_{nombre}', args=[nuevo.pk])).status_code, 200)
        r = self.client.post(reverse(f'editar_{nombre}', args=[nuevo.pk]), datos_editar)
        self.assertRedirects(r, reverse(f'listado_{plural}'))
        nuevo.refresh_from_db()
        self.assertEqual(getattr(nuevo, campo), valor)
        # DeleteView: GET muestra confirmación, POST elimina
        r = self.client.get(reverse(f'eliminar_{nombre}', args=[nuevo.pk]))
        self.assertContains(r, 'Sí, eliminar')
        self.assertTrue(modelo.objects.filter(pk=nuevo.pk).exists())
        r = self.client.post(reverse(f'eliminar_{nombre}', args=[nuevo.pk]))
        self.assertRedirects(r, reverse(f'listado_{plural}'))
        self.assertFalse(modelo.objects.filter(pk=nuevo.pk).exists())

    def test_crud_tablero(self):
        self.crud('tablero', 'tableros', self.tablero,
                  {'nombre': 'Nuevo', 'descripcion': 'x', 'propietario': self.admin.pk, 'miembros': [self.admin.pk]},
                  {'nombre': 'Editado', 'propietario': self.admin.pk},
                  'nombre', 'Editado')

    def test_crud_columna(self):
        self.crud('columna', 'columnas', self.columna,
                  {'tablero': self.tablero.pk, 'nombre': 'En curso', 'orden': 2, 'limite_wip': 3},
                  {'tablero': self.tablero.pk, 'nombre': 'Hecho', 'orden': 3},
                  'nombre', 'Hecho')

    def test_crud_etiqueta(self):
        self.crud('etiqueta', 'etiquetas', self.etiqueta,
                  {'tablero': self.tablero.pk, 'nombre': 'Mejora', 'color': '#5B8DEF'},
                  {'tablero': self.tablero.pk, 'nombre': 'Docs', 'color': '#FFC94A'},
                  'nombre', 'Docs')

    def test_crud_tarea(self):
        self.crud('tarea', 'tareas', self.tarea,
                  {'columna': self.columna.pk, 'titulo': 'Nueva', 'prioridad': 'ALTA', 'orden': 0,
                   'fecha_limite': '2026-12-31', 'etiquetas': [self.etiqueta.pk]},
                  {'columna': self.columna.pk, 'titulo': 'Editada', 'prioridad': 'URGENTE', 'orden': 1},
                  'prioridad', 'URGENTE')

    def test_crud_comentario(self):
        self.crud('comentario', 'comentarios', self.comentario,
                  {'tarea': self.tarea.pk, 'autor': self.admin.pk, 'contenido': 'Nuevo'},
                  {'tarea': self.tarea.pk, 'autor': self.admin.pk, 'contenido': 'Editado'},
                  'contenido', 'Editado')

    def test_crud_usuario(self):
        self.crud('usuario', 'usuarios', self.admin,
                  {'username': 'maria', 'email': 'maria@kanbanx.cl', 'is_active': 'on',
                   'password1': 'ClaveSegura.2026', 'password2': 'ClaveSegura.2026'},
                  {'username': 'maria', 'first_name': 'María', 'is_active': 'on'},
                  'first_name', 'María')

    def test_usuario_creado_puede_iniciar_sesion(self):
        self.client.post(reverse('crear_usuario'), {
            'username': 'pedro', 'is_active': 'on',
            'password1': 'ClaveSegura.2026', 'password2': 'ClaveSegura.2026'})
        self.client.logout()
        self.assertTrue(self.client.login(username='pedro', password='ClaveSegura.2026'))


class AccesoTests(TestCase):
    def test_bienvenida_es_publica(self):
        self.assertEqual(self.client.get(reverse('bienvenida')).status_code, 200)

    def test_crud_requiere_login(self):
        r = self.client.get(reverse('listado_tableros'))
        self.assertRedirects(r, reverse('login') + '?next=' + reverse('listado_tableros'))

    def test_api_requiere_autenticacion(self):
        self.assertEqual(self.client.get('/kanbanx/tableros/').status_code, 403)

    def test_api_operativa_con_sesion(self):
        models.Usuario.objects.create_superuser('admin', 'admin@kanbanx.cl', 'admin1234')
        self.client.login(username='admin', password='admin1234')
        self.assertEqual(self.client.get('/kanbanx/tableros/').status_code, 200)

    def test_login_y_logout(self):
        models.Usuario.objects.create_user('ana', password='ClaveSegura.2026')
        r = self.client.post(reverse('login'), {'username': 'ana', 'password': 'ClaveSegura.2026'})
        self.assertRedirects(r, reverse('listado_tableros'), fetch_redirect_response=False)
        self.assertIn('_auth_user_id', self.client.session)
        r = self.client.post(reverse('logout'))
        self.assertRedirects(r, reverse('bienvenida'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_login_incorrecto(self):
        r = self.client.post(reverse('login'), {'username': 'nadie', 'password': 'x'})
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)


class PermisosTests(TestCase):
    """Control de acceso según los grupos creados con "manage.py crear_grupos"."""

    def setUp(self):
        call_command('crear_grupos', stdout=io.StringIO())
        self.lector = models.Usuario.objects.create_user('lector', password='ClaveSegura.2026')
        self.lector.groups.add(Group.objects.get(name='Lectores'))
        self.editor = models.Usuario.objects.create_user('editor', password='ClaveSegura.2026')
        self.editor.groups.add(Group.objects.get(name='Editores'))
        self.jefe = models.Usuario.objects.create_user('jefe', password='ClaveSegura.2026')
        self.jefe.groups.add(Group.objects.get(name='Administradores'))
        self.sin_grupo = models.Usuario.objects.create_user('nuevo', password='ClaveSegura.2026')
        self.tablero = models.Tablero.objects.create(nombre='Tablero', propietario=self.jefe)

    def entrar(self, usuario):
        self.client.login(username=usuario.username, password='ClaveSegura.2026')

    def test_grupos_creados(self):
        self.assertEqual(Group.objects.filter(name__in=['Administradores', 'Editores', 'Lectores']).count(), 3)

    def test_lector_puede_ver(self):
        self.entrar(self.lector)
        self.assertEqual(self.client.get(reverse('listado_tableros')).status_code, 200)
        self.assertEqual(self.client.get(reverse('detalle_tablero', args=[self.tablero.pk])).status_code, 200)

    def test_lector_no_puede_crear_editar_ni_eliminar(self):
        self.entrar(self.lector)
        r = self.client.get(reverse('crear_tablero'))
        self.assertEqual(r.status_code, 403)
        self.assertContains(r, 'Acceso denegado', status_code=403)
        self.assertEqual(self.client.get(reverse('editar_tablero', args=[self.tablero.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse('eliminar_tablero', args=[self.tablero.pk])).status_code, 403)
        self.assertTrue(models.Tablero.objects.filter(pk=self.tablero.pk).exists())

    def test_lector_no_ve_botones_sin_permiso(self):
        self.entrar(self.lector)
        r = self.client.get(reverse('listado_tableros'))
        self.assertNotContains(r, reverse('crear_tablero'))
        self.assertNotContains(r, reverse('listado_usuarios'))

    def test_editor_puede_crear_pero_no_eliminar_tablero(self):
        self.entrar(self.editor)
        self.assertEqual(self.client.get(reverse('crear_tablero')).status_code, 200)
        self.assertEqual(self.client.get(reverse('eliminar_tablero', args=[self.tablero.pk])).status_code, 403)

    def test_usuario_sin_grupo_recibe_403(self):
        self.entrar(self.sin_grupo)
        self.assertEqual(self.client.get(reverse('listado_tableros')).status_code, 403)

    def test_solo_administradores_gestionan_grupos(self):
        self.entrar(self.editor)
        self.assertEqual(self.client.get(reverse('listado_grupos')).status_code, 403)
        self.client.logout()
        self.entrar(self.jefe)
        self.assertEqual(self.client.get(reverse('listado_grupos')).status_code, 200)
        r = self.client.post(reverse('crear_grupo'), {
            'name': 'Invitados',
            'permissions': [Permission.objects.get(codename='view_tablero').pk],
            'usuarios': [self.sin_grupo.pk]})
        self.assertRedirects(r, reverse('listado_grupos'))
        grupo = Group.objects.get(name='Invitados')
        self.assertIn(self.sin_grupo, grupo.user_set.all())
        self.assertEqual(grupo.permissions.count(), 1)

    def test_api_respeta_permisos(self):
        self.entrar(self.lector)
        self.assertEqual(self.client.get('/kanbanx/tableros/').status_code, 200)
        r = self.client.post('/kanbanx/tableros/', {'nombre': 'API', 'propietario': self.lector.pk})
        self.assertEqual(r.status_code, 403)
        self.client.logout()
        self.entrar(self.sin_grupo)
        self.assertEqual(self.client.get('/kanbanx/tableros/').status_code, 403)


class DocumentacionTests(TestCase):
    def test_swagger_operativo(self):
        self.assertEqual(self.client.get(reverse('swagger')).status_code, 200)
        r = self.client.get('/swagger.json')
        self.assertEqual(r.status_code, 200)
        esquema = r.json()
        self.assertEqual(esquema['basePath'], '/kanbanx')
        self.assertIn('/tareas/', esquema['paths'])

    def test_redoc_operativo(self):
        self.assertEqual(self.client.get(reverse('redoc')).status_code, 200)
