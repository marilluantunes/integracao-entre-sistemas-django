from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from sistema_1.models import PessoaSUAP
from sistema_2.models import AlunoMoodle


class Disciplina(models.Model):
    nome = models.CharField(max_length=100)
    codigo = models.CharField(max_length=10, unique=True)
    carga_horaria = models.IntegerField()
    vagas = models.PositiveIntegerField(default=0, verbose_name="Vagas")
    professor = models.ForeignKey(
        PessoaSUAP,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'tipo': 'professor'},
        related_name='disciplinas_lecionadas',
        verbose_name="Professor responsável",
    )

    class Meta:
        verbose_name = "Disciplina"
        verbose_name_plural = "Disciplinas"

    def __str__(self):
        return f"{self.codigo} - {self.nome}"

    @property
    def vagas_ocupadas(self):
        return self.inscricoes.filter(status='ativa').count()

    @property
    def tem_vaga(self):
        return self.vagas_ocupadas < self.vagas


class Avaliacao(models.Model):
    """avaliação de uma disciplina, definida pelo professor responsável.

    Em vez de um campo `tipo` fixo na Nota, o professor cria as
    avaliações da sua disciplina (ex.: "Prova 1", "Trabalho final",
    "Recuperação"), com peso opcional para a média ponderada.
    """

    disciplina = models.ForeignKey(
        Disciplina, on_delete=models.CASCADE, related_name='avaliacoes'
    )
    titulo = models.CharField(max_length=100)
    peso = models.DecimalField(
        max_digits=4, decimal_places=2, default=1,
        validators=[MinValueValidator(0)],
    )
    data = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = 'Avaliação'
        verbose_name_plural = 'Avaliações'
        ordering = ['data', 'titulo']
        constraints = [
            models.UniqueConstraint(
                fields=['disciplina', 'titulo'],
                name='avaliacao_unica_disciplina_titulo',
            )
        ]

    def __str__(self):
        return f"{self.disciplina.codigo} - {self.titulo}"


class Vinculacao(models.Model):
    suap = models.OneToOneField(
        PessoaSUAP, on_delete=models.CASCADE, related_name='vinculo'
    )
    moodle = models.OneToOneField(
        AlunoMoodle, on_delete=models.CASCADE, related_name='vinculo'
    )
    data_vinculacao = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Vinculação'
        verbose_name_plural = 'Vinculaçõess'

    def __str__(self):
        return f"{self.suap.nome} - {self.moodle.nome}"


class Inscricao(models.Model):
    """matrícula de um aluno do Moodle em uma disciplina.

    É a entidade de relacionamento do DER: liga AlunoMoodle e
    Disciplina, guarda a data e o status, e sustenta o controle de
    vagas e o lançamento de notas.
    """

    sTATUS_CHOICE = [
        ('ativa', 'Ativa'),
        ('trancada', 'Trancada'),
        ('concluida', 'Concluída'),
        ('cancelada', 'Cancelada'),
    ]

    moodle = models.ForeignKey(
        AlunoMoodle, on_delete=models.CASCADE, related_name='inscricoes'
    )
    disciplina = models.ForeignKey(
        Disciplina, on_delete=models.CASCADE, related_name='inscricoes'
    )
    data_matricula = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICE, default='ativa')

    class Meta:
        verbose_name = 'Inscrição'
        verbose_name_plural = 'Inscrições'
        ordering = ['-data_matricula']
        constraints = [
            models.UniqueConstraint(
                fields=['moodle', 'disciplina'],
                name='inscricao_unica_aluno_disciplina',
            )
        ]

    def clean(self):
        super().clean()
        if self.status == 'ativa' and self.disciplina_id:
            ocupadas = self.disciplina.inscricoes.filter(status='ativa')
            if self.pk:
                ocupadas = ocupadas.exclude(pk=self.pk)
            if ocupadas.count() >= self.disciplina.vagas:
                raise ValidationError('Não há vagas disponíveis nesta disciplina.')

    def __str__(self):
        return f"{self.moodle.nome} - {self.disciplina.nome} ({self.status})"


class Nota(models.Model):
    inscricao = models.ForeignKey(
        Inscricao, on_delete=models.CASCADE, related_name='notas'
    )
    avaliacao = models.ForeignKey(
        Avaliacao, on_delete=models.CASCADE, related_name='notas'
    )
    valor = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
    )
    data_lancamento = models.DateTimeField(auto_now_add=True)
    enviada_para_suap = models.BooleanField(default=False)
    data_envio = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Nota"
        verbose_name_plural = "Notas"
        ordering = ['-data_lancamento']

    def clean(self):
        super().clean()
        if self.avaliacao_id and self.inscricao_id:
            if self.avaliacao.disciplina_id != self.inscricao.disciplina_id:
                raise ValidationError(
                    'A avaliação não pertence à disciplina da inscrição.'
                )

    def __str__(self):
        return (
            f"{self.inscricao.moodle.nome} - "
            f"{self.avaliacao.titulo}: {self.valor}"
        )
