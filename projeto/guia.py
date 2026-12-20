from rest_framework.decorators import api_view
from rest_framework.response import Response


# rota de saude para monitoramento: responde sem login se a api esta no ar
@api_view(['GET'])
def health(request, format=None):
    return Response({"status": "ok"})


@api_view(['GET'])
def guia_api(request, format=None):

    base_url = request.build_absolute_uri('/')[:-1]

    return Response({
        "GUIA DE USO DA API": {
            "descricao": "Esta API integra dois sistemas acadêmicos (SUAP e Moodle). "
                         "Abaixo está o fluxo recomendado de utilização e os endpoints disponíveis.",
            "documentacao_tecnica": f"{base_url}/api/docs/",
            "area_admin": f"{base_url}/admin/",
            "observacao": "Para detalhes técnicos completos dos endpoints, consulte a documentação gerada automaticamente.",

        },

        "INFORMACOES GERAIS": {
            "status": "EM DESENVOLVIMENTO",
            "ultima_atualizacao": "Dezembro/2026",
            "novidades": "Inscrições com controle de vagas, avaliações definidas pelo professor com peso, "
                         "boletim com média ponderada e acesso protegido por login."
        },

        "COMO FUNCIONA O SISTEMA": {
            "etapa_1": "Um funcionário cadastra a pessoa no SUAP, com o tipo dela (aluno, professor ou funcionario).",
            "etapa_2": "O aluno solicita acesso ao Moodle utilizando seu CPF; a API confere se ele existe no SUAP e se ainda não tem conta no Moodle.",
            "etapa_3": "Após validação, o aluno cria sua senha. A API cria o usuário, atribui o grupo do tipo, espelha o aluno no Moodle e cria a vinculação.",
            "etapa_4": "O aluno realiza login para acessar o sistema.",
            "etapa_5": "Funcionários matriculam alunos em disciplinas (inscrições, com controle de vagas).",
            "etapa_6": "O professor responsável define as avaliações da disciplina (título, peso e data) e lança as notas de cada inscrição.",
            "etapa_7": "O aluno consulta seu boletim, com a média ponderada por disciplina."
        },

        "SOBRE AS VINCULACOES": {
            "descricao": "Vinculação entre a pessoa do SUAP (Sistema 1) e o aluno do Moodle (Sistema 2)",
            "quando_ocorre": "A vinculação é realizada AUTOMATICAMENTE durante o fluxo de cadastro do aluno (etapa de criação de senha).",
            "endpoint_manual": f"{base_url}/api/vinculacoes/",
            "uso_endpoint_manual": "Este endpoint existe apenas para consulta ou correções manuais. Para o fluxo normal, a vinculação acontece automaticamente.",
            "observacao": "O sistema mantém um relacionamento OneToOne, garantindo que cada pessoa do SUAP esteja vinculada a um único aluno do Moodle."
        },

        "SOBRE INSCRICOES E NOTAS": {
            "inscricao": "Matrícula do aluno na disciplina. Tem status (ativa, trancada, concluida, cancelada) e guarda o histórico de notas daquela matrícula.",
            "vagas": "Cada disciplina tem um limite de vagas; inscrições ativas ocupam vaga, trancadas liberam.",
            "avaliacao": "Quem define as avaliações é o professor de cada disciplina: título, peso e data.",
            "nota": "Nota de uma inscrição em uma avaliação, de 0 a 10. A avaliação precisa pertencer à disciplina da inscrição.",
            "media": "O boletim calcula a média ponderada: soma(nota x peso) / soma(peso)."
        },

        "PERFIS DE ACESSO": {
            "funcionario": {
                "descricao": "Gerencia o sistema acadêmico. Cadastra pessoas no SUAP (alunos, professores e funcionários), disciplinas e inscrições.",
                "endpoints": {
                    "pessoas_suap": f"{base_url}/api/sistema-1/",
                    "disciplinas": f"{base_url}/api/disciplinas/",
                    "inscricoes": f"{base_url}/api/inscricoes/",
                    "vinculacoes": f"{base_url}/api/vinculacoes/"
                }
            },
            "professor": {
                "descricao": "Define as avaliações das suas disciplinas e lança notas.",
                "permissao": "Acesso aos endpoints de avaliações e notas, e ao boletim dos alunos.",
                "endpoints": {
                    "avaliacoes": f"{base_url}/api/avaliacoes/",
                    "notas": f"{base_url}/api/notas/",
                    "boletim": f"{base_url}/api/boletim/<id>/"
                }
            },
            "superusuario": {
                "descricao": "Acesso administrativo completo.",
                "permissao": "Pode lançar notas, visualizar registros e acessar todas as áreas do sistema.",
                "endpoints": {
                    "area_funcionario": f"{base_url}/api/sistema-1/",
                    "notas": f"{base_url}/api/notas/",
                    "vinculacoes": f"{base_url}/api/vinculacoes/"
                }
            },
            "aluno": {
                "descricao": "Pode solicitar acesso, criar senha, realizar login e consultar o próprio boletim.",
                "observacao": "O boletim exige login: cada aluno só vê o seu.",
                "endpoints": {
                    "solicitar_acesso": f"{base_url}/api/solicitar-acesso-moodle/",
                    "criar_senha": f"{base_url}/api/criar-senha/",
                    "login": f"{base_url}/api/login-moodle/",
                    "boletim": f"{base_url}/api/boletim/<id>/"
                }
            }
        },

    })
