from django.shortcuts import render
from .models import PessoaSUAP
from .serializers import PessoaSUAPSerializer
from rest_framework import viewsets, permissions
from integracao.permissions import PermissaoBase, PermissaoProfessor


# create your views here.

class PessoaSUAPViewSet(viewsets.ModelViewSet):

    queryset = PessoaSUAP.objects.all().order_by('nome')
    serializer_class = PessoaSUAPSerializer
    permission_classes = [PermissaoBase]

    def get_view_name(self):
        return "Cadastros no SUAP"


