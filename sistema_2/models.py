from django.db import models
from django.contrib.auth.models import User



# Create your models here.
class AlunoMoodle(models.Model):
    """aluno do Moodle: espelho local dos dados do SUAP, a fonte da verdade.
    """

    STATUS_CHOICE = [
        ('ativo', 'Ativo'),
        ('inativo', 'Inativo'),
        ('suspenso', 'Suspenso'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    nome = models.CharField(max_length=100, verbose_name="Nome completo")
    email = models.EmailField(verbose_name="E-mail")
    matricula = models.CharField(max_length=10, unique=True, verbose_name='Matrícula')
    cpf = models.CharField(max_length=11, unique=True, verbose_name="CPF")
    status = models.CharField(max_length=10, choices=STATUS_CHOICE, default='ativo')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    ultimo_acesso = models.DateTimeField(null=True, blank=True, verbose_name="Último acesso")

    class Meta:
        verbose_name = "Aluno do Moodle"
        verbose_name_plural = "Alunos do Moodle"
        ordering = ['nome']

    def __str__(self):
        return f"{self.nome} - {self.matricula}"
