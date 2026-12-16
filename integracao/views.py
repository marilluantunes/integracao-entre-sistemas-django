from django.contrib.auth import authenticate, login
from django.contrib.auth.models import Group, User
from django.utils import timezone
from rest_framework import generics, status, viewsets
from rest_framework.renderers import BrowsableAPIRenderer, JSONRenderer
from rest_framework.response import Response
from rest_framework.reverse import reverse

from sistema_1.models import PessoaSUAP
from sistema_2.models import AlunoMoodle

from .models import Avaliacao, Disciplina, Inscricao, Nota, Vinculacao
from .permissions import PermissaoBase, PermissaoProfessor
from .serializers import (
    AvaliacaoSerializer,
    BoletimSerializer,
    CriarSenhaSerializer,
    DisciplinaSerializer,
    InscricaoSerializer,
    LoginSerializer,
    NotaSerializer,
    SolicitacaoAcessoSerializer,
    VinculacaoSerializer,
)


# primeira etapa , verificar se cpf existe no sistema 1
class VerificarCpfView(generics.GenericAPIView):
    serializer_class = SolicitacaoAcessoSerializer
    renderer_classes = [BrowsableAPIRenderer, JSONRenderer]

    def get(self, request):
        return Response(self.get_serializer().data)

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            return Response({'erro': serializer.errors}, status=400)

        dados = serializer.validated_data #dados validados pelo serializer

        #salvando dados na sessao do usuario especifico , pode ser usado em outras classes, outras views,  outras requisicoes
        request.session['cpf'] = dados['cpf']
        request.session['email'] = dados['email']
        request.session['nome'] = dados['nome']
        request.session['aluno_suap_id'] = dados['aluno_suap'].id

        criar_senha_url = reverse('criar-senha', request=request) #gera o link para criar a senha

        return Response({
            'sucesso': True,
            'mensagem': 'CPF verificado! Agora crie uma senha.',
            'matricula': dados['aluno_suap'].matricula,
            'nome': dados['aluno_suap'].nome,
            'proximo_passo': {
                'acao': 'Crie uma senha para finalizar o cadastro no Moodle, clique no link abaixo',
                'url': criar_senha_url,
            },
        })

    def get_view_name(self):
        return "Solicitar Acesso ao Moodle"


