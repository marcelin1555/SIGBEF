"""Testes de segurança: injeção de SQL, força bruta em paralelo, TLS do
e-mail e conexão parada na API."""
import ssl
import threading
import time
import unittest
from unittest.mock import MagicMock, patch

from tests.base import SigbefTestCase

from sigbef import api, auth, database, notificacoes, servicos
from sigbef.erros import RegraNegocioError
from sigbef.servicos import emprestimos


PAYLOADS = ["' OR '1'='1", "'; DROP TABLE usuario; --", "admin'--",
            '" OR ""="', "1) OR (1=1", "%' UNION SELECT senha_hash FROM usuario --"]


class TestInjecaoSQL(SigbefTestCase):
    def setUp(self):
        super().setUp()
        self.criar_usuario()
        self.criar_livro()

    def test_login_nao_aceita_sql(self):
        for p in PAYLOADS:
            self.assertIsNone(auth.autenticar(p, p), p)
            self.assertIsNone(auth.autenticar("aluno1", p), p)
            self.assertIsNone(auth.autenticar_por_codigo(p), p)
            self.assertIsNone(auth.sessao_app_valida(p), p)

    def test_buscas_tratam_sql_como_texto(self):
        for p in PAYLOADS:
            self.assertEqual(servicos.listar_livros(p), [], p)
            servicos.listar_usuarios(p)
            servicos.listar_auditoria(p)
            servicos.relatorio_circulacao(inicio=p, fim=p)
        self.assertEqual(len(servicos.listar_usuarios()), 1)
        self.assertEqual(len(servicos.listar_livros()), 1)


class TestRenovacaoEmParalelo(SigbefTestCase):
    def test_renovacoes_simultaneas_respeitam_o_limite(self):
        u = self.criar_usuario()
        self.criar_livro()
        with database.db_cursor() as cur:
            cur.execute("SELECT codigo_barras FROM exemplar LIMIT 1")
            codigo = cur.fetchone()[0]
        emp_id = servicos.realizar_emprestimo(
            codigo_exemplar=codigo, matricula_usuario="aluno1")["id"]
        database.set_config("LIMITE_RENOVACOES", "1")
        original = emprestimos._motivo_para_nao_renovar

        def lenta(cur, emp):
            motivo = original(cur, emp)
            time.sleep(0.3)  # alarga a janela entre conferir e gravar
            return motivo

        largada = threading.Barrier(5)
        aceitas = []

        def tentar():
            largada.wait()
            try:
                aceitas.append(servicos.renovar_emprestimo(
                    emp_id, validar_regras=True))
            except RegraNegocioError:
                pass

        with patch.object(emprestimos, "_motivo_para_nao_renovar", lenta):
            threads = [threading.Thread(target=tentar) for _ in range(5)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
        self.assertEqual(len(aceitas), 1)


class TestAuditoriaSemCredencial(SigbefTestCase):
    def test_cartao_recusado_nao_vai_inteiro_para_a_auditoria(self):
        for codigo in ("USR-SECRETO-98765", "1234"):
            self.assertIsNone(auth.autenticar_por_codigo(codigo))
            with database.db_cursor() as cur:
                cur.execute("SELECT detalhes FROM auditoria "
                            "WHERE acao = 'LOGIN_FALHA' ORDER BY id DESC")
                detalhes = cur.fetchone()[0]
            self.assertNotIn(codigo, detalhes)


class TestForcaBrutaEmParalelo(SigbefTestCase):
    def test_tentativas_simultaneas_respeitam_o_limite(self):
        self.criar_usuario()
        conferidas = []
        original = auth.verificar_senha
        auth._hash_fantasma()

        def lenta(senha, hash_armazenado):
            if hash_armazenado != auth._HASH_FANTASMA:
                conferidas.append(senha)
                time.sleep(0.3)  # alarga a janela entre conferir e gravar
            return original(senha, hash_armazenado)

        largada = threading.Barrier(20)

        def tentar(i):
            largada.wait()
            auth.autenticar("aluno1", f"chute{i}")

        with patch.object(auth, "verificar_senha", lenta):
            threads = [threading.Thread(target=tentar, args=(i,))
                       for i in range(20)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
        self.assertEqual(len(conferidas), 5)

    def test_acerto_continua_zerando_o_contador(self):
        self.criar_usuario()
        for _ in range(4):
            auth.autenticar("aluno1", "errada")
        self.assertIsNotNone(auth.autenticar("aluno1", "senha123"))
        with database.db_cursor() as cur:
            self.assertFalse(auth._conta_bloqueada(cur, 1))


class TestSMTP(SigbefTestCase):
    def setUp(self):
        super().setUp()
        database.set_config("SMTP_HOST", "smtp.exemplo.test")
        database.set_config("SMTP_USUARIO", "biblioteca")
        database.set_config("SMTP_SENHA", "teste")
        self.smtp = MagicMock()
        p = patch("sigbef.notificacoes.smtplib.SMTP", return_value=self.smtp)
        p.start()
        self.addCleanup(p.stop)

    def test_starttls_valida_o_certificado(self):
        self.smtp.has_extn.return_value = True
        with notificacoes._ConexaoSMTP():
            pass
        ctx = self.smtp.starttls.call_args.kwargs["context"]
        self.assertEqual(ctx.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(ctx.check_hostname)

    def test_nao_manda_senha_sem_criptografia(self):
        self.smtp.has_extn.return_value = False
        with self.assertRaises(RegraNegocioError):
            with notificacoes._ConexaoSMTP():
                pass
        self.smtp.login.assert_not_called()


class TestApi(unittest.TestCase):
    def test_conexao_parada_tem_prazo(self):
        self.assertIsNotNone(api._Handler.timeout)
        self.assertLessEqual(api._Handler.timeout, 30)


if __name__ == "__main__":
    unittest.main()
