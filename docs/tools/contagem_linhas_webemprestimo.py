#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Quantidade de linhas — Web Emprestimo Contab (PFC-98).

Executa o "Prompt 2 — Contagem de linhas" de
`docs/FUNCEF Contagem WebEmprestimo Prompts.md` (PFC-95/PFC-96): conta as linhas
de código do módulo FUNCEF.WebEmprestimo, cada linha uma única vez.

PFC-101 — distribuição por grupo: cada arquivo contado é colocado em um único grupo (telas, regras de negócio,
acesso a dados, serviços, relatórios, compartilhados; código gerado, terceiros, legado, montagem/instalação),
separando o que é migrável do que não é, no mesmo padrão do quadro do Contab (PFC-99). O total não muda: só é
repartido (ver GRUPOS, agrupar e distribuir).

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
            if a["ext"] in CODIGO:
                a["linhas_txt"] = linhas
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


# ---------------------------------------------------------------- PFC-101: distribuição por grupo
# Cada arquivo contado cai em UM grupo, pela primeira regra que servir (ver agrupar). Fonte: só a pasta de origem
# (categoria já apurada, tipo do arquivo, projeto da solução, pasta e o que o próprio fonte cita).
# (chave, letra, migrável?, nome, frase curta)
DIST_CARD = "PFC-101"
GRUPOS = [
    ("telas", "B", True, "Telas do Web Empréstimo (páginas web)",
     "Páginas que o usuário abre no navegador (login, concessão, consultas, amortização, quitação, tratamentos), "
     "cada uma com o desenho da página e o código que responde às ações do usuário; inclui as molduras comuns "
     "(páginas mestras) e as peças de tela reutilizadas."),
    ("regras", "C", True, "Regras de negócio e tipos de dados",
     "Código sem tela que calcula, valida e decide (regras de concessão, contrato, mutuário, inadimplência) e as "
     "classes que descrevem os dados trocados entre as camadas."),
    ("dados", "D", True, "Acesso a dados e banco Oracle",
     "Classes que leem e gravam no banco de dados Oracle e os scripts das procedures e functions do banco "
     "usados pelo sistema."),
    ("servicos", "E", True, "Serviços e integrações",
     "Serviços que o Web Empréstimo publica para outros sistemas e para as próprias telas (serviços WCF e o "
     "conector ASMX), com seus contratos, sua implementação e os clientes que as telas usam para chamá-los."),
    ("relatorios", "F", True, "Relatórios, boleto e documentos",
     "Páginas que emitem relatório, boleto ou contrato (em tela, PDF, Excel ou Word) e as rotinas que montam os "
     "dados desses documentos. Os layouts dos relatórios (<code>.rdlc</code>) são artefatos declarativos: ficam "
     "fora do total e estão listados logo abaixo do quadro."),
    ("comuns", "G", True, "Compartilhados e utilitários",
     "Componentes e funções de uso geral usados por várias telas (mensagens, permissões, utilidades), mais os "
     "scripts e as folhas de estilo escritos pela própria equipe."),
    ("gerado", "I", False, "Código gerado por ferramenta",
     "Arquivos que o Visual Studio escreve sozinho a partir das páginas, dos DataSets e das referências de "
     "serviço; não são escritos à mão e a nova tecnologia os gera de novo, por isso não entram na migração."),
    ("terceiros", "J", False, "Bibliotecas de terceiros",
     "Bibliotecas prontas de outros fornecedores copiadas para dentro do projeto (jQuery, jQuery UI, Popper.js, "
     "seletor de cores); não são código do sistema e são substituídas por versões atuais, não migradas."),
    ("legado", "K", False, "Código fora da solução e legado",
     "Arquivos que estão na pasta, mas que nenhum projeto da solução inclui: páginas antigas (<code>old-*</code>), "
     "cópia antiga de biblioteca, exemplos e testes avulsos de conexão. O sistema publicado não os usa."),
    ("montagem", "L", False, "Montagem dos projetos, instalação e diagnóstico",
     "Arquivos que só identificam cada projeto para o compilador (nome, versão), o projeto de testes (sem "
     "classes de teste) e os scripts de instalação e diagnóstico do servidor; não têm tela nem regra para migrar."),
]
GRUPO = {g[0]: g for g in GRUPOS}
LETRA_MIG, LETRA_NAO = "H", "M"
SUBGRUPOS = OrderedDict([
    ("telas", [("pagina", "páginas (telas)"), ("mestre", "páginas mestras (moldura comum das telas)"),
               ("peca", "peças de tela reutilizadas (controle de usuário e handler)")]),
    ("regras", [("negocio", "regras de negócio"), ("tipos", "tipos de dados (entidades e objetos de transporte)")]),
    ("dados", [("classes", "classes de acesso a dados (C#)"),
               ("sql", "procedures e functions do Oracle (scripts SQL / PL-SQL)")]),
    ("servicos", [("wcf", "serviços WCF (publicação, contratos e implementação)"),
                  ("proxy", "clientes dos serviços usados pelas telas (proxies)"),
                  ("asmx", "conector ASMX (serviço web e suas rotinas)")]),
    ("relatorios", [("emissao", "páginas que emitem relatório, boleto ou contrato"),
                    ("apoio", "rotinas de apoio (dados do boleto, código de barras, dados dos relatórios)")]),
])
ROTULO_SUB = {s: r for lst in SUBGRUPOS.values() for s, r in lst}
_EMITE = re.compile(r"\bLocalReport\b|ReportViewer|Aspose\.Words|iTextSharp")
_CODE_BEHIND = re.compile(r"^(.*\.(aspx|master|ascx|ashx|asmx|svc))\.cs$")
_PASTAS_REL = ("boleto/", "relatorio/", "reports/")
_PROJ_GRUPO = {
    "negocio": ("regras", "negocio", "projeto de regras de negócio"),
    "objetosnegocio": ("regras", "negocio", "projeto de objetos de negócio"),
    "tipos": ("regras", "tipos", "projeto de tipos de dados"),
    "acessodados": ("dados", "classes", "projeto de acesso a dados (interfaces e fábrica)"),
    "acessodados.objetos": ("dados", "classes", "projeto de acesso a dados (implementação Oracle)"),
    "servicos": ("servicos", "wcf", "contrato de serviço WCF"),
    "servicos.objetos": ("servicos", "wcf", "implementação de serviço WCF"),
    "servicosweb": ("servicos", "wcf", "projeto de publicação dos serviços WCF"),
    "web.proxies": ("servicos", "proxy", "cliente de serviço usado pelas telas (proxy)"),
    "conector": ("servicos", "asmx", "rotina do conector ASMX"),
    "web.componentes": ("comuns", "", "componente ou utilitário compartilhado pelas telas"),
}


