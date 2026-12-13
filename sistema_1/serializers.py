from rest_framework import serializers

from .models import PessoaSUAP


class PessoaSUAPSerializer(serializers.ModelSerializer):
    class Meta:
        model = PessoaSUAP
        fields = [
            'id', 'nome', 'email', 'cpf', 'matricula', 'status',
            'tipo', 'user', 'created_at',
        ]
        realy_only_fields = ['created_at']

    def validate_cpf(self, value):
        if len(value) != 11:
            raise serializers.ValidationError('CPF deve conter 11 dígitos')
        if not value.isdigit():
            raise serializers.ValidationError('CPF deve conter apenas números')
        return value
