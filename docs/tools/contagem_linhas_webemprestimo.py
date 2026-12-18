#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Quantidade de linhas — Web Emprestimo Contab (PFC-98).

Executa o "Prompt 2 — Contagem de linhas" de
`docs/FUNCEF Contagem WebEmprestimo Prompts.md` (PFC-95/PFC-96): conta as linhas
de código do módulo FUNCEF.WebEmprestimo, cada linha uma única vez.

Lê SOMENTE a pasta de origem informada. Grava (ou confere) na pasta de saída:
  quantidade-linhas-webemprestimo.html
  quantidade-linhas-webemprestimo-arquivos.csv

Uso (na raiz do repositório):
  python3 -B docs/tools/contagem_linhas_webemprestimo.py \
      "Módulos Contab-Emprestimo/FUNCEF.WebEmprestimo" docs1/recontagem-emprestimo-contab --write
  python3 -B docs/tools/contagem_linhas_webemprestimo.py \
      "Módulos Contab-Emprestimo/FUNCEF.WebEmprestimo" docs1/recontagem-emprestimo-contab --check
"""
import argparse
import csv
import datetime
import hashlib
import html
import io
import os
import re
import sys
import urllib.parse
from collections import OrderedDict, defaultdict

HTML_NAME = "quantidade-linhas-webemprestimo.html"
CSV_NAME = "quantidade-linhas-webemprestimo-arquivos.csv"
SLN_NAME = "FUNCEF.WebEmprestimo.sln"
PASTA_ROTULO = "Módulos Contab-Emprestimo/FUNCEF.WebEmprestimo"
IGNORAR_DIRS = {".git", "bin", "obj", "packages", "node_modules"}
PFC20_LINHAS, PFC20_ARQUIVOS = 83431, 604

# ---------------------------------------------------------------- extensões
CODIGO = OrderedDict([
    (".cs", ("csharp", "C# (.NET Framework 4.8; 1 projeto legado em 4.6)")),
    (".aspx", ("markup", "ASP.NET Web Forms — página")),
    (".master", ("markup", "ASP.NET Web Forms — master page")),
    (".ascx", ("markup", "ASP.NET Web Forms — controle de usuário")),
    (".ashx", ("markup", "ASP.NET Web Forms — handler")),
    (".asax", ("markup", "ASP.NET — aplicação")),
    (".svc", ("markup", "Serviço WCF (diretiva do serviço)")),
    (".asmx", ("markup", "Serviço web ASMX (diretiva do serviço)")),
    (".sql", ("sql", "Oracle — script SQL/PL-SQL")),
    (".js", ("js", "JavaScript")),
    (".ts", ("js", "TypeScript")),
    (".css", ("css", "CSS")),
    (".htm", ("markup", "HTML")),
    (".html", ("markup", "HTML")),
    (".bat", ("bat", "Script Batch de instalação")),
    (".ps1", ("ps1", "Script PowerShell de diagnóstico")),
])
COMPLEMENTAR = OrderedDict([
    (".rdlc", ("markup", "Relatórios RDLC", "relatório RDLC (ReportViewer) — artefato declarativo")),
    (".xsd", ("markup", "DataSets", "DataSet (esquema XML) — artefato declarativo")),
    (".xsc", ("markup", "DataSets", "arquivo auxiliar do designer de DataSet (acompanha o .xsd) — artefato declarativo")),
    (".xss", ("markup", "DataSets", "arquivo auxiliar do designer de DataSet (acompanha o .xsd) — artefato declarativo")),
    (".config", ("markup", "Configuração", "configuração (.config) — artefato declarativo")),
    (".pubxml", ("markup", "Configuração", "perfil de publicação — artefato declarativo")),
    (".json", ("plain", "Configuração", "configuração JSON — artefato declarativo")),
    (".sitemap", ("markup", "Configuração", "mapa do site (menu) — artefato declarativo")),
    (".csproj", ("markup", "Projetos e solução", "arquivo de projeto — artefato declarativo")),
    (".sln", ("plain", "Projetos e solução", "arquivo de solução — artefato declarativo")),
    (".wsdl", ("markup", "Contratos de serviço", "contrato de serviço (WSDL) — artefato declarativo")),
    (".disco", ("markup", "Contratos de serviço", "descoberta de serviço — artefato declarativo")),
    (".svcmap", ("markup", "Contratos de serviço", "mapa de Service Reference — artefato declarativo")),
    (".svcinfo", ("markup", "Contratos de serviço", "configuração de Service Reference — artefato declarativo")),
    (".datasource", ("markup", "Contratos de serviço", "fonte de dados de Service Reference — artefato declarativo")),
])
EXCLUIDA = {
    ".dll": "binário (biblioteca compilada)",
    ".exe": "binário (executável)",
    ".pdb": "binário (símbolos de depuração)",
    ".png": "imagem", ".gif": "imagem", ".jpg": "imagem", ".jpeg": "imagem",
    ".ico": "imagem", ".bmp": "imagem",
    ".map": "mapa de código-fonte (source map) gerado junto com biblioteca de terceiros",
    ".md": "documentação em texto",
    ".txt": "texto/dados (anotações, arquivos de remessa), não é código",
    ".backup": "cópia de segurança de arquivo de configuração",
    ".gitignore": "configuração do controle de versão",
}
CATEGORIAS = OrderedDict([
    ("A", "Código próprio ativo"),
    ("B", "Código gerado por ferramenta"),
    ("C", "Bibliotecas de terceiros em código-fonte"),
    ("D", "Fora da solução / legado"),
    ("E", "Testes e scripts de instalação/diagnóstico"),
])


def extensao(nome):
    base = os.path.basename(nome)
    if base.startswith(".") and base.count(".") == 1:
        return base.lower()
    return os.path.splitext(base)[1].lower() or "(sem extensão)"


# ---------------------------------------------------------------- leitura
def normalizar_bytes(dados):
    if dados.startswith(b"\xef\xbb\xbf"):
        dados = dados[3:]
    return dados.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def decodificar(dados):
    if dados.startswith(b"\xff\xfe") or dados.startswith(b"\xfe\xff"):
        return dados.decode("utf-16")
    if dados.startswith(b"\xef\xbb\xbf"):
        dados = dados[3:]
    try:
        return dados.decode("utf-8")
    except UnicodeDecodeError:
        return dados.decode("cp1252", errors="replace")


def linhas_fisicas(texto):
    """CR, LF ou CRLF terminam uma linha; a última sem quebra final também conta."""
    if not texto:
        return []
    partes = texto.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if partes and partes[-1] == "":
        partes.pop()
    return partes


# ---------------------------------------------------------------- classificação
LINGUAGENS = {
    "csharp": dict(linha=["//"], bloco=[("/*", "*/")], aspas='"\''),
    "js": dict(linha=["//"], bloco=[("/*", "*/")], aspas='"\'`'),
    "css": dict(linha=[], bloco=[("/*", "*/")], aspas='"\''),
    "sql": dict(linha=["--"], bloco=[("/*", "*/")], aspas="'\""),
    "markup": dict(linha=[], bloco=[("<!--", "-->"), ("<%--", "--%>")], aspas=""),
    "ps1": dict(linha=["#"], bloco=[("<#", "#>")], aspas='"\''),
}
_ANTES_REGEX = set("(,=:[!&|?{};+-*%<>~^")


def classificar(linhas, lingua):
    """Devolve (brancos, comentarios, codigo). Cada linha física em uma única classe:
    em branco; só comentário; código (inclusive código + comentário)."""
    brancos = comentarios = codigo = 0
    if lingua == "plain":
        for ln in linhas:
            if ln.strip():
                codigo += 1
            else:
                brancos += 1
        return brancos, comentarios, codigo
    if lingua == "bat":
        for ln in linhas:
            s = ln.strip().lstrip("@").strip().lower()
            if not ln.strip():
                brancos += 1
            elif s.startswith("::") or s == "rem" or s.startswith("rem ") or s.startswith("rem\t"):
                comentarios += 1
            else:
                codigo += 1
        return brancos, comentarios, codigo

    cfg = LINGUAGENS[lingua]
    fim_bloco = None      # dentro de comentário de bloco: marcador de fechamento
    fim_str = None        # dentro de string que atravessa linhas: (tipo, delimitador)
    for ln in linhas:
        tem_codigo = tem_coment = False
        i, n = 0, len(ln)
        ultimo = ""       # último caractere de código não branco (heurística de regex JS)
        while i < n:
            if fim_bloco:
                j = ln.find(fim_bloco, i)
                if ln[i:(j if j >= 0 else n)].strip() or j >= 0:
                    tem_coment = True
                if j < 0:
                    i = n
                else:
                    i = j + len(fim_bloco)
                    fim_bloco = None
                continue
            if fim_str:
                tipo, delim = fim_str
                tem_codigo = tem_codigo or bool(ln[i:].strip())
                while i < n:
                    c = ln[i]
                    if tipo == "escape" and c == "\\":
                        i += 2
                        continue
                    if ln.startswith(delim, i):
                        if tipo == "dobrada" and ln.startswith(delim * 2, i):
                            i += 2
                            continue
                        i += len(delim)
                        fim_str = None
                        tem_codigo = True
                        break
                    i += 1
                ultimo = '"'
                continue
            c = ln[i]
            if c in " \t\f\v﻿":
                i += 1
                continue
            achou = False
            for ab, fe in cfg["bloco"]:
                if ln.startswith(ab, i):
                    fim_bloco = fe
                    tem_coment = True
                    i += len(ab)
                    achou = True
                    break
            if achou:
                continue
            if any(ln.startswith(t, i) for t in cfg["linha"]):
                tem_coment = True
                break
            tem_codigo = True
            # strings
            if lingua == "csharp" and c in "@$" and re.match(r'(@\$|\$@|@)"', ln[i:]):
                i = ln.index('"', i) + 1
                fim_str = ("dobrada", '"')
                continue
            if lingua == "ps1" and c == "@" and i + 1 < n and ln[i + 1] in "\"'" and not ln[i + 2:].strip():
                fim_str = ("simples", ln[i + 1] + "@")
                i = n
                continue
            if c in cfg["aspas"]:
                i += 1
                if lingua == "sql" and c == "'":
                    fim_str = ("dobrada", "'")
                elif lingua == "js" and c == "`":
                    fim_str = ("escape", "`")
                else:
                    # string de uma linha: termina no delimitador ou no fim da linha
                    while i < n:
                        if ln[i] == "\\" and lingua != "sql" and lingua != "ps1":
                            i += 2
                            continue
                        if ln[i] == c:
                            i += 1
                            break
                        i += 1
                    ultimo = '"'
                continue
            if lingua == "js" and c == "/" and (ultimo == "" or ultimo in _ANTES_REGEX):
                # literal de expressão regular: vai até a barra não escapada, na mesma linha
                j, classe = i + 1, False
                while j < n:
                    if ln[j] == "\\":
                        j += 2
                        continue
                    if ln[j] == "[":
                        classe = True
                    elif ln[j] == "]":
                        classe = False
                    elif ln[j] == "/" and not classe:
                        break
                    j += 1
                if j < n:
                    i = j + 1
                    ultimo = "/"
                    continue
            ultimo = c
            i += 1
        if not ln.strip():
            brancos += 1
        elif tem_codigo:
            codigo += 1
        elif tem_coment:
            comentarios += 1
        else:
            codigo += 1
    return brancos, comentarios, codigo


# ---------------------------------------------------------------- solução e projetos
def ler_solucao(origem):
    """Projetos da .sln: (nome, caminho relativo do .csproj) dentro da pasta; nº de externos;
    itens de solução (arquivos soltos citados na .sln)."""
    caminho = os.path.join(origem, SLN_NAME)
    dentro, fora, itens = [], [], set()
    if not os.path.isfile(caminho):
        return dentro, fora, itens
    with open(caminho, "rb") as f:
        texto = decodificar(f.read())
    for nome, rel in re.findall(r'^Project\("\{[^}]+\}"\)\s*=\s*"([^"]+)",\s*"([^"]+\.csproj)"', texto, re.M):
        rel = rel.replace("\\", "/")
        if rel.startswith("../"):
            fora.append((nome, rel))
        else:
            dentro.append((nome, rel))
    for bloco in re.findall(r"ProjectSection\(SolutionItems\)\s*=\s*preProject(.*?)EndProjectSection", texto, re.S):
        for item in re.findall(r"^\s*(\S.*?)\s*=", bloco, re.M):
            itens.add(os.path.normpath(item.replace("\\", "/")).replace(os.sep, "/").casefold())
    return dentro, fora, itens


def includes_do_projeto(origem, rel_csproj):
    """Caminhos (casefold, relativos à origem) citados em Include= do .csproj."""
    base = os.path.dirname(rel_csproj)
    with open(os.path.join(origem, rel_csproj), "rb") as f:
        texto = decodificar(f.read())
    achados = set()
    for inc in re.findall(r'\bInclude="([^"]+)"', texto):
        for cand in {inc, urllib.parse.unquote(inc)}:
            p = os.path.normpath(os.path.join(base, cand.replace("\\", "/"))).replace(os.sep, "/")
            if not p.startswith(".."):
                achados.add(p.casefold())
    return achados


# ---------------------------------------------------------------- categorias
_RAIZ_AVULSOS = re.compile(r"^(testeoracle.*|exemplo.*|regra269.*|program|demonstrativo.*)\.cs$", re.I)
_COPIA_BIB = "funcef.webemprestimo.bibliotecas/funcef.webemprestimo.acessodados.objetos/"
_TERCEIROS = re.compile(
    r"(^|/)(jquery[^/]*|popper[^/]*|index\.d\.ts)$|/scripts/cores/|/cssdinamico/themes/|(^|/)scripts/(esm|umd)/", re.I)


def e_minificado(rel, linhas):
    if re.search(r"\.min\.(js|css)$", rel, re.I):
        return True
    cheias = [l for l in linhas if l.strip()]
    return bool(cheias) and sum(len(l) for l in cheias) / len(cheias) > 1000


def categorizar(a, ctx):
    """Precedência: D, C, B, E, A. Devolve (categoria, motivo)."""
    rel, cf, ext = a["rel"], a["cf"], a["ext"]
    nome = os.path.basename(rel)
    script = ext in (".bat", ".ps1")
    # D
    if nome.lower().startswith("old-"):
        return "D", "página old-* (legado)"
    if "/" not in rel and _RAIZ_AVULSOS.match(nome):
        return "D", "arquivo avulso de exemplo/diagnóstico na raiz da pasta do módulo"
    if cf.startswith(_COPIA_BIB):
        return "D", "cópia de AcessoDados.Objetos dentro de FUNCEF.WebEmprestimo.Bibliotecas"
    if not script and not a["projetos"]:
        if cf in ctx["so_old"]:
            return "D", "incluído apenas no projeto web OLD (v4.6), fora da solução"
        return "D", "não incluído em nenhum .csproj da solução"
    # C
    if _TERCEIROS.search("/" + cf):
        if a["min"]:
            return "C", "biblioteca de terceiros — arquivo minificado"
        return "C", "biblioteca de terceiros em código-fonte"
    # B
    if ext == ".cs":
        if nome.lower().endswith(".designer.cs"):
            return "B", "código gerado (*.designer.cs)"
        if re.search(r"/service references/[^/]+/reference\.cs$", "/" + cf):
            return "B", "código gerado (Service References/*/Reference.cs)"
        if a["autogerado"]:
            return "B", "código gerado (cabeçalho <auto-generated>)"
    # E
    if script:
        if cf in ctx["itens_sln"]:
            return "E", "script de instalação (item da solução)"
        return "E", "script de instalação/diagnóstico"
    if a["projetos"] and all("testes" in p.lower() for p in a["projetos"]):
        return "E", "projeto de testes"
    return "A", "incluído em projeto da solução"


# ---------------------------------------------------------------- levantamento
def levantar(origem):
    origem = os.path.abspath(origem)
    proj_dentro, proj_fora, itens_sln = ler_solucao(origem)

    arquivos, links, vistos, repetidos = [], 0, set(), 0
    for raiz, dirs, nomes in os.walk(origem, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d.lower() not in IGNORAR_DIRS
                         and not os.path.islink(os.path.join(raiz, d)))
        for nome in sorted(nomes):
            cam = os.path.join(raiz, nome)
            if os.path.islink(cam):
                links += 1
                continue
            rel = os.path.relpath(cam, origem).replace(os.sep, "/")
            cf = rel.casefold()
            if cf in vistos:
                repetidos += 1
                continue
            vistos.add(cf)
            arquivos.append(dict(rel=rel, cf=cf, ext=extensao(nome), abs=cam))
    arquivos.sort(key=lambda a: (a["cf"], a["rel"]))

    # projetos: solução (na ordem da .sln) e .csproj fora da solução
    incl_sln = OrderedDict((nome, includes_do_projeto(origem, rel)) for nome, rel in proj_dentro
                           if os.path.isfile(os.path.join(origem, rel)))
    csproj_sln = {rel.casefold() for _, rel in proj_dentro}
    csproj_fora = [a["rel"] for a in arquivos if a["ext"] == ".csproj" and a["cf"] not in csproj_sln]
    incl_fora = {rel: includes_do_projeto(origem, rel) for rel in csproj_fora}
    so_old = set()
    for rel, incs in incl_fora.items():
        if "old" in os.path.basename(rel).lower():
            so_old |= incs
    ctx = dict(itens_sln=itens_sln, so_old=so_old)

    for a in arquivos:
        with open(a["abs"], "rb") as f:
            dados = f.read()
        a["projetos"] = [nome for nome, incs in incl_sln.items() if a["cf"] in incs]
        a["em_fora"] = [rel for rel, incs in incl_fora.items() if a["cf"] in incs]
        a["fis"] = a["bra"] = a["com"] = a["cod"] = None
        a["cat"] = ""
        a["min"] = a["autogerado"] = False
        if a["ext"] in CODIGO or a["ext"] in COMPLEMENTAR:
            lingua = (CODIGO.get(a["ext"]) or COMPLEMENTAR.get(a["ext"]))[0]
            a["hash"] = hashlib.sha256(normalizar_bytes(dados)).hexdigest()
            linhas = linhas_fisicas(decodificar(dados))
            a["bra"], a["com"], a["cod"] = classificar(linhas, lingua)
            a["fis"] = len(linhas)
            assert a["fis"] == a["bra"] + a["com"] + a["cod"], a["rel"]
            a["min"] = a["ext"] in (".js", ".css") and e_minificado(a["rel"], linhas)
            a["autogerado"] = a["ext"] == ".cs" and any("<auto-generated" in l.lower() for l in linhas[:30])
            a["grupo"] = "codigo" if a["ext"] in CODIGO else "complementar"
        else:
            a["hash"] = hashlib.sha256(dados).hexdigest()
            a["grupo"] = "excluido"
        # projeto único: primeiro da solução que inclui; senão, a pasta em que está
        if a["projetos"]:
            a["projeto"] = a["projetos"][0]
        else:
            pasta = a["rel"].split("/")[0] if "/" in a["rel"] else "(raiz da pasta do módulo)"
            a["projeto"] = "Pasta " + pasta if "/" in a["rel"] else pasta

    # categoria (arquivos de código) e situação
    for a in arquivos:
        if a["grupo"] == "codigo":
            a["cat"], a["motivo"] = categorizar(a, ctx)
            a["situacao"] = "contado"
        elif a["grupo"] == "complementar":
            a["situacao"], a["motivo"] = "complementar", COMPLEMENTAR[a["ext"]][2]
        else:
            a["situacao"] = "excluído"
            a["motivo"] = EXCLUIDA.get(a["ext"], "extensão não prevista entre as tecnologias do módulo")

    # duplicados por hash (conteúdo normalizado), entre arquivos de texto analisados
    por_hash = defaultdict(list)
    for a in arquivos:
        if a["grupo"] != "excluido" and a["fis"]:
            por_hash[(a["grupo"], a["hash"])].append(a)
    duplicados = []
    for grupo in por_hash.values():
        if len(grupo) < 2:
            continue
        grupo.sort(key=lambda a: (0 if a["projetos"] else 1, a["cf"], a["rel"]))
        mantido = grupo[0]
        for a in grupo[1:]:
            a["dup_de"] = mantido["rel"]
            a["situacao"] = "duplicado de " + mantido["rel"]
            a["motivo"] = "conteúdo idêntico (SHA-256 do conteúdo normalizado) — zero linhas no total"
            duplicados.append(a)
    duplicados.sort(key=lambda a: a["cf"])

    # cópias divergentes (mesmo arquivo de origem provável, conteúdo diferente)
    vivos = {a["cf"]: a for a in arquivos if a["grupo"] != "excluido" and "dup_de" not in a}
    divergentes = []

    def marcar(a, origem_cf, motivo):
        o = vivos.get(origem_cf)
        if o and o is not a and o["hash"] != a["hash"]:
            divergentes.append((a, o, motivo))
            return True
        return False

    for cf, a in sorted(vivos.items()):
        if cf.startswith(_COPIA_BIB):
            if marcar(a, cf[len("funcef.webemprestimo.bibliotecas/"):], "cópia de AcessoDados.Objetos em Bibliotecas"):
                continue
        m = re.match(r"^(.*/scripts/)(esm|umd)/([^/]+)$", cf)
        if m:
            if marcar(a, m.group(1) + m.group(3), "variante %s da biblioteca em Scripts/" % m.group(2)):
                continue
            if m.group(2) == "umd" and marcar(a, m.group(1) + "esm/" + m.group(3), "variante umd da biblioteca em Scripts/esm/"):
                continue
        pasta, nome = os.path.split(cf)
        for padrao, sub, motivo in ((r"^old-", "", "página old-*"), (r" - copia(?=\.)", "", "arquivo “- Copia”"),
                                    (r"old(?=\.[^.]+$)", "", "arquivo “OLD”")):
            novo = re.sub(padrao, sub, nome, count=1)
            if novo != nome and marcar(a, (pasta + "/" if pasta else "") + novo, motivo):
                break

    return dict(origem=origem, arquivos=arquivos, links=links, repetidos=repetidos,
                proj_dentro=proj_dentro, proj_fora=proj_fora, csproj_fora=csproj_fora,
                duplicados=duplicados, divergentes=divergentes, ordem_proj=list(incl_sln))


# ---------------------------------------------------------------- saída
def br(n):
    return "{:,}".format(n).replace(",", ".")


def e(s):
    return html.escape(str(s), quote=False)


def soma(arqs):
    return (len(arqs), sum(a["fis"] for a in arqs), sum(a["bra"] for a in arqs),
            sum(a["com"] for a in arqs), sum(a["cod"] for a in arqs))


def linha6(rotulo, t, forte=False):
    cel = [rotulo] + [br(v) for v in t]
    if forte:
        cel = ["<strong>%s</strong>" % c for c in cel]
    return "<tr>" + "".join("<td>%s</td>" % c for c in cel) + "</tr>"


def gerar_csv(lev):
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";", lineterminator="\n")
    w.writerow(["caminho", "projeto", "extensao", "categoria", "linhas_fisicas", "brancos",
                "comentarios", "codigo", "hash", "situacao", "motivo"])
    for a in lev["arquivos"]:
        num = ["" if a[k] is None else a[k] for k in ("fis", "bra", "com", "cod")]
        w.writerow([a["rel"], a["projeto"], a["ext"], a["cat"]] + num + [a["hash"], a["situacao"], a["motivo"]])
    return buf.getvalue()


def gerar_html(lev, card, data):
    arqs = lev["arquivos"]
    contados = [a for a in arqs if a["situacao"] == "contado"]
    compl = [a for a in arqs if a["situacao"] == "complementar"]
    excl = [a for a in arqs if a["grupo"] == "excluido"]
    dups = lev["duplicados"]
    dup_cod = [a for a in dups if a["grupo"] == "codigo"]
    dup_compl = [a for a in dups if a["grupo"] == "complementar"]
    T = soma(contados)
    por_cat = OrderedDict((c, [a for a in contados if a["cat"] == c]) for c in CATEGORIAS)

    # verificações
    assert T[1] == T[2] + T[3] + T[4]
    assert sum(soma(v)[4] for v in por_cat.values()) == T[4]
    assert len({a["cf"] for a in contados}) == len(contados)
    assert len({a["hash"] for a in contados if a["fis"]}) == len([a for a in contados if a["fis"]])
    assert len(arqs) == len(contados) + len(compl) + len(excl) + len(dups)

    o = []
    w = o.append
    w("""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Quantidade de linhas — Web Emprestimo Contab — Recontagem Emprestimo/Contab — Blueprint AS-IS</title>
