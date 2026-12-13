# migracao do DER atual: renomeia o modelo preservando os dados
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('sistema_1', '0005_alter_alunosistema1_cpf'),
        ('integracao', '0002_alter_nota_disciplina'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RenameModel(
            old_name='AlunoSistema1',
            new_name='PessoaSUAP',
        ),
        migrations.AlterModelOptions(
            name='pessoasuap',
            options={'ordering': ['nome'], 'verbose_name': 'Pessoa do SUAP', 'verbose_name_plural': 'Pessoas do SUAP'},
        ),
        migrations.AddField(
            model_name='pessoasuap',
            name='tipo',
            field=models.CharField(choices=[('aluno', 'Aluno'), ('professor', 'Professor'), ('funcionario', 'Funcionário')], default='aluno', max_length=15),
        ),
        migrations.AddField(
            model_name='pessoasuap',
            name='user',
            field=models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='pessoa_sistema1', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AlterField(
            model_name='pessoasuap',
            name='created_at',
            field=models.DateTimeField(auto_now_add=True, verbose_name='Criado em'),
        ),
        migrations.AlterField(
            model_name='pessoasuap',
            name='cpf',
            field=models.CharField(max_length=11, unique=True, verbose_name='CPF'),
        ),
    ]
