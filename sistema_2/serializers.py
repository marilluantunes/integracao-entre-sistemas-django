from rest_framework import serializers
from .models import AlunoMoodle


class AlunoMoodleSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlunoMoodle
        fields =['id' , 'user' , 'nome' , 'email' , 'matricula' , 'cpf' , 'status', 'created_at', 'ultimo_acesso']
        realy_only_fields = ['created_at']