<link rel="stylesheet" href="../assets/css/style.css">
</head>
<body>
<!-- %(card)s — gerado por docs/tools/contagem_linhas_webemprestimo.py --write; não editar manualmente.
     Conferência: python3 -B docs/tools/contagem_linhas_webemprestimo.py "%(pasta)s" docs1/recontagem-emprestimo-contab --check -->
<header>
  <div class="badge">Blueprint AS-IS — .NET Framework 4.8 — %(card)s</div>
  <h1>🧮 Quantidade de linhas — Web Emprestimo Contab</h1>
  <p>Linhas de código do módulo <code>FUNCEF.WebEmprestimo</code> (canal web de empréstimo a participantes, .NET Framework 4.8) na pasta <code>%(pasta)s</code>, cada arquivo e cada linha contados uma única vez.</p>
</header>
<nav>
  <a href="index.html">⬅ Recontagem Emprestimo/Contab</a>
  <a href="recontagem-emprestimo-contab.html">📊 Consolidado</a>
  <a href="recontagem-webemprestimo.html">🌐 WEB EMPRÉSTIMO</a>
  <a href="quantidade-linhas-contab.html">🧮 Quantidade de linhas — Contab</a>
  <a href="quantidade-linhas-emprestimo.html">🧮 Quantidade de linhas — Emprestimo</a>
  <a href="../index.html">⬅ Voltar ao Blueprint</a>
