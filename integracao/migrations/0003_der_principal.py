# migracao do DER atual: Inscricao, Avaliacao, vagas/professor e renomes,
# migrando as notas antigas (aluno + disciplina) para inscricao + avaliacao
import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


def migrar_notas_antigas(apps, schema_editor):
    Nota = apps.get_model('integracao', 'Nota')
    Inscricao = apps.get_model('integracao', 'Inscricao')
    Avaliacao = apps.get_model('integracao', 'Avaliacao')
    for nota in Nota.objects.all():
        inscricao, _ = Inscricao.objects.get_or_create(
            moodle_id=nota.aluno_sistema2_id,
            disciplina_id=nota.disciplina_id,
            defaults={'status': 'ativa'},
        )
        avaliacao, _ = Avaliacao.objects.get_or_create(
            disciplina_id=nota.disciplina_id,
            titulo='Nota migrada',
            defaults={'peso': 1, 'data': nota.data_lancamento.date()},
        )
        nota.inscricao = inscricao
        nota.avaliacao = avaliacao
        nota.save(update_fields=['inscricao', 'avaliacao'])


class Migration(migrations.Migration):

    dependencies = [
        ('integracao', '0002_alter_nota_disciplina'),
        ('sistema_1', '0006_pessoasuap'),
        ('sistema_2', '0005_alunomoodle'),
    ]

    operations = [
        migrations.RenameField(
            model_name='vinculacao',
            old_name='aluno_sistema1',
            new_name='suap',
        ),
        migrations.RenameField(
            model_name='vinculacao',
            old_name='aluno_sistema2',
            new_name='moodle',
        ),
        migrations.RenameField(
            model_name='nota',
            old_name='enviada_para_sistema1',
            new_name='enviada_para_suap',
        ),
        migrations.AlterModelOptions(
            name='vinculacao',
            options={'verbose_name': 'Vinculação', 'verbose_name_plural': 'Vinculações'},
        ),
        migrations.AddField(
            model_name='disciplina',
            name='vagas',
            field=models.PositiveIntegerField(default=0, verbose_name='Vagas'),
        ),
        migrations.AddField(
            model_name='disciplina',
            name='professor',
            field=models.ForeignKey(blank=True, limit_choices_to={'tipo': 'professor'}, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='disciplinas_lecionadas', to='sistema_1.pessoasuap', verbose_name='Professor responsável'),
        ),
        migrations.CreateModel(
            name='Avaliacao',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('titulo', models.CharField(max_length=100)),
                ('peso', models.DecimalField(decimal_places=2, default=1, max_digits=4, validators=[django.core.validators.MinValueValidator(0)])),
                ('data', models.DateField(blank=True, null=True)),
                ('disciplina', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='avaliacoes', to='integracao.disciplina')),
            ],
            options={
                'verbose_name': 'Avaliação',
                'verbose_name_plural': 'Avaliações',
                'ordering': ['data', 'titulo'],
                'constraints': [models.UniqueConstraint(fields=('disciplina', 'titulo'), name='avaliacao_unica_disciplina_titulo')],
            },
        ),
        migrations.CreateModel(
            name='Inscricao',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('data_matricula', models.DateTimeField(auto_now_add=True)),
                ('status', models.CharField(choices=[('ativa', 'Ativa'), ('trancada', 'Trancada'), ('concluida', 'Concluída'), ('cancelada', 'Cancelada')], default='ativa', max_length=15)),
                ('disciplina', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='inscricoes', to='integracao.disciplina')),
                ('moodle', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='inscricoes', to='sistema_2.alunomoodle')),
            ],
            options={
                'verbose_name': 'Inscrição',
                'verbose_name_plural': 'Inscrições',
                'ordering': ['-data_matricula'],
                'constraints': [models.UniqueConstraint(fields=('moodle', 'disciplina'), name='inscricao_unica_aluno_disciplina')],
            },
        ),
        migrations.AddField(
            model_name='nota',
            name='inscricao',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.CASCADE, related_name='notas', to='integracao.inscricao'),
        ),
        migrations.AddField(
            model_name='nota',
            name='avaliacao',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.CASCADE, related_name='notas', to='integracao.avaliacao'),
        ),
        migrations.RunPython(migrar_notas_antigas, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='nota',
            name='inscricao',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='notas', to='integracao.inscricao'),
        ),
        migrations.AlterField(
            model_name='nota',
            name='avaliacao',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='notas', to='integracao.avaliacao'),
        ),
        migrations.RemoveField(
            model_name='nota',
            name='aluno_sistema2',
        ),
        migrations.RemoveField(
            model_name='nota',
            name='disciplina',
        ),
        migrations.AlterField(
            model_name='vinculacao',
            name='suap',
            field=models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='vinculo', to='sistema_1.pessoasuap'),
        ),
        migrations.AlterField(
            model_name='vinculacao',
            name='moodle',
            field=models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='vinculo', to='sistema_2.alunomoodle'),
        ),
        migrations.AlterField(
            model_name='nota',
            name='valor',
            field=models.DecimalField(decimal_places=2, max_digits=5, validators=[django.core.validators.MinValueValidator(0), django.core.validators.MaxValueValidator(10)]),
        ),
    ]
