from rest_framework import serializers

from . import models



class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Usuario
        fields = ('id', 'username', 'first_name', 'last_name', 'email',
                  'telefono', 'fecha_nacimiento', 'biografia', 'is_active')

class TableroSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Tablero
        fields = ('__all__')


class ColumnaSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Columna
        fields = ('__all__')


class EtiquetaSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Etiqueta
        fields = ('__all__')


class TareaSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Tarea
        fields = ('__all__')


class ComentarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Comentario
        fields = ('__all__')