def _texto(a):
    return "\n".join(a.get("linhas_txt") or ())


def agrupar(a, por_cf):
    """(grupo, subgrupo, motivo) de um arquivo contado. Primeira regra que servir."""
    cat, ext, cf = a["cat"], a["ext"], a["cf"]
    nome = os.path.basename(cf)
    if cat == "D":
        return "legado", "", a["motivo"]
    if cat == "C":
        return "terceiros", "", a["motivo"]
    if cat == "B":
        return "gerado", "", a["motivo"]
    if cat == "E":
        return "montagem", "", a["motivo"]
    if ext == ".cs" and nome.startswith("assemblyinfo"):
        return "montagem", "", "identificação do projeto para o compilador (AssemblyInfo)"
    m = _CODE_BEHIND.match(cf)
    if m and m.group(1) in por_cf and por_cf[m.group(1)]["cat"] == "A":
        g, sub, _ = agrupar(por_cf[m.group(1)], por_cf)
        return g, sub, "código (code-behind) de " + os.path.basename(por_cf[m.group(1)]["rel"])
    if ext == ".aspx":
        txt = _texto(a)
        if re.search(r'ContentType\s*=\s*"text/css"', txt, re.I):
            return "comuns", "", "folha de estilo gerada em tempo de execução (página com ContentType text/css)"
        cb = por_cf.get(cf + ".cs")
        if _EMITE.search(txt) or (cb is not None and _EMITE.search(_texto(cb))):
            return "relatorios", "emissao", ("página que usa ReportViewer/LocalReport (RDLC), Aspose.Words ou "
                                              "iTextSharp para emitir relatório, boleto ou contrato")
        return "telas", "pagina", "página ASP.NET Web Forms (.aspx)"
    if ext == ".master":
        return "telas", "mestre", "página mestra (.master)"
    if ext == ".ascx":
        return "telas", "peca", "controle de usuário (.ascx)"
    if ext == ".ashx":
        return "telas", "peca", "handler chamado pela tela (.ashx)"
    if ext == ".svc":
        return "servicos", "wcf", "serviço WCF publicado (.svc)"
    if ext == ".asmx":
        return "servicos", "asmx", "serviço web ASMX publicado (.asmx)"
    if ext == ".sql":
        return "dados", "sql", "script de procedure/function do Oracle (.sql)"
    if ext != ".cs":
        return "comuns", "", "script, folha de estilo ou página estática da própria equipe (%s)" % ext
    proj = a["projeto"].casefold().split("webemprestimo.", 1)[-1]
    if proj == "web":
        dentro = cf.split("/", 1)[1] if "/" in cf else cf
        if dentro.startswith(_PASTAS_REL):
            return "relatorios", "apoio", "rotina de apoio de relatório/boleto (pastas Boleto, Relatorio e Reports do projeto web)"
        return "comuns", "", "classe de apoio do projeto web (sem página)"
    if proj in _PROJ_GRUPO:
        return _PROJ_GRUPO[proj]
    return "comuns", "", "código de apoio sem tela"


