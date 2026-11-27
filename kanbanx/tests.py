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

    def test_api_sigue_operativa(self):
        self.assertEqual(self.client.get('/kanbanx/tableros/').status_code, 200)
