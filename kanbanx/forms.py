from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import Group, Permission

from . import models as mo

str_opcion = '-- Selecciona una opción --'


class FormularioCrearUsuario(UserCreationForm):
    password1 = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Contraseña...',
                'autocomplete': 'new-password'
            }
        )
    )
    password2 = forms.CharField(
        label='Confirmar contraseña',
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Repite la contraseña...',
                'autocomplete': 'new-password'
            }
        )
    )

    class Meta:
        model = mo.Usuario
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'telefono',
            'fecha_nacimiento',
            'biografia',
            'is_active'
        ]
        widgets = {
            'username': forms.TextInput(
                attrs={
                    'type': 'text',
                    'class': 'form-control',
                    'placeholder': 'Nombre de usuario...'
                }
            ),
            'first_name': forms.TextInput(
                attrs={
                    'type': 'text',
                    'class': 'form-control',
                    'placeholder': 'Nombre...'
                }
            ),
            'last_name': forms.TextInput(
                attrs={
                    'type': 'text',
                    'class': 'form-control',
                    'placeholder': 'Apellido...'
                }
            ),
            'email': forms.EmailInput(
                attrs={
                    'type': 'email',
                    'class': 'form-control',
                    'placeholder': 'correo@ejemplo.cl'
                }
            ),
            'telefono': forms.TextInput(
                attrs={
                    'type': 'tel',
                    'class': 'form-control',
                    'placeholder': '+56 9 1234 5678'
                }
            ),
            'fecha_nacimiento': forms.DateInput(
                format='%Y-%m-%d',
                attrs={
                    'type': 'date',
                    'class': 'form-control'
                }
            ),
            'biografia': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Biografía del usuario...',
                    'rows': 4
                }
            ),
            'is_active': forms.CheckboxInput(
                attrs={
                    'class': 'form-check-input'
                }
            )
        }


class FormularioUsuario(forms.ModelForm):
    class Meta:
        model = mo.Usuario
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'telefono',
            'fecha_nacimiento',
            'biografia',
            'is_active'
        ]
        widgets = FormularioCrearUsuario.Meta.widgets


class FormularioTablero(forms.ModelForm):
    class Meta:
        model = mo.Tablero
        fields = [
            'nombre',
            'descripcion',
            'propietario',
            'miembros',
            'archivado'
        ]
        widgets = {
            'nombre': forms.TextInput(
                attrs={
                    'type': 'text',
                    'class': 'form-control',
                    'placeholder': 'Nombre del tablero...'
                }
            ),
            'descripcion': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Descripción del tablero...',
                    'rows': 4
                }
            ),
            'propietario': forms.Select(
                attrs={
                    'class': 'form-select'
                }
            ),
            'miembros': forms.SelectMultiple(
                attrs={
                    'class': 'form-select',
                    'size': 5
                }
            ),
            'archivado': forms.CheckboxInput(
                attrs={
                    'class': 'form-check-input'
                }
            )
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['propietario'].empty_label = str_opcion


