"""Passa a ficha de empréstimos em planilha para o banco do SIGBEF.

    python tools/importar_ficha.py ficha.xlsx sigbef.db             # prévia, não grava nada
    python tools/importar_ficha.py ficha.xlsx sigbef.db --aplicar   # backup e depois grava

Precisa do openpyxl (pip install openpyxl). Feche o SIGBEF antes de aplicar.
Pode rodar de novo: o que já está no banco é pulado.

Da ficha só entram nome e turma; endereço e telefone não são lidos. O
relatório "_conferir.csv" traz aba, linha e tombo, sem nome de aluno.
"""
import csv
import os
import re
import secrets
import sqlite3
import sys
import unicodedata
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path


def normalizar(texto) -> str:
    s = unicodedata.normalize("NFKD", str(texto or "").casefold())
    return " ".join("".join(c for c in s if not unicodedata.combining(c)).split())


def ler_data(texto: str):
    m = re.fullmatch(r"(\d{1,2})[º°o]?/(\d{1,2})/(\d{2}|\d{4})\.?", texto.strip())
    if not m:
        return None
    d, mes, ano = map(int, m.groups())
    try:
        return date(ano + 2000 if ano < 100 else ano, mes, d)
    except ValueError:
        return None


def ler_retirada(valor):
    """(retirada, prazo anotado ou None). A ficha usa '26/02/26=04/03/26'."""
    if isinstance(valor, datetime):
        return valor.date(), None
    partes = str(valor or "").split("=")
    datas = [ler_data(p) for p in partes]
    if len(partes) > 2 or None in datas:
        return None, None
    return datas[0], (datas[1] if len(datas) == 2 else None)


def ler_tombo(valor):
    if isinstance(valor, int):
        return str(valor)
    s = str(valor or "").strip()
    if isinstance(valor, str) and re.fullmatch(r"\d+|\d{1,3}\.\d{3}", s):
        return s.replace(".", "")
    return None


def linhas_da_ficha(abas):
    """Gera (aba, nº da linha, nome, tombo, retirada, devolução), valores crus."""
    for aba, linhas in abas:
        nome, espera_nome, na_tabela = None, False, False
        for n, linha in enumerate(linhas, 1):
            c = list(linha) + [None] * 4
            a = normalizar(c[0])
            if a.startswith("nome do aluno"):
                nome, espera_nome, na_tabela = None, True, False
            elif normalizar(c[1]) == "registro":
                espera_nome, na_tabela = False, True
            elif espera_nome and a:
                nome, espera_nome = " ".join(str(c[0]).split()), False
            elif na_tabela and any(v not in (None, "") for v in c[:4]):
                yield aba.strip(), n, nome, c[1], c[2], c[3]