</nav>

<main>""" % dict(card=e(card), pasta=e(PASTA_ROTULO)))

    # 1. totais
    w('<section id="totais"><div class="section-title">🧮 Total geral do Web Empréstimo</div>')
    w('<div class="stats">')
    for v, l in ((T[1], "Linhas totais"), (T[2], "Linhas em branco"), (T[3], "Linhas de comentário"),
                 (T[4], "Linhas de código"), (T[0], "Arquivos contados")):
        w('  <div class="stat"><div class="n">%s</div><div class="l">%s</div></div>' % (br(v), l))
    w("</div>")
    a_tot = soma(por_cat["A"])
    w('<p class="desc">Linhas de código = linhas totais − brancos − comentários: %s − %s − %s = <strong>%s</strong>. '
      '%s arquivos de código contados (categorias A a E), cada caminho e cada conteúdo uma única vez; desse total, '
      '<strong>%s linhas de código em %s arquivos</strong> são código próprio ativo (categoria A) '
      '(<a href="%s">lista por arquivo, CSV</a>).</p>'
      % (br(T[1]), br(T[2]), br(T[3]), br(T[4]), br(T[0]), br(a_tot[4]), br(a_tot[0]), CSV_NAME))
    w('<div class="note-info"><p><strong>Fonte dos números:</strong> contagem direta, por script, dos arquivos da pasta '
      '<code>%s</code> — a única pasta de código lida. A cópia <code>FUNCEF.WebEmprestimo/</code> da raiz do repositório, '
      'os demais módulos e os projetos <code>..\\FUNCEF.GlobalWeb\\*</code> e <code>..\\FUNCEF.Planus\\*</code> citados pela solução '
      'não foram abertos nem somados; nada é estimado. Roteiro seguido: “Prompt 2 — Contagem de linhas” de '
      '<code>docs/FUNCEF Contagem WebEmprestimo Prompts.md</code> (PFC-95/PFC-96). Esta contagem de linhas complementa a '
      '<a href="recontagem-webemprestimo.html">contagem de pontos de função do Web Empréstimo</a> (PFC-97) e não altera totais de SFP.</p></div>'
      % e(PASTA_ROTULO))
    w("</section>\n")

    # 2. por categoria
    cab6 = "<th>Arquivos</th><th>Linhas totais</th><th>Brancos</th><th>Comentários</th><th>Linhas de código</th>"
    w('<section id="por-categoria"><div class="section-title">🗂️ Por categoria</div>')
    w('<p class="desc">Categorias mutuamente exclusivas, definidas pela solução <code>%s</code> e pelos <code>.csproj</code>. '
      'Precedência quando o arquivo cabe em mais de uma: D, depois C, depois B, depois E, depois A.</p>' % SLN_NAME)
    w('<div class="table-wrap"><table><thead><tr><th>Categoria</th>%s</tr></thead><tbody>' % cab6)
    for c, nome in CATEGORIAS.items():
        t = soma(por_cat[c])
        w(linha6("%s. %s" % (c, nome), t, forte=(c == "A")))
        if c == "C":
            mins = [a for a in por_cat[c] if a["min"]]
            w(linha6("&nbsp;&nbsp;↳ das quais, em código-fonte legível", soma([a for a in por_cat[c] if not a["min"]])))
            w(linha6("&nbsp;&nbsp;↳ das quais, minificados (<code>*.min.js</code>, <code>*.min.css</code> e arquivos com linhas acima de 1.000 caracteres em média)", soma(mins)))
    w(linha6("Total geral (A a E)", T, forte=True))
    w("</tbody></table></div>")
    motivos = defaultdict(list)
    for a in contados:
        motivos[(a["cat"], a["motivo"])].append(a)
    w('<h3 style="margin-top:1.5rem">Motivo da classificação</h3>')
    w('<div class="table-wrap"><table><thead><tr><th>Categoria</th><th>Motivo</th><th>Arquivos</th><th>Linhas totais</th><th>Linhas de código</th></tr></thead><tbody>')
    for (c, mot), lst in sorted(motivos.items()):
        t = soma(lst)
        w("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (c, e(mot), br(t[0]), br(t[1]), br(t[4])))
    w("</tbody></table></div>")
    w("</section>\n")

    # 3. por tipo e por projeto
    w('<section id="por-tipo"><div class="section-title">📄 Por tipo de arquivo (extensão / tecnologia)</div>')
    w('<div class="table-wrap"><table><thead><tr><th>Tipo</th><th>Tecnologia</th>%s</tr></thead><tbody>' % cab6)
    tot_ext = 0
    for ext, (_, tec) in CODIGO.items():
        lst = [a for a in contados if a["ext"] == ext]
        if not lst:
            continue
        t = soma(lst)
        tot_ext += t[4]
        w("<tr><td><code>%s</code></td><td>%s</td>%s</tr>" % (ext, e(tec), "".join("<td>%s</td>" % br(v) for v in t)))
    assert tot_ext == T[4]
    w("<tr><td><strong>Total</strong></td><td></td>%s</tr>" % "".join("<td><strong>%s</strong></td>" % br(v) for v in T))
    w("</tbody></table></div>")
    w("</section>\n")

    w('<section id="por-projeto"><div class="section-title">📂 Por projeto</div>')
    w('<p class="desc">Cada arquivo em um único projeto: o primeiro projeto da solução que o inclui; se nenhum o inclui, a pasta em que está '
      '(linhas “Pasta …”). A solução referencia %d projetos dentro da pasta do módulo e %d fora dela (não lidos).</p>'
      % (len(lev["proj_dentro"]), len(lev["proj_fora"])))
    w('<div class="table-wrap"><table><thead><tr><th>Parcela</th><th>Arquivos</th><th>Linhas totais (Brancos e Comentários)</th><th>Linhas de código</th><th>Código próprio ativo (A)</th></tr></thead><tbody>')
    nomes = lev["ordem_proj"] + sorted({a["projeto"] for a in contados} - set(lev["ordem_proj"]), key=str.casefold)
    tot_proj = 0
    for nome in nomes:
        lst = [a for a in contados if a["projeto"] == nome]
        if not lst:
            continue
        t = soma(lst)
        tot_proj += t[4]
        rot = "Projeto <code>%s</code>" % e(nome) if nome in lev["ordem_proj"] else e(nome) + " — fora de projeto da solução"
        w("<tr><td>%s</td><td>%s</td><td>%s (%s e %s)</td><td>%s</td><td>%s</td></tr>"
          % (rot, br(t[0]), br(t[1]), br(t[2]), br(t[3]), br(t[4]), br(sum(a["cod"] for a in lst if a["cat"] == "A"))))
    assert tot_proj == T[4]
    w("<tr><td><strong>Total</strong></td><td><strong>%s</strong></td><td><strong>%s</strong> (%s e %s)</td><td><strong>%s</strong></td><td><strong>%s</strong></td></tr>"
      % (br(T[0]), br(T[1]), br(T[2]), br(T[3]), br(T[4]), br(a_tot[4])))
    w("</tbody></table></div>")
    w("</section>\n")

    # 4. duplicidade
    compart = [a for a in contados if len(a["projetos"]) > 1]
    web_old = [a for a in contados if a["projetos"] and any("old" in os.path.basename(r).lower() for r in a["em_fora"])]
    w('<section id="duplicidade"><div class="section-title">♻️ Como a duplicidade foi evitada</div>')
    w("<ul>")
    w("<li><strong>Unidade de contagem = arquivo físico em disco</strong>, e não projeto: um arquivo citado por mais de um <code>.csproj</code> entra uma vez.</li>")
    w("<li><strong>Caminho real normalizado</strong> (sem diferença de maiúsculas/minúsculas, sem <code>..</code>): o mesmo caminho nunca entra duas vezes. Links simbólicos não são seguidos.</li>")
    w("<li><strong>Conteúdo idêntico:</strong> SHA-256 do conteúdo normalizado (CRLF/LF unificados, BOM removido). Arquivos com o mesmo hash contam uma vez — fica o que pertence a projeto da solução ou, em empate, o primeiro em ordem alfabética de caminho; os demais aparecem como “duplicado de”, com zero linhas no total.</li>")
    w("<li><strong>Cópias quase idênticas</strong> (hash diferente) são contadas e listadas abaixo como “cópia divergente”, para decisão do analista.</li>")
    w("<li><strong>Cada linha física em uma única classe</strong> (em branco, só comentário ou código) e <strong>cada arquivo em uma única categoria e um único projeto</strong>. Marcação e script embutido de <code>.aspx</code>/<code>.master</code>/<code>.ascx</code> são contados no próprio arquivo, uma vez.</li>")
    w("</ul>")
    w('<div class="table-wrap"><table><thead><tr><th>Número</th><th>Quantidade</th></tr></thead><tbody>')
    for rot, v in (
        ("Arquivos em disco examinados na pasta", len(arqs)),
        ("Links simbólicos encontrados (não seguidos)", lev["links"]),
        ("Caminhos repetidos descartados", lev["repetidos"]),
        ("Arquivos de código idênticos por hash descartados (“duplicado de”)", len(dup_cod)),
        ("Linhas físicas não recontadas por esses descartes", sum(a["fis"] for a in dup_cod)),
        ("Artefatos declarativos idênticos por hash descartados do quadro complementar", len(dup_compl)),
        ("Arquivos compartilhados entre projetos da solução, contados uma vez", len(compart)),
        ("Arquivos citados pelo projeto web da solução e também pelo projeto web “OLD”, contados uma vez", len(web_old)),
        ("Cópias divergentes sinalizadas (contadas)", len(lev["divergentes"])),
        ("Arquivos de código contados (situação “contado”)", len(contados)),
        ("Artefatos declarativos no quadro complementar (fora do total)", len(compl)),
        ("Arquivos excluídos (binários, imagens, textos)", len(excl)),
    ):
        w("<tr><td>%s</td><td>%s</td></tr>" % (rot, br(v)))
    w("</tbody></table></div>")
    w('<div class="note-info"><p><strong>Verificações declaradas:</strong> nº de caminhos únicos examinados = nº de linhas do CSV = <strong>%s</strong> '
      '(%s contados + %s complementares + %s excluídos + %s duplicados); nº de caminhos únicos contados = nº de linhas do CSV com situação “contado” = <strong>%s</strong>; '
      'nenhum caminho e nenhum hash aparecem duas vezes entre os contados; linhas físicas = em branco + comentário + código em cada arquivo e no total '
      '(%s = %s + %s + %s); soma das categorias = soma por extensão = soma por projeto = total geral = <strong>%s</strong> linhas de código. '
      'As igualdades são conferidas pelo próprio script a cada execução.</p></div>'
      % (br(len(arqs)), br(len(contados)), br(len(compl)), br(len(excl)), br(len(dups)), br(len(contados)),
         br(T[1]), br(T[2]), br(T[3]), br(T[4]), br(T[4])))
    if compart:
        w("<p><strong>Compartilhados entre projetos da solução (contados uma vez):</strong> %s.</p>" % "; ".join(
            "<code>%s</code> (%d projetos, atribuído a <code>%s</code>)" % (e(a["rel"]), len(a["projetos"]), e(a["projeto"])) for a in compart))
    w('<h3 style="margin-top:1.5rem">Arquivos idênticos por hash — descartados (%d)</h3>' % len(dups))
    if dups:
        w('<div class="table-wrap"><table><thead><tr><th>Arquivo descartado (0 linha no total)</th><th>Linhas</th><th>Duplicado de</th></tr></thead><tbody>')
        for a in dups:
            w("<tr><td><code>%s</code></td><td>%s</td><td><code>%s</code></td></tr>" % (e(a["rel"]), br(a["fis"]), e(a["dup_de"])))
        w("</tbody></table></div>")
    else:
        w("<p>Nenhum arquivo com conteúdo idêntico a outro.</p>")
    w('<h3 style="margin-top:1.5rem">Cópias divergentes — contadas e sinalizadas (%d)</h3>' % len(lev["divergentes"]))
    if lev["divergentes"]:
        w('<p class="desc">Mesmo arquivo de origem provável, conteúdo diferente. As linhas estão no total; cabe ao analista decidir se a cópia deve ser desconsiderada.</p>')
        w('<div class="table-wrap"><table><thead><tr><th>Cópia divergente</th><th>Categoria</th><th>Linhas de código</th><th>Origem provável</th><th>Linhas de código da origem</th><th>Motivo</th></tr></thead><tbody>')
        for a, orig, mot in lev["divergentes"]:
            w("<tr><td><code>%s</code></td><td>%s</td><td>%s</td><td><code>%s</code></td><td>%s</td><td>%s</td></tr>"
              % (e(a["rel"]), a["cat"] or "complementar", br(a["cod"]), e(orig["rel"]), br(orig["cod"]), e(mot)))
        w("</tbody></table></div>")
    else:
        w("<p>Nenhuma cópia divergente identificada.</p>")
    w("</section>\n")

    # 5. complementar
    w('<section id="complementar"><div class="section-title">🧾 Quadro complementar — artefatos declarativos (fora do total)</div>')
    w('<p class="desc">Relatórios, DataSets, configuração, projetos e contratos de serviço: informados em arquivos e linhas, <strong>sem somar ao total geral</strong>. '
      '“Comentários” são linhas só com comentário XML.</p>')
    w('<div class="table-wrap"><table><thead><tr><th>Grupo</th><th>Tipo</th><th>Arquivos</th><th>Linhas totais</th><th>Brancos</th><th>Comentários</th><th>Demais linhas</th></tr></thead><tbody>')
    for ext, (_, grupo, _m) in COMPLEMENTAR.items():
        lst = [a for a in compl if a["ext"] == ext]
        if lst:
            w("<tr><td>%s</td><td><code>%s</code></td>%s</tr>" % (e(grupo), ext, "".join("<td>%s</td>" % br(v) for v in soma(lst))))
    w("<tr><td><strong>Total complementar</strong></td><td></td>%s</tr>" % "".join("<td><strong>%s</strong></td>" % br(v) for v in soma(compl)))
    w("</tbody></table></div>")
    w("</section>\n")

    # 6. extensões × tratamento
    w('<section id="extensoes"><div class="section-title">🔎 Extensões encontradas × tratamento</div>')
    w('<div class="table-wrap"><table><thead><tr><th>Extensão</th><th>Arquivos na pasta</th><th>Tratamento</th><th>Motivo</th></tr></thead><tbody>')
    por_ext = defaultdict(list)
    for a in arqs:
        por_ext[a["ext"]].append(a)
    ordem = {"incluída": 0, "complementar": 1, "excluída": 2}
    linhas_ext = []
    for ext, lst in por_ext.items():
        if ext in CODIGO:
            trat, mot = "incluída", "código — " + CODIGO[ext][1]
        elif ext in COMPLEMENTAR:
            trat, mot = "complementar", COMPLEMENTAR[ext][2]
        else:
            trat, mot = "excluída", EXCLUIDA.get(ext, "extensão não prevista entre as tecnologias do módulo")
        linhas_ext.append((ordem[trat], -len(lst), ext, trat, mot))
    for _, neg, ext, trat, mot in sorted(linhas_ext):
        w("<tr><td><code>%s</code></td><td>%s</td><td>%s</td><td>%s</td></tr>" % (e(ext), br(-neg), trat, e(mot)))
    w("<tr><td><strong>Total</strong></td><td><strong>%s</strong></td><td></td><td></td></tr>" % br(len(arqs)))
    w("</tbody></table></div>")
    w("</section>\n")

    # 7. comparação
    da, dl = T[0] - PFC20_ARQUIVOS, T[4] - PFC20_LINHAS
    sinal = lambda v: ("+" if v > 0 else "−" if v < 0 else "") + br(abs(v))
    w('<section id="comparacao"><div class="section-title">⚖️ Comparação com a contagem anterior (PFC-20)</div>')
    w('<div class="table-wrap"><table><thead><tr><th>Contagem</th><th>Pasta medida</th><th>Arquivos</th><th>Linhas de código</th></tr></thead><tbody>')
    w("<tr><td>PFC-20 (anterior) — linhas efetivas</td><td><code>FUNCEF.WebEmprestimo/</code> da raiz</td><td>%s</td><td>%s</td></tr>" % (br(PFC20_ARQUIVOS), br(PFC20_LINHAS)))
    w("<tr><td>%s (esta) — total geral, categorias A a E</td><td><code>%s</code></td><td>%s</td><td>%s</td></tr>" % (e(card), e(PASTA_ROTULO), br(T[0]), br(T[4])))
    w("<tr><td><strong>Diferença (esta − anterior)</strong></td><td></td><td><strong>%s</strong></td><td><strong>%s</strong></td></tr>" % (sinal(da), sinal(dl)))
    w("<tr><td>%s — só código próprio ativo (A)</td><td><code>%s</code></td><td>%s</td><td>%s</td></tr>" % (e(card), e(PASTA_ROTULO), br(a_tot[0]), br(a_tot[4])))
    w("<tr><td>Diferença (A − anterior)</td><td></td><td>%s</td><td>%s</td></tr>" % (sinal(a_tot[0] - PFC20_ARQUIVOS), sinal(a_tot[4] - PFC20_LINHAS)))
    w("</tbody></table></div>")
    w('<p class="desc">Explicação pelos critérios <strong>desta</strong> contagem: o total geral soma as cinco categorias, isto é, além do código próprio ativo (A: %s linhas) '
      'entram o código gerado por ferramenta (B: %s), as bibliotecas de terceiros em código-fonte (C: %s), o código fora da solução/legado (D: %s) e os testes e scripts (E: %s); '
      'entram todas as extensões de código listadas acima (inclusive <code>.js</code>/<code>.css</code> de terceiros, <code>.bat</code> e <code>.ps1</code>); e %s arquivo(s) de código idêntico(s) a outro foram descartados. '
      'Da contagem anterior foram usados apenas os dois totais (83.431 linhas efetivas em 604 arquivos); <strong>os critérios da contagem anterior não foram consultados nem usados nesta contagem</strong> (o script lê apenas a pasta de origem), '
      'por isso a diferença não é decomposta item a item.</p>'
      % tuple([br(soma(por_cat[c])[4]) for c in "ABCDE"] + [br(len(dup_cod))]))
    w("</section>\n")

    # 8. regras e reexecução
    w('<section id="regras"><div class="section-title">📜 Regras da contagem e reexecução</div>')
    w("<ul>")
    w("<li><strong>Escopo:</strong> somente <code>%s</code> e subpastas; pastas <code>.git</code>, <code>bin</code>, <code>obj</code>, <code>packages</code> e <code>node_modules</code> ignoradas (nenhuma alteraria o resultado se ausente); links simbólicos não seguidos.</li>" % e(PASTA_ROTULO))
    w("<li><strong>Branco:</strong> linha só com espaços/tabulações. <strong>Comentário:</strong> linha só com comentário — <code>//</code> e <code>/* */</code> (C#, JavaScript, TypeScript; CSS só <code>/* */</code>), <code>--</code> e <code>/* */</code> (SQL), <code>&lt;!-- --&gt;</code> e <code>&lt;%-- --%&gt;</code> (páginas e marcação), <code>REM</code>/<code>::</code> (Batch), <code>#</code> e <code>&lt;# #&gt;</code> (PowerShell), fora de strings. <strong>Código:</strong> todas as outras linhas, inclusive as que misturam código e comentário.</li>")
    w("<li><strong>Linhas físicas:</strong> CR, LF ou CRLF terminam uma linha; a última linha sem quebra final também conta.</li>")
    w("<li><strong>Projeto ativo:</strong> arquivo citado em <code>Include=</code> de um dos %d <code>.csproj</code> da solução que estão na pasta. <code>.csproj</code> fora da solução (%d): %s.</li>"
      % (len(lev["proj_dentro"]), len(lev["csproj_fora"]), ", ".join("<code>%s</code>" % e(r) for r in lev["csproj_fora"]) or "nenhum"))
    w("</ul>")
    w('<h3 style="margin-top:1.5rem">Critérios adotados onde o roteiro é omisso</h3>')
    w("<ul>")
    w("<li><strong>Scripts <code>.bat</code> e <code>.ps1</code></strong> ficam na categoria E mesmo sem constar de <code>.csproj</code> (esses tipos não são itens de projeto; os <code>.bat</code> são itens da solução). O critério “não incluído em nenhum <code>.csproj</code>” da categoria D vale para os demais tipos.</li>")
    w("<li><strong>Bibliotecas de terceiros fora dos projetos:</strong> pela precedência (D antes de C), arquivo de terceiros que nenhum <code>.csproj</code> da solução inclui fica em D.</li>")
    w("<li><strong>Terceiros (C)</strong> identificados pelo nome/pasta: <code>jquery*</code>, <code>popper*</code>, <code>index.d.ts</code> (tipos do Popper.js), <code>Scripts/Cores/</code> (seletor de cores), <code>Scripts/esm/</code>, <code>Scripts/umd/</code> e <code>CssDinamico/themes/</code> (jQuery UI).</li>")
    w("<li><strong><code>.xsc</code> e <code>.xss</code></strong> (auxiliares do designer de DataSet, não citados no roteiro) entram no quadro complementar junto com os <code>.xsd</code>.</li>")
    w("<li><strong>Duplicados no quadro complementar:</strong> a regra do hash também foi aplicada aos artefatos declarativos, que não entram no total.</li>")
    w("<li><strong>Script embutido em páginas:</strong> dentro de <code>.aspx</code>/<code>.master</code>/<code>.ascx</code> só os comentários de marcação são reconhecidos; linhas de script embutido contam como código do próprio arquivo.</li>")
    w("</ul>")
    w('<p><strong>Reexecução:</strong> <code>python3 -B docs/tools/contagem_linhas_webemprestimo.py "%s" docs1/recontagem-emprestimo-contab --write</code> regrava esta página e a lista por arquivo; '
      'com <code>--check</code> no lugar de <code>--write</code>, refaz a contagem e confere que os dois arquivos são idênticos ao resultado. Executar duas vezes produz o mesmo resultado.</p>' % e(PASTA_ROTULO))
    w("<p><strong>Data da execução:</strong> %s.</p>" % e(data))
    w("</section>\n")

    w("""</main>