class FormularioColumna(forms.ModelForm):
    class Meta:
        model = mo.Columna
        fields = [
            'tablero',
            'nombre',
            'orden',
            'limite_wip'
        ]
        widgets = {
            'tablero': forms.Select(
                attrs={
                    'class': 'form-select'
                }
            ),
            'nombre': forms.TextInput(
                attrs={
                    'type': 'text',
                    'class': 'form-control',
                    'placeholder': 'Ej: Por hacer, En curso, Hecho...'
                }
            ),
            'orden': forms.NumberInput(
                attrs={
                    'type': 'number',
                    'class': 'form-control',
                    'min': 0
                }
            ),
            'limite_wip': forms.NumberInput(
                attrs={
                    'type': 'number',
                    'class': 'form-control',
                    'min': 1,
                    'placeholder': 'Vacío = sin límite'
                }
            )
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['tablero'].empty_label = str_opcion


class FormularioEtiqueta(forms.ModelForm):
    class Meta:
        model = mo.Etiqueta
        fields = [
            'tablero',
            'nombre',
            'color'
        ]
        widgets = {
            'tablero': forms.Select(
                attrs={
                    'class': 'form-select'
                }
            ),
            'nombre': forms.TextInput(
                attrs={
                    'type': 'text',
                    'class': 'form-control',
                    'placeholder': 'Ej: Bug, Mejora...'
                }
            ),
            'color': forms.TextInput(
                attrs={
                    'type': 'color',
                    'class': 'form-control form-control-color'
                }
            )
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['tablero'].empty_label = str_opcion


class FormularioTarea(forms.ModelForm):
    class Meta:
        model = mo.Tarea
        fields = [
            'columna',
            'titulo',
            'descripcion',
            'prioridad',
            'fecha_limite',
            'orden',
            'asignado',
            'etiquetas'
        ]
        widgets = {
            'columna': forms.Select(
                attrs={
                    'class': 'form-select'
                }
            ),
            'titulo': forms.TextInput(
                attrs={
                    'type': 'text',
                    'class': 'form-control',
                    'placeholder': 'Título de la tarea...'
                }
            ),
            'descripcion': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Descripción de la tarea...',
                    'rows': 5
                }
            ),
            'prioridad': forms.Select(
                attrs={
                    'class': 'form-select'
                }
            ),
            'fecha_limite': forms.DateInput(
                format='%Y-%m-%d',
                attrs={
                    'type': 'date',
                    'class': 'form-control'
                }
            ),
            'orden': forms.NumberInput(
                attrs={
                    'type': 'number',
                    'class': 'form-control',
                    'min': 0
                }
            ),
            'asignado': forms.Select(
                attrs={
                    'class': 'form-select'
                }
            ),
            'etiquetas': forms.CheckboxSelectMultiple(
                attrs={
                    'class': 'form-check-input'
                }
            )
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['columna'].empty_label = str_opcion
        self.fields['asignado'].empty_label = 'Sin asignar'


class FormularioComentario(forms.ModelForm):
    class Meta:
        model = mo.Comentario
        fields = [
            'tarea',
            'autor',
            'contenido'
        ]
        widgets = {
            'tarea': forms.Select(
                attrs={
                    'class': 'form-select'
                }
            ),
            'autor': forms.Select(
                attrs={
                    'class': 'form-select'
                }
            ),
            'contenido': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Escribe tu comentario...',
                    'rows': 4
                }
            )
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['tarea'].empty_label = str_opcion
        self.fields['autor'].empty_label = str_opcion


class FormularioLogin(AuthenticationForm):
    username = forms.CharField(
        label='Usuario',
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Nombre de usuario...',
                'autofocus': True
            }
        )
    )
    password = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Contraseña...',
                'autocomplete': 'current-password'
            }
        )
    )


class CampoPermisos(forms.ModelMultipleChoiceField):
    """Muestra cada permiso como "Modelo: acción" en vez de "app | modelo | nombre"."""

    ACCIONES = {'view': 'ver', 'add': 'agregar', 'change': 'editar', 'delete': 'eliminar'}

    def label_from_instance(self, permiso):
        accion = permiso.codename.split('_', 1)[0]
        modelo = permiso.content_type.model_class()
        nombre_modelo = modelo._meta.verbose_name_plural if modelo else permiso.content_type.model
        return f'{str(nombre_modelo).capitalize()}: {self.ACCIONES.get(accion, accion)}'


class FormularioGrupo(forms.ModelForm):
    permissions = CampoPermisos(
        label='Permisos',
        queryset=Permission.objects.none(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        help_text='Permisos de modelo que tendrán los usuarios del grupo.'
    )
    usuarios = forms.ModelMultipleChoiceField(
        label='Usuarios',
        queryset=mo.Usuario.objects.order_by('username'),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        help_text='Usuarios que pertenecen al grupo.'
    )

    class Meta:
        model = Group
        fields = ['name', 'permissions']
        labels = {'name': 'Nombre'}
        widgets = {
            'name': forms.TextInput(
                attrs={
                    'type': 'text',
                    'class': 'form-control',
                    'placeholder': 'Nombre del grupo...'
                }
            )
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Solo los permisos de la aplicación y los de usuarios/grupos;
        # se excluyen los internos (admin, contenttypes, sessions...).
        self.fields['permissions'].queryset = (
            Permission.objects.select_related('content_type')
            .filter(content_type__app_label='kanbanx')
            | Permission.objects.select_related('content_type')
            .filter(content_type__app_label='auth', content_type__model='group')
        ).order_by('content_type__app_label', 'content_type__model', 'id')
        if self.instance.pk:
            self.fields['usuarios'].initial = self.instance.user_set.all()

    def _save_m2m(self):
        super()._save_m2m()
        self.instance.user_set.set(self.cleaned_data['usuarios'])
