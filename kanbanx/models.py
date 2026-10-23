from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models



class Usuario(AbstractUser):
    telefono = models.CharField('Teléfono', max_length=20, blank=True, null=True)
    fecha_nacimiento = models.DateField('Fecha de Nacimiento', blank=True, null=True)
    biografia = models.TextField('Biografía', blank=True)

    def __str__(self):
        return self.username

class Tablero(models.Model):
    nombre = models.CharField('Nombre', max_length=100)
    descripcion = models.TextField('Descripción', blank=True)
    propietario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tableros_propios',
        verbose_name='Propietario',
    )
    miembros = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='tableros',
        verbose_name='Miembros',
    )
    archivado = models.BooleanField('Archivado', default=False)
    created_at = models.DateTimeField('Fecha Creación', auto_now_add=True)
    updated_at = models.DateTimeField('Fecha Actualización', auto_now=True)

    class Meta:
        verbose_name = 'Tablero'
        verbose_name_plural = 'Tableros'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Columna(models.Model):
    tablero = models.ForeignKey(
        Tablero,
        on_delete=models.CASCADE,
        related_name='columnas',
        verbose_name='Tablero',
    )
    nombre = models.CharField('Nombre', max_length=50)
    orden = models.PositiveIntegerField('Orden', default=0)
    limite_wip = models.PositiveIntegerField(
        'Límite WIP',
        null=True,
        blank=True,
        help_text='Máximo de tareas permitidas en la columna. Vacío = sin límite.',
    )
    created_at = models.DateTimeField('Fecha Creación', auto_now_add=True)
    updated_at = models.DateTimeField('Fecha Actualización', auto_now=True)

    class Meta:
        verbose_name = 'Columna'
        verbose_name_plural = 'Columnas'
        ordering = ['tablero', 'orden']

    def __str__(self):
        return f'{self.tablero} / {self.nombre}'


class Etiqueta(models.Model):
    tablero = models.ForeignKey(
        Tablero,
        on_delete=models.CASCADE,
        related_name='etiquetas',
        verbose_name='Tablero',
    )
    nombre = models.CharField('Nombre', max_length=30)
    color = models.CharField('Color', max_length=7, default='#5B8DEF', help_text='Color hexadecimal, ej: #FF6B4A')
    created_at = models.DateTimeField('Fecha Creación', auto_now_add=True)
    updated_at = models.DateTimeField('Fecha Actualización', auto_now=True)

    class Meta:
        verbose_name = 'Etiqueta'
        verbose_name_plural = 'Etiquetas'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Tarea(models.Model):
    PRIORIDAD_BAJA = 'BAJA'
    PRIORIDAD_MEDIA = 'MEDIA'
    PRIORIDAD_ALTA = 'ALTA'
    PRIORIDAD_URGENTE = 'URGENTE'
    PRIORIDADES = [
        (PRIORIDAD_BAJA, 'Baja'),
        (PRIORIDAD_MEDIA, 'Media'),
        (PRIORIDAD_ALTA, 'Alta'),
        (PRIORIDAD_URGENTE, 'Urgente'),
    ]

    columna = models.ForeignKey(
        Columna,
        on_delete=models.CASCADE,
        related_name='tareas',
        verbose_name='Columna',
    )
    titulo = models.CharField('Título', max_length=150)
    descripcion = models.TextField('Descripción', blank=True)
    prioridad = models.CharField('Prioridad', max_length=10, choices=PRIORIDADES, default=PRIORIDAD_MEDIA)
    fecha_limite = models.DateField('Fecha Límite', null=True, blank=True)
    orden = models.PositiveIntegerField('Orden', default=0)
    asignado = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='tareas_asignadas',
        verbose_name='Asignado a',
    )
    etiquetas = models.ManyToManyField(
        Etiqueta,
        blank=True,
        related_name='tareas',
        verbose_name='Etiquetas',
    )
    created_at = models.DateTimeField('Fecha Creación', auto_now_add=True)
    updated_at = models.DateTimeField('Fecha Actualización', auto_now=True)

    class Meta:
        verbose_name = 'Tarea'
        verbose_name_plural = 'Tareas'
        ordering = ['columna', 'orden']

    def __str__(self):
        return self.titulo


class Comentario(models.Model):
    tarea = models.ForeignKey(
        Tarea,
        on_delete=models.CASCADE,
        related_name='comentarios',
        verbose_name='Tarea',
    )
    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='comentarios',
        verbose_name='Autor',
    )
    contenido = models.TextField('Contenido')
    created_at = models.DateTimeField('Fecha Creación', auto_now_add=True)
    updated_at = models.DateTimeField('Fecha Actualización', auto_now=True)

    class Meta:
        verbose_name = 'Comentario'
        verbose_name_plural = 'Comentarios'
        ordering = ['created_at']

    def __str__(self):
        return f'{self.autor} en {self.tarea}'