<footer>
<p>Blueprint AS-IS — %s — Quantidade de linhas do Web Empréstimo — pasta %s | .NET Framework 4.8 | pt-BR</p>
</footer>
</body>
</html>
""" % (e(card), e(PASTA_ROTULO)))
    return "\n".join(o)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("origem", help="pasta de origem (única pasta lida)")
    ap.add_argument("saida", help="pasta de saída do relatório e do CSV")
    ap.add_argument("--card", default="PFC-98")
    ap.add_argument("--data", default=None, help="data da execução (AAAA-MM-DD); padrão: hoje, ou a da página no --check")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    args = ap.parse_args()

    if not os.path.isdir(args.origem):
        sys.exit("pasta de origem não encontrada: " + args.origem)
    p_html, p_csv = os.path.join(args.saida, HTML_NAME), os.path.join(args.saida, CSV_NAME)
    data = args.data
    if not data and args.check and os.path.isfile(p_html):
        with open(p_html, encoding="utf-8") as f:
            m = re.search(r"Data da execução:</strong> (\d{4}-\d{2}-\d{2})", f.read())
            data = m.group(1) if m else None
    data = data or datetime.date.today().isoformat()

    lev = levantar(args.origem)
    saidas = {p_html: gerar_html(lev, args.card, data), p_csv: gerar_csv(lev)}
    contados = [a for a in lev["arquivos"] if a["situacao"] == "contado"]
    t = soma(contados)
    print("arquivos examinados: %d | contados: %d | linhas totais: %s | brancos: %s | comentários: %s | código: %s"
          % (len(lev["arquivos"]), t[0], br(t[1]), br(t[2]), br(t[3]), br(t[4])))
    if args.write:
        for cam, txt in saidas.items():
            with open(cam, "w", encoding="utf-8", newline="\n") as f:
                f.write(txt)
            print("gravado:", cam)
    elif args.check:
        ok = True
        for cam, txt in saidas.items():
            atual = open(cam, encoding="utf-8", newline="").read() if os.path.isfile(cam) else None
            igual = atual == txt
            ok = ok and igual
            print("%s: %s" % ("OK" if igual else "DIFERENTE", cam))
        sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