def _acc():
    return dict(itens=0, arqs=0, fis=0, cod=0, com=0, bra=0)


def _add(d, a):
    d["arqs"] += 1
    for k in ("fis", "cod", "com", "bra"):
        d[k] += a[k]


def distribuir(lev):
    """Coloca cada arquivo contado em um grupo e confere que a soma dos grupos é o total publicado."""
    contados = [a for a in lev["arquivos"] if a["situacao"] == "contado"]
    por_cf = {a["cf"]: a for a in contados}
    for a in contados:
        a["g"], a["sub"], a["porque"] = agrupar(a, por_cf)
        assert a["g"] in GRUPO and (not a["sub"] or a["sub"] in ROTULO_SUB), a["rel"]
        assert bool(a["sub"]) == (a["g"] in SUBGRUPOS), a["rel"]
    # item = página/serviço junto com o seu código (code-behind) quando os dois estão no mesmo grupo
    itens = OrderedDict()
    for a in contados:
        m = _CODE_BEHIND.match(a["cf"])
        dono = por_cf.get(m.group(1)) if m else None
        a["item"] = dono if (dono is not None and dono["g"] == a["g"] and dono["sub"] == a["sub"]) else a
    for a in contados:
        itens.setdefault(a["item"]["cf"], dict(dono=a["item"], arqs=[]))["arqs"].append(a)
    grupos = {g[0]: _acc() for g in GRUPOS}
    subs = {s: _acc() for s in ROTULO_SUB}
    for a in contados:
        _add(grupos[a["g"]], a)
        if a["sub"]:
            _add(subs[a["sub"]], a)
    for it in itens.values():
        grupos[it["dono"]["g"]]["itens"] += 1
        if it["dono"]["sub"]:
            subs[it["dono"]["sub"]]["itens"] += 1

    def total_de(chaves):
        d = _acc()
        for c in chaves:
            for k in d:
                d[k] += grupos[c][k]
        return d
    mig = total_de(g[0] for g in GRUPOS if g[2])
    nao = total_de(g[0] for g in GRUPOS if not g[2])
    tudo = total_de(g[0] for g in GRUPOS)
    T = soma(contados)   # (arquivos, linhas, brancos, comentários, código)
    # Conferências (AC4): cada arquivo em um único grupo; soma dos grupos = total publicado; diferença zero.
    assert (tudo["arqs"], tudo["fis"], tudo["bra"], tudo["com"], tudo["cod"]) == T
    assert tudo["itens"] == len(itens) and sum(len(i["arqs"]) for i in itens.values()) == T[0]
    for k in tudo:
        assert mig[k] + nao[k] == tudo[k]
        for g, lst in SUBGRUPOS.items():
            assert sum(subs[s][k] for s, _ in lst) == grupos[g][k], (g, k)
    for v in list(grupos.values()) + list(subs.values()) + [mig, nao, tudo]:
        assert v["cod"] + v["com"] + v["bra"] == v["fis"]
    # layouts de relatório (.rdlc): fora do total; informados para responder "quantos relatórios existem"
    fontes = [(a, [l for l in a["linhas_txt"] if not l.lstrip().startswith("//")])
              for a in contados if a["cat"] == "A" and a["ext"] in (".cs", ".aspx")]
    rdlc = []
    for a in lev["arquivos"]:
        if a["ext"] != ".rdlc":
            continue
        pad = re.compile(r"(?<![\w-])" + re.escape(os.path.basename(a["rel"])), re.I)
        cita = [f["rel"] for f, ls in fontes if any(pad.search(l) for l in ls)]
        rdlc.append(dict(a=a, cita=cita))
    return dict(contados=contados, itens=itens, grupos=grupos, subs=subs, mig=mig, nao=nao, tudo=tudo, rdlc=rdlc)