class CriarSenhaView(generics.GenericAPIView):
    serializer_class = CriarSenhaSerializer
    renderer_classes = [BrowsableAPIRenderer, JSONRenderer]

    def get(self, request):
        serializer = self.get_serializer()
        return Response(serializer.data)

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {'Erro': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # valida os dados
        dados = serializer.validated_data #usa os dados ja validados, nao pegos do request

        # pega os dados da sessão da view de verificar o cpf
        cpf_sessao = request.session.get('cpf')
        email_sessao = request.session.get('email')
        aluno_suap_id = request.session.get('aluno_suap_id')

        # verifica se sessão é válida
        if not all([cpf_sessao, email_sessao, aluno_suap_id]):
            return Response(
                {'erro': 'Sessão expirada. Faça a verificação do CPF novamente.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # verifica se é o mesmo CPF
        if cpf_sessao != dados['cpf']:
            return Response(
                {'erro': 'CPF não corresponde ao validado na verificação.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            # busca aluno no SUAP
            aluno_suap = PessoaSUAP.objects.get(id=aluno_suap_id)

            # atualiza email no SUAP
            if not aluno_suap.email:
                aluno_suap.email = email_sessao
                aluno_suap.save()

            # cria usuario no Django
            user = User.objects.create_user(
                username=aluno_suap.matricula,
                email=email_sessao,
                password=dados['senha'],
                first_name=aluno_suap.nome.split()[0],
            )

            # adiciona ao grupo do tipo
            grupo_por_tipo = {
                'aluno': 'Alunos',
                'professor': 'Professores',
                'funcionario': 'Funcionários',
            }
            grupo, _ = Group.objects.get_or_create(
                name=grupo_por_tipo.get(aluno_suap.tipo, 'Alunos')
            )
            user.groups.add(grupo)

            # liga a pessoa ao User
            aluno_suap.user = user
            aluno_suap.save(update_fields=['user'])

            # cria aluno no Moodle
            aluno_moodle = AlunoMoodle.objects.create(
                user=user,
                nome=aluno_suap.nome,
                email=email_sessao,
                matricula=aluno_suap.matricula,
                cpf=aluno_suap.cpf,
                status='ativo',
            )

            # cria vinculação
            Vinculacao.objects.create(
                suap=aluno_suap,
                moodle=aluno_moodle,
            )

            # limpa sessão
            request.session.flush()

            return Response({
                'sucesso': True,
                'mensagem': 'Cadastro realizado com sucesso!',
                'email_utilizado': email_sessao,
                'Proximo Passo': {
                    'acao': 'Faça login no Moodle!!, clique no link',
                },
                'grupo': grupo.name,
            }, status=status.HTTP_201_CREATED)

        except PessoaSUAP.DoesNotExist:
            return Response(
                {'erro': 'Aluno não encontrado no sistema 1 (SUAP)'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as e:
            return Response(
                {'erro': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer
    renderer_classes = [BrowsableAPIRenderer, JSONRenderer]

    def get(self, request):
        serializer = self.get_serializer()
        return Response(serializer.data)

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {'erro': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        dados = serializer.validated_data
        cpf = dados['cpf']
        senha = dados['senha']

        try:
            # tenta buscar aluno no sistema 2 com o mesmo cpf
            aluno = AlunoMoodle.objects.get(cpf=cpf)
            #verififcacao de cpf e senha
            user = authenticate(username=aluno.matricula, password=senha)

            if user:
                # cria a sessao para o boletim reconhecer o aluno logado
                login(request, user)
                aluno.ultimo_acesso = timezone.now()
                aluno.save(update_fields=['ultimo_acesso'])

                boletim_url = reverse('boletim', args=[aluno.id], request=request)
                return Response({
                    'sucesso': True,
                    'aluno': {
                        'id': aluno.id,
                        'nome': aluno.nome,
                        'matricula': aluno.matricula,
                        'email': aluno.email,
                        'status': aluno.status,
                    },
                    'links': {
                        'boletim': boletim_url,
                    },
                })

            return Response(
                {'erro': 'cpf ou senha inválidos'},
                status=status.HTTP_404_NOT_FOUND,
            )

        except AlunoMoodle.DoesNotExist:
            return Response(
                {'erro': 'Aluno nao cadastrado'},
                status=status.HTTP_404_NOT_FOUND,
            )


class VinculacaoViewSet(viewsets.ModelViewSet):
    #crud de vinculacoes
    queryset = Vinculacao.objects.all().order_by('-data_vinculacao')
    serializer_class = VinculacaoSerializer
    permission_classes = [PermissaoBase]


class DisciplinaViewSet(viewsets.ModelViewSet):
    #crud de disciplinas
    queryset = Disciplina.objects.all().order_by('nome')
    serializer_class = DisciplinaSerializer
    permission_classes = [PermissaoBase]


class InscricaoViewSet(viewsets.ModelViewSet):
    # crud de inscricoes
    queryset = Inscricao.objects.all().order_by('-data_matricula')
    serializer_class = InscricaoSerializer
    permission_classes = [PermissaoBase]


class AvaliacaoViewSet(viewsets.ModelViewSet):
    # crud de avaliações
    queryset = Avaliacao.objects.all().order_by('data', 'titulo')
    serializer_class = AvaliacaoSerializer
    permission_classes = [PermissaoProfessor]


class NotaViewSet(viewsets.ModelViewSet):
    # crud de notas - professores
    queryset = Nota.objects.all().order_by('-data_lancamento')
    serializer_class = NotaSerializer
    permission_classes = [PermissaoProfessor]


class BoletimView(generics.GenericAPIView):
    serializer_class = BoletimSerializer
    queryset = AlunoMoodle.objects.all()
    renderer_classes = [BrowsableAPIRenderer, JSONRenderer]
    permission_classes = [PermissaoBase]

    def get(self, request, pk):
        aluno = self.get_object()
        # aluno so ve o proprio boletim; professor, funcionario e superuser veem qualquer um
        user = request.user
        eh_dono = aluno.user_id == user.id
        eh_equipe = user.is_superuser or user.groups.filter(
            name__in=['Professores', 'Funcionários']
        ).exists()
        if not (eh_dono or eh_equipe):
            return Response(
                {'erro': 'Você só pode ver o seu próprio boletim.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = self.get_serializer(aluno)
        return Response(serializer.data)
