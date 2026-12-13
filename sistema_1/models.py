from django.db import models
from django.contrib.auth.models import User


class PessoaSUAP(models.Model):
    """pessoa do Sistema 1 (SUAP).

    Além dos dados de identidade, ela tem `tipo` (aluno, professor
    ou funcionario) e a ligação com o User do Django. A classe foi
    renomeada de AlunoSistema1 para PessoaSUAP para usar o nome do
    domínio, o mesmo do DER.
    """

    sTATUS_CHOICE = [
        ('ativo', 'Ativo'),
        ('inativo', 'Inativo'),
        ('pendente', 'Pendente'),
    ]

    TIPO_CHOICE = [
        ('aluno', 'Aluno'),
        ('professor', 'Professor'),
        ('funcionario', 'Funcionário'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='pessoa_sistema1',
    )
    nome = models.CharField(max_length=100, verbose_name="Nome completo")
    email = models.EmailField(blank=True, verbose_name="E-mail")
    cpf = models.CharField(max_length=11, unique=True, verbose_name="CPF")
    matricula = models.CharField(max_length=10, unique=True, verbose_name="Matrícula")
    status = models.CharField(max_length=10, choices=STATUS_CHOICE, default='ativo')
    tipo = models.CharField(max_length=15, choices=TIPO_CHOICE, default='aluno')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")

    class Meta:
        verbose_name = "Pessoa do SUAP"
        verbose_name_plural = "Pessoas do SUAP"
        ordering = ['nome']

    def __str__(self):
        return f"{self.nome} - {self.matricula}"