def pct(n, d):
    return ("%.1f" % (100.0 * n / d)).replace(".", ",") + "%" if d else "—"


def render_distribuicao(lev, d):
    """Seção PFC-101: quadro, layouts RDLC, quantidades, listas e critérios (mesmo padrão do Contab, PFC-99)."""
    G, S, tudo, mig, nao = d["grupos"], d["subs"], d["tudo"], d["mig"], d["nao"]
    T = soma(d["contados"])
    o = []
    w = o.append
    mig_g = [g for g in GRUPOS if g[2]]
    nao_g = [g for g in GRUPOS if not g[2]]
    dif = tudo["fis"] - T[1]
    rdlc = d["rdlc"]
    rdlc_sln = [r for r in rdlc if r["a"]["projetos"]]
    publicados = [a for a in d["contados"] if a["g"] == "servicos" and a["ext"] in (".svc", ".asmx")]
    n_wcf = len([a for a in publicados if a["ext"] == ".svc"])

    w('<section id="distribuicao"><div class="section-title">🧩 Distribuição das linhas por grupo — o que é migrável e o que não é (%s)</div>' % DIST_CARD)
    w('<div class="stats">')
    for n, rot in ((S["pagina"]["itens"], "Telas (páginas web) migráveis"),
                   (len(rdlc), "Relatórios — layouts RDLC (fora do total)"),
                   (S["emissao"]["itens"], "Páginas que emitem relatório, boleto ou contrato"),
                   (len(publicados), "Serviços publicados (%d WCF + %d ASMX)" % (n_wcf, len(publicados) - n_wcf)),
                   (S["sql"]["itens"], "Procedures e functions do Oracle"),
                   (mig["cod"], "Linhas migráveis (sem comentários e vazias)"),
                   (nao["fis"], "Linhas não migráveis (com comentários e vazias)")):
        w('  <div class="stat"><div class="n">%s</div><div class="l">%s</div></div>' % (br(n), rot))
    w("</div>")
    w('<p class="desc">As <strong>%s</strong> linhas totais do Web Empréstimo (com comentários e linhas vazias) distribuídas em grupos. '
      'Cada um dos %s arquivos contados está em um único grupo; o total não mudou, só foi repartido. '
      'O Web Empréstimo é uma aplicação .NET (C#, ASP.NET Web Forms, serviços WCF/ASMX, Oracle e relatórios RDLC), por isso os grupos '
      'seguem essas tecnologias (T1 a T13 do documento <code>FUNCEF Contagem WebEmprestimo Prompts.md</code>) e não os grupos do quadro do '
      '<a href="quantidade-linhas-contab.html#distribuicao">Contab</a>, de onde vem o formato. '
      'O destaque de linhas migráveis mostra só as linhas de código a migrar (igual à coluna «Linhas de código» da linha %s: <strong>%s</strong>); '
      'o de linhas não migráveis permanece em linhas totais, com comentários e vazias. '
      'Em cada linha do quadro: linhas de código + comentários + vazias = linhas totais.</p>'
      % (br(T[1]), br(T[0]), LETRA_MIG, br(mig["cod"])))

    def cel(v, forte=False):
        a_, f_ = ("<strong>", "</strong>") if forte else ("", "")
        return "".join("<td>%s%s%s</td>" % (a_, x, f_) for x in
                       [br(v[k]) for k in ("itens", "arqs", "fis", "cod", "com", "bra")] + [pct(v["fis"], T[1])])
    hl = ' style="background:rgba(16,185,129,.14)"'
    hl2 = ' style="background:rgba(148,163,184,.14)"'
    w('<div class="table-wrap"><table><thead><tr><th>Nº</th><th>Grupo — o que contém</th><th>Itens</th>'
      '<th>Arquivos</th><th>Linhas totais</th><th>Linhas de código</th><th>Comentários</th><th>Vazias</th>'
      '<th>% do total</th></tr></thead><tbody>')
    w('<tr%s><td><strong>A</strong></td><td><strong>Total geral do Web Empréstimo</strong><br><small>Tudo o que foi contado: '
      'os arquivos de código da pasta <code>%s</code>, cada um uma única vez.</small></td>%s</tr>' % (hl2, e(PASTA_ROTULO), cel(tudo, True)))

    def linhas_grupo(lista):
        for chave, letra, _, nome, frase in lista:
            w('<tr><td><strong>%s</strong></td><td><strong>%s</strong><br><small>%s</small></td>%s</tr>'
              % (letra, nome, frase, cel(G[chave])))
            for s, rot in SUBGRUPOS.get(chave, ()):
                w('<tr><td></td><td>&nbsp;&nbsp;↳ %s</td>%s</tr>' % (rot, cel(S[s])))
    f_mig = " + ".join(g[1] for g in mig_g)
    f_nao = " + ".join(g[1] for g in nao_g)
    w('<tr><td colspan="9"><strong>O que será migrado</strong></td></tr>')
    linhas_grupo(mig_g)
    w('<tr%s><td><strong>%s</strong></td><td><strong>Total de linhas migráveis (%s)</strong><br><small>Soma dos grupos que serão '
      'migrados: o código próprio em uso, incluindo relatórios, serviços e scripts do banco.</small></td>%s</tr>'
      % (hl, LETRA_MIG, f_mig, cel(mig, True)))
    w('<tr><td colspan="9"><strong>O que não será migrado</strong></td></tr>')
    linhas_grupo(nao_g)
    w('<tr%s><td><strong>%s</strong></td><td><strong>Total de linhas não migráveis (%s)</strong><br><small>Soma dos grupos que ficam '
      'fora da migração.</small></td>%s</tr>' % (hl2, LETRA_NAO, f_nao, cel(nao, True)))
    w("</tbody></table></div>")

    somas = lambda lista, k: " + ".join(br(G[g[0]][k]) for g in lista)
    w('<div class="note-info"><p><strong>Fórmulas e conferência.</strong> '
      'Total de linhas migráveis (%s) = %s = %s = <strong>%s</strong> linhas totais (%s de código, %s comentários e %s vazias). '
      'Total não migrável (%s) = %s = %s = <strong>%s</strong>. '
      '%s + %s = %s + %s = <strong>%s</strong>; total publicado = %s; <strong>diferença = %s</strong>. '
      'Total geral (A) = %s de código + %s de comentário + %s vazias = %s. '
      'Arquivos: %s = %s (contados: %s).</p></div>'
      % (LETRA_MIG, f_mig, somas(mig_g, "fis"), br(mig["fis"]), br(mig["cod"]), br(mig["com"]), br(mig["bra"]),
         LETRA_NAO, f_nao, somas(nao_g, "fis"), br(nao["fis"]),
         LETRA_MIG, LETRA_NAO, br(mig["fis"]), br(nao["fis"]), br(tudo["fis"]), br(T[1]), br(dif),
         br(tudo["cod"]), br(tudo["com"]), br(tudo["bra"]), br(tudo["fis"]),
         " + ".join(br(G[g[0]]["arqs"]) for g in GRUPOS), br(tudo["arqs"]), br(T[0])))
    assert dif == 0   # se um dia o total mudar, este texto precisa trazer o novo valor, a diferença e o motivo
    w('<div class="note-info"><p><strong>Critério de migrável adotado (a confirmar com o solicitante).</strong> '
      'Foi considerado migrável o código próprio em uso (categoria A do quadro “Por categoria”), menos os arquivos que só identificam '
      'os projetos (<code>AssemblyInfo</code>). Ficaram como não migráveis o código gerado por ferramenta (categoria B), as bibliotecas de '
      'terceiros (C), o código fora da solução/legado (D) e a montagem, os testes e os scripts de instalação (E e <code>AssemblyInfo</code>). '
      'Se a equipe decidir migrar algum grupo não migrável (ou deixar de migrar um migrável, como os scripts do banco Oracle), basta '
      'somar ou subtrair as linhas do grupo; o total geral não muda.</p></div>')

    # layouts RDLC
    w('<h3 style="margin-top:1.5rem">Relatórios — layouts RDLC (fora do total)</h3>')
    w('<p class="desc">O desenho de cada relatório impresso fica em um arquivo <code>.rdlc</code> (ReportViewer), que é um artefato declarativo '
      'e não código: por isso os <strong>%s</strong> layouts (%s linhas) estão no <a href="#complementar">quadro complementar</a> e '
      '<strong>não somam</strong> às %s linhas do quadro acima. Dos %s, <strong>%s</strong> constam de projeto da solução e %s estão só na pasta '
      '(cópias e versões antigas). O código que emite os relatórios está no grupo %s. “Citado em” = fontes próprios em uso (<code>.cs</code>/<code>.aspx</code>) '
      'que citam o nome do arquivo fora de linhas de comentário; dois layouts com o mesmo nome em pastas diferentes aparecem com as mesmas citações.</p>'
      % (br(len(rdlc)), br(sum(r["a"]["fis"] for r in rdlc)), br(T[1]), br(len(rdlc)), br(len(rdlc_sln)), br(len(rdlc) - len(rdlc_sln)),
         GRUPO["relatorios"][1]))
    w('<div class="table-wrap"><table><thead><tr><th>#</th><th>Layout de relatório</th><th>Linhas</th><th>Em projeto da solução</th><th>Citado em</th></tr></thead><tbody>')
    for i, r in enumerate(rdlc, 1):
        w("<tr><td>%d</td><td><code>%s</code></td><td>%s</td><td>%s</td><td>%s</td></tr>"
          % (i, e(r["a"]["rel"]), br(r["a"]["fis"]), "sim" if r["a"]["projetos"] else "não",
             "; ".join("<code>%s</code>" % e("/".join(c.split("/")[-2:])) for c in r["cita"]) or "—"))
    w("</tbody></table></div>")

    # quantidades
    w('<h3 style="margin-top:1.5rem">Quantidade de itens por grupo</h3>')
    w('<p class="desc"><strong>Item</strong> = uma página, página mestra, controle, handler ou serviço web junto com o seu código '
      '(arquivo <code>.cs</code> de mesmo nome, o “code-behind”), ou um arquivo avulso (classe C#, script SQL, JavaScript, CSS, script de instalação). '
      'Por isso há mais arquivos que itens. Cada quantidade é o número de itens do grupo, listados abaixo e na coluna <code>grupo</code> da '
      '<a href="%s">lista por arquivo (CSV)</a>.</p>' % CSV_NAME)
    w('<div class="table-wrap"><table><thead><tr><th>Grupo</th><th>Itens</th><th>Como ler</th></tr></thead><tbody>')
    ler = {
        "comuns": "componentes, utilitários, scripts e estilos da própria equipe",
        "gerado": "arquivos gerados pelo Visual Studio (<code>*.designer.cs</code>, <code>Reference.cs</code> e DataSets)",
        "terceiros": "arquivos de bibliotecas de terceiros (JavaScript, CSS e tipos TypeScript)",
        "legado": "arquivos fora da solução (páginas antigas, cópias e exemplos)",
        "montagem": "arquivos de identificação dos projetos, o projeto de testes e os scripts de instalação e diagnóstico",
    }
    for chave, letra, _, nome, _f in GRUPOS:
        como = ler.get(chave) or " + ".join("%s %s" % (br(S[s]["itens"]), rot) for s, rot in SUBGRUPOS[chave])
        w("<tr><td>%s — %s</td><td>%s</td><td>%s</td></tr>" % (letra, nome, br(G[chave]["itens"]), como))
    w("<tr><td><strong>Total</strong></td><td><strong>%s</strong></td><td>%s itens migráveis + %s não migráveis</td></tr>"
      % (br(tudo["itens"]), br(mig["itens"]), br(nao["itens"])))
    w("</tbody></table></div>")

    # listas
    def tot_item(it):
        v = _acc()
        for a in it["arqs"]:
            _add(v, a)
        return v

    def tabela_itens(chave):
        its = [it for it in d["itens"].values() if it["dono"]["g"] == chave]
        w('<div class="table-wrap"><table><thead><tr><th>#</th><th>Item</th><th>Tipo</th><th>Arquivos</th><th>Linhas totais</th>'
          '<th>Linhas de código</th><th>Comentários</th><th>Vazias</th></tr></thead><tbody>')
        for i, it in enumerate(its, 1):
            v = tot_item(it)
            w("<tr><td>%d</td><td><code>%s</code></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
              % (i, e(it["dono"]["rel"]), ROTULO_SUB[it["dono"]["sub"]].split(" (")[0], br(v["arqs"]), br(v["fis"]), br(v["cod"]),
                 br(v["com"]), br(v["bra"])))
        w("</tbody></table></div>")
        assert len(its) == G[chave]["itens"]

    def tabela_pastas(chave):
        por = OrderedDict()
        for it in d["itens"].values():
            if it["dono"]["g"] != chave:
                continue
            rel = it["dono"]["rel"]
            pasta = "/".join(rel.split("/")[:2]) if rel.count("/") > 1 else (rel.split("/")[0] if "/" in rel else "(raiz da pasta do módulo)")
            v = por.setdefault(pasta, _acc())
            v["itens"] += 1
            for a in it["arqs"]:
                _add(v, a)
        w('<div class="table-wrap"><table><thead><tr><th>Pasta</th><th>Itens</th><th>Arquivos</th><th>Linhas totais</th>'
          '<th>Linhas de código</th><th>Comentários</th><th>Vazias</th></tr></thead><tbody>')
        for pasta in sorted(por, key=str.casefold):
            v = por[pasta]
            w("<tr><td><code>%s</code></td>%s</tr>" % (e(pasta), "".join("<td>%s</td>" % br(v[k]) for k in ("itens", "arqs", "fis", "cod", "com", "bra"))))
        v = G[chave]
        w("<tr><td><strong>Total do grupo</strong></td>%s</tr>"
          % "".join("<td><strong>%s</strong></td>" % br(v[k]) for k in ("itens", "arqs", "fis", "cod", "com", "bra")))
        w("</tbody></table></div>")
        assert sum(x["itens"] for x in por.values()) == v["itens"] and sum(x["fis"] for x in por.values()) == v["fis"]

    w('<h3 style="margin-top:1.5rem">Itens de cada grupo</h3>')
    for chave, letra, _, nome, _f in GRUPOS:
        v = G[chave]
        w('<details><summary><strong>%s — %s</strong> — %s itens, %s arquivos, %s linhas</summary>'
          % (letra, nome, br(v["itens"]), br(v["arqs"]), br(v["fis"])))
        if chave in ("telas", "relatorios", "servicos"):
            tabela_itens(chave)
        else:
            w('<p class="desc">Resumo por pasta; a relação item a item está na coluna <code>grupo</code> da '
              '<a href="%s">lista por arquivo (CSV)</a>.</p>' % CSV_NAME)
            tabela_pastas(chave)
        w("</details>")

    # critérios
    N = lambda c: "<strong>%s — %s:</strong>" % (GRUPO[c][1], GRUPO[c][3])
    w('<h3 style="margin-top:1.5rem">Como cada arquivo foi colocado em um grupo</h3>')
    w('<p class="desc">Só a pasta <code>%s</code> foi usada: a categoria já publicada em “Por categoria”, o tipo do arquivo, o projeto da solução '
      'a que pertence, a pasta e o que o próprio fonte cita. As regras são aplicadas nesta ordem e o arquivo fica no primeiro grupo que servir; '
      'o código de uma página (<code>.aspx.cs</code>, <code>.master.cs</code>, <code>.ascx.cs</code>, <code>.ashx.cs</code>, <code>.asmx.cs</code>) '
      'acompanha sempre a sua página. O motivo de cada arquivo está na coluna <code>criterio_do_grupo</code> do CSV.</p>' % e(PASTA_ROTULO))
    w("<ol>")
    w("<li>%s arquivos da categoria D (não incluídos em projeto da solução, páginas <code>old-*</code>, cópia de biblioteca, avulsos da raiz).</li>" % N("legado"))
    w("<li>%s arquivos da categoria C (jQuery, jQuery UI, Popper.js, seletor de cores), inclusive os minificados.</li>" % N("terceiros"))
    w("<li>%s arquivos da categoria B (<code>*.designer.cs</code>, <code>Reference.cs</code> de Service References e fontes com cabeçalho <code>&lt;auto-generated&gt;</code>).</li>" % N("gerado"))
    w("<li>%s arquivos da categoria E (scripts <code>.bat</code>/<code>.ps1</code> e o projeto de testes) e os <code>AssemblyInfo*.cs</code> dos projetos da solução, que só trazem nome e versão do projeto.</li>" % N("montagem"))
    w("<li>%s páginas <code>.aspx</code> em que a página ou o seu código usa <code>ReportViewer</code>/<code>LocalReport</code> (RDLC), <code>Aspose.Words</code> ou <code>iTextSharp</code>; "
      "e as classes sem página das pastas <code>Boleto</code>, <code>Relatorio</code> e <code>Reports</code> do projeto web (rotinas de apoio).</li>" % N("relatorios"))
    w("<li>%s as demais páginas <code>.aspx</code>, as páginas mestras <code>.master</code>, o controle de usuário <code>.ascx</code> e o handler <code>.ashx</code>, com o seu código.</li>" % N("telas"))
    w("<li>%s arquivos <code>.svc</code> e <code>.asmx</code> e o código dos projetos <code>Servicos</code>, <code>Servicos.Objetos</code>, <code>ServicosWeb</code>, <code>Web.Proxies</code> e <code>Conector</code>.</li>" % N("servicos"))
    w("<li>%s scripts <code>.sql</code> e o código dos projetos <code>AcessoDados</code> e <code>AcessoDados.Objetos</code>.</li>" % N("dados"))
    w("<li>%s código dos projetos <code>Negocio</code>, <code>ObjetosNegocio</code> (regras) e <code>Tipos</code> (tipos de dados).</li>" % N("regras"))
    w("<li>%s todo o restante do código próprio em uso — projeto <code>Web.Componentes</code>, classes de apoio sem página do projeto web, "
      "JavaScript, CSS e HTML da própria equipe e a folha de estilo gerada em tempo de execução (<code>EstilosDinamicos.aspx</code>, que devolve CSS e não é tela).</li>" % N("comuns"))
    w("</ol>")
    w('<p class="desc"><strong>Limites desta leitura:</strong> a classificação é estática (o sistema não foi executado). Uma página que tem tela e também emite '
      'documento (por exemplo, a renegociação que imprime o boleto) fica em um único grupo — %s — pela ordem das regras. '
      'Tela = página do projeto web em uso; não foi verificado se cada página é alcançada por um item de menu. '
      'A quantidade de relatórios é a de layouts <code>.rdlc</code> existentes na pasta, incluídas cópias e versões antigas, sinalizadas na coluna “Em projeto da solução”.</p>'
      % GRUPO["relatorios"][1])
    w("</section>\n")
    return "\n".join(o)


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
                "comentarios", "codigo", "hash", "situacao", "motivo",
                "grupo", "migravel", "item", "criterio_do_grupo"])
    for a in lev["arquivos"]:
        num = ["" if a[k] is None else a[k] for k in ("fis", "bra", "com", "cod")]
        if a.get("g"):
            g = GRUPO[a["g"]]
            dist = ["%s - %s" % (g[1], g[3]) + (" / " + ROTULO_SUB[a["sub"]] if a["sub"] else ""),
                    "sim" if g[2] else "não", a["item"]["rel"], a["porque"]]
        else:
            dist = ["", "", "", ""]
        w.writerow([a["rel"], a["projeto"], a["ext"], a["cat"]] + num + [a["hash"], a["situacao"], a["motivo"]] + dist)
    return buf.getvalue()


