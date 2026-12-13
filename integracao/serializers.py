from rest_framework import serializers

from .models import Avaliacao, Disciplina, Inscricao, Nota, Vinculacao
from sistema_1.models import PessoaSUAP
from sistema_2.models import AlunoMoodle


class SolicitacaoAcessoSerializer(serializers.Serializer):
    #aluno fornece dados para a verificacao
    nome = serializers.CharField(max_length=100)
    email = serializers.EmailField()
    cpf = serializers.CharField(max_length=14)

    def validate_cpf(self, value):
        if not value.isdigit() or len(value) != 11:
            raise serializers.ValidationError("CPF deve conter 11 números")
        return value

    def validate(self, data):
        cpf_guarda = data['cpf']

        try:
            #verifica se aluno existe no sistema 1
            aluno_suap = PessoaSUAP.objects.get(cpf=cpf_guarda)
        except PessoaSUAP.DoesNotExist:
            raise serializers.ValidationError("CPF nao encontrado no Sistema 1")

        #verifica se ja possui cadastro no moodle
        if AlunoMoodle.objects.filter(matricula=aluno_suap.matricula).exists():
            raise serializers.ValidationError('Este CPF ja possui cadastro no moodle')

        #guarda o objeto do sistema 1 para usar depois
        data['aluno_suap'] = aluno_suap  #aluno_suap nao veio da requisisao , veio do banco de dados
        return data


class CriarSenhaSerializer(serializers.Serializer):
    #aluno cria sua senha para entrar no moodle
    cpf = serializers.CharField(max_length=14)
    senha = serializers.CharField(write_only=True)
    confirmar_senha = serializers.CharField(write_only=True)

    def validate(self, data):
        if data['senha'] != data['confirmar_senha']:
            raise serializers.ValidationError('As senhas nao sao iguais')
        return data


class LoginSerializer(serializers.Serializer):
    cpf = serializers.CharField(max_length=14)
    senha = serializers.CharField(write_only=True)

    def validate_cpf(self, value):
        if not value.isdigit() or len(value) != 11:
            raise serializers.ValidationError("CPF inválido, digite apenas números")
        return value


class DisciplinaSerializer(serializers.ModelSerializer):
    professor_nome = serializers.CharField(source='professor.nome', read_only=True)
    vagas_ocupadas = serializers.IntegerField(read_only=True)

    class Meta:
        model = Disciplina
        fields = [
            'id', 'nome', 'codigo', 'carga_horaria', 'vagas',
            'vagas_ocupadas', 'professor', 'professor_nome',
        ]


class VinculacaoSerializer(serializers.ModelSerializer):
    nome_aluno_s1 = serializers.CharField(source='suap.nome', read_only=True)
    matricula_aluno_s1 = serializers.CharField(source='suap.matricula', read_only=True)
    nome_aluno_s2 = serializers.CharField(source='moodle.nome', read_only=True)
    matricula_aluno_s2 = serializers.CharField(source='moodle.matricula', read_only=True)

    class Meta:
        model = Vinculacao
        fields = [
            'id', 'nome_aluno_s1', 'matricula_aluno_s1', 'nome_aluno_s2',
            'matricula_aluno_s2', 'suap', 'moodle',
            'data_vinculacao',
        ]
        read_only_fields = ['data_vinculacao']


class InscricaoSerializer(serializers.ModelSerializer):
    nome_aluno = serializers.CharField(source='moodle.nome', read_only=True)
    nome_disciplina = serializers.CharField(source='disciplina.nome', read_only=True)

    class Meta:
        model = Inscricao
        fields = [
            'id', 'nome_aluno', 'nome_disciplina', 'moodle',
            'disciplina', 'data_matricula', 'status',
        ]
        read_only_fields = ['data_matricula']

    def validate(self, data):
        # valida as vagas pelo model
        inscricao = Inscricao(**data)
        if self.instance:
            inscricao.pk = self.instance.pk
        inscricao.clean()
        return data


class AvaliacaoSerializer(serializers.ModelSerializer):
    nome_disciplina = serializers.CharField(source='disciplina.nome', read_only=True)

    class Meta:
        model = Avaliacao
        fields = ['id', 'nome_disciplina', 'disciplina', 'titulo', 'peso', 'data']


class NotaSerializer(serializers.ModelSerializer):
    nome_aluno = serializers.CharField(source='inscricao.moodle.nome', read_only=True)
    nome_disciplina = serializers.CharField(source='inscricao.disciplina.nome', read_only=True)
    titulo_avaliacao = serializers.CharField(source='avaliacao.titulo', read_only=True)

    class Meta:
        model = Nota
        fields = [
            'id', 'nome_aluno', 'nome_disciplina', 'titulo_avaliacao',
            'inscricao', 'avaliacao', 'valor', 'data_lancamento',
            'enviada_para_suap', 'data_envio',
        ]
        read_only_fields = ['data_envio', 'data_lancamento']

    def validate(self, data):
        inscricao = data.get('inscricao', getattr(self.instance, 'inscricao', None))
        avaliacao = data.get('avaliacao', getattr(self.instance, 'avaliacao', None))
        if inscricao and avaliacao and avaliacao.disciplina_id != inscricao.disciplina_id:
            raise serializers.ValidationError(
                'A avaliação não pertence à disciplina da inscrição.'
            )
        return data

    def validate_valor(self, value):
        if value < 0 or value > 10:
            raise serializers.ValidationError('Nota deve estar entre 0 e 10')
        return value


class BoletimSerializer(serializers.Serializer):
    aluno = serializers.SerializerMethodField()
    disciplinas = serializers.SerializerMethodField()

    def get_aluno(self, obj):
        return {
            'nome': obj.nome,
            'matricula': obj.matricula,
            'email': obj.email,
            'status': obj.status,
        }

    def get_disciplinas(self, obj):
        inscricoes = (
            obj.inscricoes.select_related('disciplina')
            .prefetch_related('notas__avaliacao')
        )
        disciplinas = []
        for inscricao in inscricoes:
            notas = [
                {
                    'avaliacao': nota.avaliacao.titulo,
                    'valor': float(nota.valor),
                    'peso': float(nota.avaliacao.peso),
                }
                for nota in inscricao.notas.all()
            ]
            soma_pesos = sum(n['peso'] for n in notas)
            media = (
                sum(n['valor'] * n['peso'] for n in notas) / soma_pesos
                if soma_pesos else 0
            )
            disciplinas.append({
                'id': inscricao.disciplina.id,
                'nome': inscricao.disciplina.nome,
                'codigo': inscricao.disciplina.codigo,
                'status_inscricao': inscricao.status,
                'notas': notas,
                'media': media,
            })

        return {
            'Lista de Disciplinas': disciplinas,
            'total de disciplinas': len(disciplinas),
        }
