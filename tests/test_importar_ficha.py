"""Importação da ficha de empréstimos (tools/importar_ficha.py), sem openpyxl."""
import sys
import unittest
from datetime import date, datetime
from pathlib import Path

from tests import base  # noqa: F401  (aponta o banco para um temporário)

from sigbef import database

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from importar_ficha import importar  # noqa: E402


def bloco(nome, *linhas):
    return [("NOME DO ALUNO", "SÉRIE", "TURMA"), (nome, "1º", "A"),
            ("TÍTULO DO LIVRO", "REGISTRO", "DATA RETIRADA", "DATA DEVOLUÇÃO"), *linhas]


class TestImportarFicha(unittest.TestCase):
    def test_importa_e_nao_duplica(self):
        database.init_database()
        con = database.get_connection()
        self.addCleanup(con.close)
        self.addCleanup(con.rollback)
        livro = con.execute("INSERT INTO livro(titulo) VALUES ('t')").lastrowid
        for t in ("9001", "9002", "9003"):
            con.execute("INSERT INTO exemplar(livro_id, codigo_barras, numero_tombo)"
                        " VALUES (?, ?, ?)", (livro, "ficha" + t, t))
        abas = [("1º A", bloco(
            "Fulano de Teste",
            ("x", 9001, datetime(2026, 3, 2), datetime(2026, 3, 9)),
            ("x", "9.002", "26/02/26=1º/04/26", "1º/04/2026"),
            ("x", 9003, datetime(2026, 11, 3), None),
            ("x", None, datetime(2026, 3, 2), None),
            ("x", 9001, "12/999/2026", None),
            ("x", 9999, datetime(2026, 3, 2), None),
        ))]
        rodar = lambda: importar(abas, con, date(2026, 12, 16),
                                 lambda s: "hash", lambda c: None)
        conta, problemas = rodar()
        self.assertEqual(conta["alunos cadastrados"], 1)
        self.assertEqual(conta["empréstimos já devolvidos"], 2)
        self.assertEqual(conta["empréstimos em aberto"], 1)
        self.assertEqual(len(problemas), 4)  # 3 linhas ruins + o aberto a conferir

        linhas = con.execute(
            "SELECT e.status, p.data_prevista, p.data_devolucao FROM emprestimo p"
            " JOIN exemplar e ON e.id = p.exemplar_id"
            " WHERE e.livro_id = ? ORDER BY e.numero_tombo", (livro,)).fetchall()
        self.assertEqual([tuple(r) for r in linhas], [
            ("DISPONIVEL", "2026-03-09", "2026-03-09 12:00:00"),
            ("DISPONIVEL", "2026-04-01", "2026-04-01 12:00:00"),
            ("EMPRESTADO", "2026-12-23", None),  # aberto ganha prazo novo
        ])

        conta, _ = rodar()
        self.assertEqual(conta["alunos cadastrados"], 0)
        self.assertEqual(conta["já estavam no sistema (ou repetidos na ficha)"], 3)


if __name__ == "__main__":
    unittest.main()
