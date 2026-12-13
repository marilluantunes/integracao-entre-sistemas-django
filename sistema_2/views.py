from django.shortcuts import render
from rest_framework import viewsets, permissions
from .models import AlunoMoodle
from .serializers import AlunoMoodleSerializer
from integracao.permissions import PermissaoBase, PermissaoProfessor

# Create your views here.

class AlunoMoodleViewSet(viewsets.ModelViewSet):
    queryset = AlunoMoodle.objects.all().order_by('nome')
    serializer_class = AlunoMoodleSerializer
    permission_classes = [PermissaoProfessor]

    def get_view_name(self):
        return "Usuários do Moodle"
    



    