def gerar_html(lev, dist, card, data):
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

    # 1b. distribuição por grupo (PFC-101)
    w(render_distribuicao(lev, dist))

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
    dist = distribuir(lev)
    saidas = {p_html: gerar_html(lev, dist, args.card, data), p_csv: gerar_csv(lev)}
    contados = [a for a in lev["arquivos"] if a["situacao"] == "contado"]
    t = soma(contados)
    print("arquivos examinados: %d | contados: %d | linhas totais: %s | brancos: %s | comentários: %s | código: %s"
          % (len(lev["arquivos"]), t[0], br(t[1]), br(t[2]), br(t[3]), br(t[4])))
    for chave, letra, migra, nome, _ in GRUPOS:
        v = dist["grupos"][chave]
        print("  %s %-52s %-13s itens %4d | arquivos %4d | linhas %8s | código %8s"
              % (letra, nome, "migrável" if migra else "não migrável", v["itens"], v["arqs"], br(v["fis"]), br(v["cod"])))
    print("  migrável: %s linhas (%s de código) | não migrável: %s | soma: %s | diferença para o total: %d"
          % (br(dist["mig"]["fis"]), br(dist["mig"]["cod"]), br(dist["nao"]["fis"]), br(dist["tudo"]["fis"]),
             dist["tudo"]["fis"] - t[1]))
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
