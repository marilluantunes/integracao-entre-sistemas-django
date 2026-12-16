from decimal import Decimal

from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand

from integracao.models import Avaliacao, Disciplina, Inscricao, Nota, Vinculacao
from sistema_1.models import PessoaSUAP
from sistema_2.models import AlunoMoodle


# cria os dados de demonstracao da api publicada, sem duplicar se rodar de novo
class Command(BaseCommand):
    help = 'Cria dados de demonstracao para a API publicada'

    def handle(self, *args, **options):
        # o login da api usa a matricula como usuario, igual ao fluxo de criar senha
        professor_user, _ = User.objects.get_or_create(
            username='2026001',
            defaults={'email': 'professor.demo@exemplo.com'},
        )
        professor_user.set_password('demo12345')
        professor_user.save()
        # sem o grupo, as permissoes de professor recusam o usuario
        grupo_professores, _ = Group.objects.get_or_create(name='Professores')
        professor_user.groups.add(grupo_professores)

        professor, _ = PessoaSUAP.objects.get_or_create(
            matricula='2026001',
            defaults={
                'user': professor_user,
                'nome': 'Professora Demonstracao',
                'email': 'professor.demo@exemplo.com',
                'cpf': '00000000001',
                'tipo': 'professor',
            },
        )

        aluno_user, _ = User.objects.get_or_create(
            username='2026002',
            defaults={'email': 'aluno.demo@exemplo.com'},
        )
        aluno_user.set_password('demo12345')
        aluno_user.save()
        grupo_alunos, _ = Group.objects.get_or_create(name='Alunos')
        aluno_user.groups.add(grupo_alunos)

        pessoa_aluno, _ = PessoaSUAP.objects.get_or_create(
            matricula='2026002',
            defaults={
                'user': aluno_user,
                'nome': 'Aluno Demonstracao',
                'email': 'aluno.demo@exemplo.com',
                'cpf': '00000000002',
                'tipo': 'aluno',
            },
        )

        aluno_moodle, _ = AlunoMoodle.objects.get_or_create(
            matricula='2026002',
            defaults={
                'user': aluno_user,
                'nome': 'Aluno Demonstracao',
                'email': 'aluno.demo@exemplo.com',
                'cpf': '00000000002',
            },
        )

        Vinculacao.objects.get_or_create(suap=pessoa_aluno, moodle=aluno_moodle)

        disciplina, _ = Disciplina.objects.get_or_create(
            codigo='BDD101',
            defaults={
                'nome': 'Banco de Dados',
                'carga_horaria': 60,
                'vagas': 30,
                'professor': professor,
            },
        )

        inscricao, _ = Inscricao.objects.get_or_create(
            moodle=aluno_moodle,
            disciplina=disciplina,
            defaults={'status': 'ativa'},
        )

        avaliacoes = [
            ('Prova 1', Decimal('1.00'), Decimal('8.50')),
            ('Prova 2', Decimal('2.00'), Decimal('9.50')),
        ]
        for titulo, peso, valor in avaliacoes:
            avaliacao, _ = Avaliacao.objects.get_or_create(
                disciplina=disciplina,
                titulo=titulo,
                defaults={'peso': peso},
            )
            Nota.objects.get_or_create(
                inscricao=inscricao,
                avaliacao=avaliacao,
                defaults={'valor': valor},
            )

        self.stdout.write(self.style.SUCCESS('Dados de demonstracao prontos.'))
