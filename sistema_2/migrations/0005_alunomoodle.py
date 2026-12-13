# migracao do DER atual: renomeia o modelo preservando os dados
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('sistema_2', '0004_alunosistema2_cpf'),
        ('integracao', '0002_alter_nota_disciplina'),
    ]

    operations = [
        migrations.RenameModel(
            old_name='AlunoSistema2',
            new_name='AlunoMoodle',
        ),
        migrations.AlterModelOptions(
            name='alunomoodle',
            options={'ordering': ['nome'], 'verbose_name': 'Aluno do Moodle', 'verbose_name_plural': 'Alunos do Moodle'},
        ),
        migrations.AddField(
            model_name='alunomoodle',
            name='ultimo_acesso',
            field=models.DateTimeField(blank=True, null=True, verbose_name='Último acesso'),
        ),
    ]