def importar(abas, con, hoje, gerar_hash, gerar_cartao):
    """Insere na transação aberta de `con`; quem chama decide commit ou rollback."""
    cfg = dict(con.execute("SELECT chave, valor FROM configuracao"))
    prazo = timedelta(days=int(cfg.get("PRAZO_ALUNO_DIAS") or 7))
    exemplares = {}
    for id_, tombo, status in con.execute(
            "SELECT id, numero_tombo, status FROM exemplar WHERE numero_tombo IS NOT NULL"):
        exemplares.setdefault(tombo.strip(), []).append([id_, status])
    alunos = {}
    for id_, nome in con.execute("SELECT id, nome FROM usuario WHERE perfil = 'ALUNO'"):
        alunos.setdefault(normalizar(nome), []).append(id_)
    existentes = {}
    for ex, quando in con.execute("SELECT exemplar_id, date(data_emprestimo) FROM emprestimo"):
        existentes.setdefault(ex, []).append(date.fromisoformat(quando))

    conta, problemas, validas = Counter(), [], []
    for aba, n, nome, v_tombo, v_retirada, v_devolucao in linhas_da_ficha(abas):
        conta["linhas na ficha"] += 1
        tombo = ler_tombo(v_tombo)
        retirada, anotado = ler_retirada(v_retirada)
        devolucao, sobra = ler_retirada(v_devolucao)
        achados = exemplares.get(tombo, [])
        if not nome:
            motivo = "bloco sem nome de aluno"
        elif v_tombo in (None, ""):
            motivo = "sem número de registro"
        elif not tombo:
            motivo = "registro em formato estranho"
        elif not retirada or retirada.year != hoje.year or retirada > hoje:
            motivo = "data de retirada vazia, ilegível ou fora do ano"
        elif v_devolucao not in (None, "") and (not devolucao or sobra):
            motivo = "data de devolução ilegível"
        elif devolucao and not retirada <= devolucao <= hoje:
            motivo = "devolução antes da retirada ou no futuro"
        elif anotado and anotado < retirada:
            motivo = "prazo anotado antes da retirada"
        elif not achados:
            motivo = "registro não existe no acervo do sistema"
        elif len(achados) > 1:
            motivo = "registro repetido no acervo do sistema"
        elif len(alunos.get(normalizar(nome), [])) > 1:
            motivo = "há mais de um aluno com esse nome no sistema"
        else:
            validas.append((retirada, aba, n, nome, tombo, achados[0], devolucao, anotado))
            continue
        problemas.append((aba, n, tombo or "", motivo))

    validas.sort(key=lambda v: v[:3])
    ultima = {v[4]: v[0] for v in validas}
    for retirada, aba, n, nome, tombo, ex, devolucao, anotado in validas:
        datas = existentes.setdefault(ex[0], [])
        if any(abs((d - retirada).days) <= 3 for d in datas):
            conta["já estavam no sistema (ou repetidos na ficha)"] += 1
            continue
        if not devolucao:
            if ultima[tombo] > retirada:
                problemas.append((aba, n, tombo, "sem devolução, mas o livro saiu de novo depois"))
                continue
            if ex[1] != "DISPONIVEL":
                problemas.append((aba, n, tombo, f"sem devolução, e o exemplar está {ex[1]} no sistema"))
                continue
        chave = normalizar(nome)
        if chave not in alunos:
            conta["alunos cadastrados"] += 1
            matricula = f"FICHA-{secrets.token_hex(4).upper()}"
            cur = con.execute(
                "INSERT INTO usuario(nome, matricula, turma, perfil, senha_hash, codigo_barras)"
                " VALUES (?, ?, ?, 'ALUNO', ?, ?)",
                (nome, matricula, aba, gerar_hash(secrets.token_urlsafe(16)), gerar_cartao(con)))
            alunos[chave] = [cur.lastrowid]
        prevista = anotado or retirada + prazo
        if devolucao:
            conta["empréstimos já devolvidos"] += 1
        else:
            conta["empréstimos em aberto"] += 1
            problemas.append((aba, n, tombo, "ENTRA EM ABERTO: conferir se o livro está mesmo fora da estante"))
            # prazo novo: ninguém pode nascer atrasado por causa da migração
            prevista = max(prevista, hoje + prazo)
            con.execute("UPDATE exemplar SET status = 'EMPRESTADO' WHERE id = ?", (ex[0],))
            ex[1] = "EMPRESTADO"
        con.execute(
            "INSERT INTO emprestimo(exemplar_id, usuario_id, data_emprestimo,"
            " data_prevista, data_devolucao) VALUES (?, ?, ?, ?, ?)",
            (ex[0], alunos[chave][0], f"{retirada} 12:00:00", prevista.isoformat(),
             f"{devolucao} 12:00:00" if devolucao else None))
        datas.append(retirada)

    con.execute("INSERT INTO auditoria(acao, detalhes) VALUES ('IMPORTACAO_FICHA', ?)",
                ("; ".join(f"{k}={v}" for k, v in conta.items()),))
    return conta, problemas


def main():
    args = [a for a in sys.argv[1:] if a != "--aplicar"]
    aplicar = "--aplicar" in sys.argv
    if len(args) != 2:
        sys.exit(__doc__)
    planilha, banco = Path(args[0]), Path(args[1]).resolve()
    if not banco.is_file():
        sys.exit(f"Banco não encontrado: {banco}")

    os.environ["SIGBEF_DB_PATH"] = str(banco)
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    import openpyxl
    from sigbef.auth import gerar_hash
    from sigbef.barcode_util import gerar_codigo_usuario
    from sigbef.servicos.comum import _codigo_barras_unico

    wb = openpyxl.load_workbook(planilha, data_only=True, read_only=True)
    abas = [(ws.title, list(ws.iter_rows(max_col=4, values_only=True))) for ws in wb]
    wb.close()

    con = sqlite3.connect(banco, timeout=10)
    if aplicar:
        copia = banco.with_name(f"{banco.stem}_antes_da_ficha_{datetime.now():%Y%m%d_%H%M%S}.db")
        destino = sqlite3.connect(copia)
        con.backup(destino)
        destino.close()
        print(f"Backup: {copia}")
    try:
        con.execute("BEGIN IMMEDIATE")
        conta, problemas = importar(
            abas, con, date.today(), gerar_hash,
            lambda c: _codigo_barras_unico(c.cursor(), "usuario", gerar_codigo_usuario))
        con.commit() if aplicar else con.rollback()
    finally:
        con.close()  # sem commit, o SQLite desfaz tudo

    for k, v in conta.items():
        print(f"{v:5}  {k}")
    print(f"\n{len(problemas)} linhas para olhar:")
    for motivo, v in Counter(p[3] for p in problemas).most_common():
        print(f"{v:5}  {motivo}")
    relatorio = planilha.with_name(planilha.stem + "_conferir.csv")
    with open(relatorio, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["aba", "linha", "registro", "o que conferir"])
        w.writerows(problemas)
    print(f"\nLista: {relatorio}")
    print("GRAVADO." if aplicar else "PRÉVIA: nada foi gravado. Para gravar, repita com --aplicar.")


if __name__ == "__main__":
    main()
