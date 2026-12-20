import json

from django.contrib.auth.models import Group, User
from django.test import TestCase

from integracao.models import Avaliacao, Disciplina, Inscricao, Nota, Vinculacao
from sistema_1.models import PessoaSUAP
from sistema_2.models import AlunoMoodle


# testes do fluxo completo suap-moodle, convertidos do roteiro manual
class FluxoSuapMoodleTests(TestCase):
    def setUp(self):
        self.prof_suap = PessoaSUAP.objects.create(
            nome="Profa. Helena Prado", email="helena@suap.edu",
            cpf="11111111111", matricula="P001", tipo="professor",
        )
        self.aluno_suap = PessoaSUAP.objects.create(
            nome="Maria Luiza Antunes", email="", cpf="22222222222",
            matricula="2025001", tipo="aluno",
        )
        PessoaSUAP.objects.create(
            nome="Joao Pedro Silva", email="joao@suap.edu",
            cpf="33333333333", matricula="2025002", tipo="aluno",
        )
        self.disc = Disciplina.objects.create(
            nome="Banco de Dados", codigo="BD01", carga_horaria=60,
            vagas=1, professor=self.prof_suap,
        )
        self.disc2 = Disciplina.objects.create(
            nome="Redes", codigo="RD01", carga_horaria=40,
            vagas=30, professor=self.prof_suap,
        )
        self.prof_user = User.objects.create_user(username="P001", password="prof12345")
        grupo_prof, _ = Group.objects.get_or_create(name="Professores")
        self.prof_user.groups.add(grupo_prof)
        self.prof_suap.user = self.prof_user
        self.prof_suap.save()
        self.func_user = User.objects.create_user(username="F001", password="func12345")
        grupo_func, _ = Group.objects.get_or_create(name="Funcionários")
        self.func_user.groups.add(grupo_func)

    def post_json(self, url, dados, usuario=None):
        if usuario is not None:
            self.client.force_login(usuario)
        return self.client.post(url, json.dumps(dados), content_type="application/json")

    def criar_conta_aluna(self):
        resposta = self.post_json(
            "/api/solicitar-acesso-moodle/",
            {"cpf": "22222222222", "email": "maria@exemplo.com", "nome": "Maria Luiza Antunes"},
        )
        self.assertEqual(resposta.status_code, 200)
        resposta = self.post_json(
            "/api/criar-senha/",
            {"cpf": "22222222222", "senha": "senha12345", "confirmar_senha": "senha12345"},
        )
        self.assertEqual(resposta.status_code, 201)
        return AlunoMoodle.objects.get(cpf="22222222222")

    def preparar_boletim(self):
        aluno = self.criar_conta_aluna()
        resposta = self.post_json(
            "/api/inscricoes/", {"moodle": aluno.id, "disciplina": self.disc.id},
            usuario=self.func_user,
        )
        self.assertEqual(resposta.status_code, 201)
        inscricao = Inscricao.objects.get(moodle=aluno, disciplina=self.disc)
        prova = Avaliacao.objects.create(disciplina=self.disc, titulo="Prova 1", peso=2, data="2026-12-10")
        trabalho = Avaliacao.objects.create(disciplina=self.disc, titulo="Trabalho final", peso=3, data="2026-12-20")
        Nota.objects.create(inscricao=inscricao, avaliacao=prova, valor=8)
        Nota.objects.create(inscricao=inscricao, avaliacao=trabalho, valor=10)
        return aluno, inscricao, prova

    def test_cadastro_cria_espelho_vinculacao_e_grupo(self):
        aluno = self.criar_conta_aluna()
        self.assertEqual(aluno.nome, "Maria Luiza Antunes")
        self.assertTrue(Vinculacao.objects.filter(suap=self.aluno_suap, moodle=aluno).exists())
        self.aluno_suap.refresh_from_db()
        self.assertEqual(self.aluno_suap.email, "maria@exemplo.com")
        self.assertIsNotNone(self.aluno_suap.user)
        self.assertTrue(self.aluno_suap.user.groups.filter(name="Alunos").exists())

    def test_login_atualiza_ultimo_acesso(self):
        aluno = self.criar_conta_aluna()
        resposta = self.post_json("/api/login-moodle/", {"cpf": "22222222222", "senha": "senha12345"})
        self.assertEqual(resposta.status_code, 200)
        aluno.refresh_from_db()
        self.assertIsNotNone(aluno.ultimo_acesso)

    def test_vagas_recusam_segunda_inscricao(self):
        self.preparar_boletim()
        outro_user = User.objects.create_user(username="2025002", password="x12345678")
        outro = AlunoMoodle.objects.create(
            user=outro_user, nome="Joao Pedro Silva", email="joao@suap.edu",
            matricula="2025002", cpf="33333333333",
        )
        resposta = self.post_json(
            "/api/inscricoes/", {"moodle": outro.id, "disciplina": self.disc.id}, usuario=self.func_user
        )
        self.assertEqual(resposta.status_code, 400)

    def test_professor_cria_avaliacao_e_notas_invalidas_sao_recusadas(self):
        aluno, inscricao, prova = self.preparar_boletim()
        resposta = self.post_json(
            "/api/avaliacoes/",
            {"disciplina": self.disc2.id, "titulo": "Prova de Redes", "peso": 1, "data": "2026-12-11"},
            usuario=self.prof_user,
        )
        self.assertEqual(resposta.status_code, 201)
        outra = Avaliacao.objects.get(titulo="Prova de Redes")
        resposta = self.post_json(
            "/api/notas/", {"inscricao": inscricao.id, "avaliacao": outra.id, "valor": 7}, usuario=self.prof_user
        )
        self.assertEqual(resposta.status_code, 400)
        resposta = self.post_json(
            "/api/notas/", {"inscricao": inscricao.id, "avaliacao": prova.id, "valor": 11}, usuario=self.prof_user
        )
        self.assertEqual(resposta.status_code, 400)

    def test_boletim_calcula_media_ponderada(self):
        aluno, _, _ = self.preparar_boletim()
        self.client.force_login(self.prof_user)
        resposta = self.client.get(f"/api/boletim/{aluno.id}/?format=json")
        self.assertEqual(resposta.status_code, 200)
        media = resposta.json()["disciplinas"]["Lista de Disciplinas"][0]["media"]
        self.assertAlmostEqual(media, 9.2, places=3)

    def test_aluno_nao_cria_avaliacao(self):
        self.preparar_boletim()
        self.aluno_suap.refresh_from_db()
        resposta = self.post_json(
            "/api/avaliacoes/",
            {"disciplina": self.disc.id, "titulo": "Prova do aluno", "peso": 1, "data": "2026-12-15"},
            usuario=self.aluno_suap.user,
        )
        self.assertEqual(resposta.status_code, 403)

    def test_inscricao_trancada_mantem_notas_no_boletim(self):
        aluno, inscricao, _ = self.preparar_boletim()
        inscricao.status = "trancada"
        inscricao.save()
        self.client.force_login(self.prof_user)
        resposta = self.client.get(f"/api/boletim/{aluno.id}/?format=json")
        self.assertEqual(resposta.status_code, 200)
        notas = resposta.json()["disciplinas"]["Lista de Disciplinas"][0]["notas"]
        self.assertEqual(len(notas), 2)

    def test_health_responde_sem_login(self):
        resposta = self.client.get("/health/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["status"], "ok")

    def test_boletim_exige_login_e_respeita_dono(self):
        aluno, _, _ = self.preparar_boletim()
        self.client.logout()
        resposta = self.client.get(f"/api/boletim/{aluno.id}/?format=json")
        self.assertEqual(resposta.status_code, 403)
        self.aluno_suap.refresh_from_db()
        self.client.force_login(self.aluno_suap.user)
        resposta = self.client.get(f"/api/boletim/{aluno.id}/?format=json")
        self.assertEqual(resposta.status_code, 200)
        outro_user = User.objects.create_user(username="outro", password="x12345678")
        outro = AlunoMoodle.objects.create(
            user=outro_user, nome="Outro Aluno", email="outro@exemplo.com",
            matricula="2025003", cpf="44444444444",
        )
        resposta = self.client.get(f"/api/boletim/{outro.id}/?format=json")
        self.assertEqual(resposta.status_code, 403)
