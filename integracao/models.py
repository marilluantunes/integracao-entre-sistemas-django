from django.db import models
from datetime import datetime

from sistema_1.models import PessoaSUAP
from sistema_2.models import AlunoMoodle

# create your models here.

class Disciplina(models.Model):
    nome = models.CharField(max_length=100)
    codigo = models.CharField(max_length=10, unique=True)
    carga_horaria = models.IntegerField()

    class Meta:
        verbose_name = "Disciplina"
        verbose_name_plural = "Disciplinas"

    def __str__(self):
        return f"{self.codigo} - {self.nome}"

class Vinculacao(models.Model):
    suap = models.OneToOneField(PessoaSUAP, on_delete=models.CASCADE, related_name='vinculo') # 1 - 1
    moodle = models.OneToOneField(AlunoMoodle, on_delete=models.CASCADE, related_name='vinculo' ) # 1 - 1
    data_vinculacao = models.DateTimeField(auto_now_add=True) 

    class Meta:
        verbose_name = 'Vinculação'
        verbose_name_plural = 'Vinculaçõess'

    def __str__(self):
        return f"{self.suap.nome} - {self.moodle.nome}"   
    
class Nota(models.Model):
    moodle = models.ForeignKey(AlunoMoodle, on_delete=models.CASCADE, related_name='notas') # 1- N
    disciplina = models.ForeignKey(Disciplina, on_delete=models.CASCADE, related_name='notas_da_disciplina') # 1 - N 
    valor = models.DecimalField(max_digits=5, decimal_places=2)
    data_lancamento = models.DateTimeField(auto_now_add=True)
    enviada_para_suap = models.BooleanField(default=False)
    data_envio = models.DateTimeField(null=True, blank=True)

    class Meta: 
        verbose_name = "Nota"
        verbose_name_plural = "Notas"
        ordering = ['-data_lancamento']

    def __str__(self):
        return f"{self.moodle.nome} - {self.disciplina.nome}: {self.valor} "
    


