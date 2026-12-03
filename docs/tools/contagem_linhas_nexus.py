#!/usr/bin/env python3
"""PFC-81 — Quantidade de linhas da pasta "Migração NEXUS" (sem duplicidade).

Uso (a partir da raiz do repositório):
    python3 -B docs/tools/contagem_linhas_nexus.py            # imprime o resumo da contagem
    python3 -B docs/tools/contagem_linhas_nexus.py --write    # (re)gera docs1/recontagem-nexus/quantidade-linhas.html
    python3 -B docs/tools/contagem_linhas_nexus.py --check    # recontagem independente: a página tem de ser idêntica

Regras (todas aplicadas SÓ aos arquivos dentro de "Migração NEXUS"; nenhum arquivo de fora da pasta e nenhum
número de documentação — INVENTARIO.md, inventario-arquivos.csv, inventario.html, Analise_linhas_dependencias.md
ou outros scripts — é usado como fonte de dados):

  1. Arquivos contados: fontes Delphi em texto — .pas, .dfm (formato texto), .inc, .dpr e .dpk. Cada arquivo é
     identificado pelo caminho e entra UMA única vez no total. Ficam fora da contagem (e são listados na página):
     .dfm em formato binário (não têm linhas de texto), binários (.res, .dcr, .xls ...), configurações de IDE
     (.dof, .cfg, .dti, .bpg ...), cópias de segurança (._pas, ._dfm) e a documentação da pasta.
  2. Classificação de cada linha (fim de linha CR, LF ou CRLF):
       * branco      — só espaços/tabulações (ou o caractere de fim de arquivo ^Z);
       * comentário  — só comentário Pascal ({ }, (* *) ou //), fora de strings; diretivas {$ } e (*$ *) são código;
       * código      — qualquer outra linha (inclui linhas com código e comentário).
     Nos .dfm não há comentário: toda linha não branca é código. Código = total − brancos − comentários.
  3. Pastas: BENEFICIOPREV, CONTRIBUICAOPREV e FOLHA são os módulos; toda outra pasta de primeiro nível é uma
     dependência.
  4. Uso de dependências por módulo: fechamento a partir de todos os fontes da pasta do módulo e dos pacotes da
     linha Packages= dos .dof do módulo, seguindo uses (inclusive "X in 'caminho'"), requires e contains dos .dpk
     e {$I arquivo}; os nomes são resolvidos só contra arquivos da própria pasta "Migração NEXUS" (units do Delphi
     /VCL/terceiros não existem nela e são ignoradas).
  5. Atribuição: as linhas de cada pasta de dependência vão inteiras para o PRIMEIRO módulo que a usa, na ordem
     BENEFICIOPREV → CONTRIBUICAOPREV → FOLHA; para os outros módulos que também a usam aparece "já contada" (0).
"""
import argparse
import html
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
NEXUS_NAME = "Migração NEXUS"
NEXUS = REPO / NEXUS_NAME
PAGE = REPO / "docs1" / "recontagem-nexus" / "quantidade-linhas.html"
MODULES = ["BENEFICIOPREV", "CONTRIBUICAOPREV", "FOLHA"]  # ordem de atribuição das dependências
MODULE_LABEL = {"BENEFICIOPREV": "BENEFICIOPREV", "CONTRIBUICAOPREV": "CONTRIBUICAOPREV", "FOLHA": "FOLHA"}
SOURCE_EXT = [".pas", ".dfm", ".inc", ".dpr", ".dpk"]
PASCAL_EXT = {".pas", ".inc", ".dpr", ".dpk"}
BLANK_CHARS = " \t\f\v\x1a"


# ---------------------------------------------------------------------------------------------------------------
# Leitura e classificação de linhas
# ---------------------------------------------------------------------------------------------------------------
def read_text(path):
    return path.read_bytes().decode("latin-1")  # 1 byte = 1 caractere: não altera a contagem de linhas


def split_lines(text):
    # CR, LF e CRLF terminam uma linha; uma última linha sem terminador também conta.
    # (str.splitlines não serve: também quebraria em \x85, \x1c ... que são caracteres válidos em cp1252.)
    lines = re.split(r"\r\n|\r|\n", text)
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def classify_pascal(lines):
    """Devolve (brancos, comentários, código) de um fonte Pascal."""
    blank = comment = code = 0
    state = None  # None | "{" | "(*"
    for line in lines:
        if not line.strip(BLANK_CHARS):
            blank += 1
            continue
        has_code = has_comment = False
        i, n = 0, len(line)
        while i < n:
            ch = line[i]
            if state == "{":
                j = line.find("}", i)
                has_comment = True
                if j < 0:
                    i = n
                else:
                    state, i = None, j + 1
                continue
            if state == "(*":
                j = line.find("*)", i)
                has_comment = True
                if j < 0:
                    i = n
                else:
                    state, i = None, j + 2
                continue
            if ch in BLANK_CHARS:
                i += 1
            elif ch == "'":
                has_code = True
                j = i + 1
                while j < n:
                    if line[j] == "'":
                        if j + 1 < n and line[j + 1] == "'":
                            j += 2
                            continue
                        break
                    j += 1
                i = j + 1
            elif ch == "/" and line.startswith("//", i):
                has_comment = True
                i = n
            elif ch == "{":
                if line.startswith("{$", i):  # diretiva de compilação = código
                    has_code = True
                    j = line.find("}", i)
                    i = n if j < 0 else j + 1  # diretivas não atravessam linhas nos fontes Delphi 5
                else:
                    state, i = "{", i + 1
            elif ch == "(" and line.startswith("(*", i):
                if line.startswith("(*$", i):
                    has_code = True
                    j = line.find("*)", i)
                    i = n if j < 0 else j + 2
                else:
                    state, i = "(*", i + 2
            else:
                has_code = True
                i += 1
        if has_code:
            code += 1
        elif has_comment:
            comment += 1
        else:  # não acontece: linha não branca sem código só pode ter comentário
            code += 1
    return blank, comment, code


def count_file(path):
    text = read_text(path)
    lines = split_lines(text)
    if path.suffix.lower() in PASCAL_EXT:
        b, c, k = classify_pascal(lines)
    else:  # .dfm texto: sem comentários
        b = sum(1 for ln in lines if not ln.strip(BLANK_CHARS))
        c, k = 0, len(lines) - b
    assert b + c + k == len(lines)
    return {"total": len(lines), "blank": b, "comment": c, "code": k}


# ---------------------------------------------------------------------------------------------------------------
# Inventário da pasta
# ---------------------------------------------------------------------------------------------------------------
def rel(path):
    return path.relative_to(NEXUS).as_posix()


def top_folder(path):
    parts = path.relative_to(NEXUS).parts
    return parts[0] if len(parts) > 1 else "(raiz)"


def scan():
    counted, excluded = [], []
    for dirpath, dirnames, filenames in os.walk(NEXUS):
        dirnames.sort()
        for name in sorted(filenames):
            p = Path(dirpath) / name
            ext = p.suffix.lower()
            if ext not in SOURCE_EXT:
                excluded.append((p, ext or "(sem extensão)", "não é fonte Delphi em texto"))
                continue
            if ext == ".dfm":
                head = p.read_bytes()[:4]
                if head[:1] == b"\xff" or head == b"TPF0":
                    excluded.append((p, ".dfm (binário)", "formulário em formato binário — sem linhas de texto"))
                    continue
            counted.append(p)
    return counted, excluded


# ---------------------------------------------------------------------------------------------------------------
# Uso de dependências (fechamento por uses/requires/contains/{$I})
# ---------------------------------------------------------------------------------------------------------------
TOKEN = re.compile(r"\{\$[^}]*\}|\(\*\$.*?\*\)|\{[^}]*\}|\(\*.*?\*\)|//[^\r\n]*|'(?:[^'\r\n]|'')*'|[A-Za-z_][\w.]*|.",
                   re.S)


def tokens(text):
    out, includes = [], []
    for m in TOKEN.finditer(text):
        t = m.group(0)
        if t.startswith("{$") or t.startswith("(*$"):
            body = t[2:-1] if t.startswith("{$") else t[3:-2]
            mi = re.match(r"(?i)(?:I|INCLUDE)\s+([^\s+\-][^}]*)$", body.strip())
            if mi:
                includes.append(mi.group(1).strip().strip("'"))
            continue
        if t[0] in "{(/" and (t.startswith("{") or t.startswith("(*") or t.startswith("//")):
            continue
        if t.isspace():
            continue
        out.append(t)
    return out, includes


def clauses(path):
    """Devolve lista de (palavra, nome, caminho_ou_None) e a lista de includes."""
    toks, includes = tokens(read_text(path))
    keys = {"uses"} | ({"requires", "contains"} if path.suffix.lower() == ".dpk" else set())
    items, i = [], 0
    while i < len(toks):
        kw = toks[i].lower()
        if kw in keys:
            i += 1
            while i < len(toks) and toks[i] != ";":
                name = toks[i]
                in_path = None
                if i + 2 < len(toks) and toks[i + 1].lower() == "in" and toks[i + 2].startswith("'"):
                    in_path = toks[i + 2][1:-1].replace("''", "'")
                    i += 2
                if re.match(r"[A-Za-z_]", name):
                    items.append((kw, name, in_path))
                i += 1
                while i < len(toks) and toks[i] not in (",", ";"):
                    i += 1
                if i < len(toks) and toks[i] == ",":
                    i += 1
        i += 1
    return items, includes


class Resolver:
    def __init__(self, files):
        self.by_lower_path = {rel(p).lower(): p for p in files}
        self.units = defaultdict(list)
        self.packages = defaultdict(list)
        self.by_name = defaultdict(list)
        for p in files:
            ext = p.suffix.lower()
            self.by_name[p.name.lower()].append(p)
            if ext == ".pas":
                self.units[p.stem.lower()].append(p)
            elif ext == ".dpk":
                self.packages[p.stem.lower()].append(p)
        self.ambiguous = set()

    def path(self, base, target):
        target = target.replace("\\", "/")
        m = re.match(r"(?i)^[a-z]:/projetoscm5/(.*)$", target)
        cand = m.group(1) if m else posixpath_join(rel(base.parent) if base.parent != NEXUS else "", target)
        return self.by_lower_path.get(cand.lower())

    def pick(self, module, base, cands, key):
        """Nome com mais de um arquivo candidato: resolve como o compilador do programa do módulo.

        1. mesma pasta do fonte que faz a referência; 2. pasta do próprio módulo (SearchPath do programa);
        3. pastas que não são de módulo. Nunca a unit homônima de OUTRO módulo (ex.: FPrincipal).
        """
        if len(cands) <= 1:
            return cands
        for rule in (lambda c: c.parent == base.parent,
                     lambda c: top_folder(c) == module,
                     lambda c: top_folder(c) not in MODULES):
            sel = [c for c in cands if rule(c)]
            if len(sel) == 1:
                return sel
            if sel:
                cands = sel
                break
        self.ambiguous.add(f"{key} ({module})")
        return sorted(cands, key=rel)  # sem como decidir: todas as candidatas entram no fechamento

    def unit(self, module, base, name, in_path):
        if in_path:
            p = self.path(base, in_path)
            if p:
                return [p]
        return self.pick(module, base, self.units.get(name.lower(), []), name.lower())

    def package(self, module, base, name):
        return self.pick(module, base, self.packages.get(name.lower(), []), name.lower() + ".dpk")

    def include(self, module, base, name):
        p = self.path(base, name)
        if p:
            return [p]
        return self.pick(module, base, self.by_name.get(Path(name.replace("\\", "/")).name.lower(), []),
                         name.lower())


def posixpath_join(a, b):
    parts = [x for x in (a + "/" + b).split("/") if x not in ("", ".")]
    out = []
    for x in parts:
        if x == "..":
            if out:
                out.pop()
        else:
            out.append(x)
    return "/".join(out)


def dof_packages(path):
    for line in read_text(path).splitlines():
        if line.lower().startswith("packages="):
            return [x.strip() for x in line.split("=", 1)[1].split(";") if x.strip()]
    return []


CLAUSES = {}


def closure(module, counted, resolver):
    code_files = [p for p in counted if p.suffix.lower() in PASCAL_EXT]
    seeds = [p for p in code_files if top_folder(p) == module]
    for dof in sorted((NEXUS / module).rglob("*")):
        if dof.is_file() and dof.suffix.lower() == ".dof":
            for pkg in dof_packages(dof):
                seeds += resolver.package(module, dof, pkg)
    seen, stack = set(), list(seeds)
    cache = CLAUSES
    while stack:
        f = stack.pop()
        if f in seen:
            continue
        seen.add(f)
        if f not in cache:
            cache[f] = clauses(f)
        items, includes = cache[f]
        for kw, name, in_path in items:
            stack += (resolver.package(module, f, name) if kw == "requires"
                      else resolver.unit(module, f, name, in_path))
        for inc in includes:
            stack += resolver.include(module, f, inc)
    return seen


# ---------------------------------------------------------------------------------------------------------------
# Contagem completa
# ---------------------------------------------------------------------------------------------------------------
def zero():
    return {"files": 0, "total": 0, "blank": 0, "comment": 0, "code": 0}


def add(acc, c):
    acc["files"] += 1
    for k in ("total", "blank", "comment", "code"):
        acc[k] += c[k]


def compute():
    counted, excluded = scan()
    per_file = {p: count_file(p) for p in counted}
    assert len(per_file) == len(set(rel(p) for p in counted))  # cada caminho uma vez só

    total, by_ext, by_folder = zero(), defaultdict(zero), defaultdict(zero)
    for p, c in per_file.items():
        add(total, c)
        add(by_ext[p.suffix.lower()], c)
        add(by_folder[top_folder(p)], c)

    resolver = Resolver(counted)
    folders = sorted(by_folder)
    deps = [f for f in folders if f not in MODULES]
    uses = {}
    for m in MODULES:
        reached = closure(m, counted, resolver)
        uses[m] = sorted({top_folder(p) for p in reached} - {m} - set(MODULES))
    owner = {}
    for d in deps:
        owner[d] = next((m for m in MODULES if d in uses[m]), None)

    dep_total = zero()
    for d in deps:
        for k in dep_total:
            dep_total[k] += by_folder[d][k]
    per_module = {}
    for m in MODULES:
        acc = dict(by_folder[m])
        acc_dep = zero()
        for d in deps:
            if owner[d] == m:
                for k in acc_dep:
                    acc_dep[k] += by_folder[d][k]
        per_module[m] = {"own": acc, "deps": acc_dep}
    unattributed = [d for d in deps if owner[d] is None]

    # Conferências (AC2, AC4, AC5)
    assert total["total"] == total["blank"] + total["comment"] + total["code"]
    assert total["total"] == sum(c["total"] for c in per_file.values())
    assert total["total"] == sum(v["total"] for v in by_folder.values())
    assert total["total"] == sum(v["total"] for v in by_ext.values())
    assert dep_total["total"] == sum(per_module[m]["deps"]["total"] for m in MODULES) + \
        sum(by_folder[d]["total"] for d in unattributed)
    assert total["total"] == dep_total["total"] + sum(by_folder[m]["total"] for m in MODULES)

    return {"total": total, "by_ext": dict(by_ext), "by_folder": dict(by_folder), "deps": deps, "uses": uses,
            "owner": owner, "dep_total": dep_total, "per_module": per_module, "unattributed": unattributed,
            "excluded": excluded, "ambiguous": sorted(resolver.ambiguous)}


# ---------------------------------------------------------------------------------------------------------------
# Página HTML
# ---------------------------------------------------------------------------------------------------------------
def fmt(n):
    return f"{n:,}".replace(",", ".")


def pct(a, b):
    return (f"{100 * a / b:.1f}".replace(".", ",") + "%") if b else "—"


def render(r):
    t = r["total"]
    e = html.escape
    out = []
    w = out.append
    w("""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Quantidade de linhas — Recontagem Nexus — Blueprint AS-IS</title>
<link rel="stylesheet" href="../assets/css/style.css">
</head>
<body>
<!-- PFC-81/PFC-82 — gerado por docs/tools/contagem_linhas_nexus.py --write; não editar manualmente.
     Conferência: python3 -B docs/tools/contagem_linhas_nexus.py --check -->
<header>
  <div class="badge">Blueprint AS-IS — Delphi 5 — PFC-81</div>
  <h1>🧮 Quantidade de linhas — Migração NEXUS</h1>
  <p>Linhas de código-fonte da pasta <code>Migração NEXUS</code> (BENEFICIOPREV, CONTRIBUICAOPREV e FOLHA com as suas dependências), cada arquivo e cada dependência contados uma única vez.</p>
</header>
<nav>
  <a href="index.html">⬅ Recontagem Nexus</a>
  <a href="recontagem-nexus.html">📊 Consolidado</a>
  <a href="../pontos-de-funcao/metodologia.html">📜 Metodologia da contagem</a>
  <a href="../index.html">⬅ Voltar ao Blueprint</a>
</nav>

<main>
""")
    w('<section id="totais"><div class="section-title">🧮 Totais da pasta Migração NEXUS</div>\n<div class="stats">\n')
    for n, label in ((t["total"], "Linhas totais"), (t["blank"], "Linhas em branco"),
                     (t["comment"], "Linhas de comentário"), (t["code"], "Linhas de código")):
        w(f'  <div class="stat"><div class="n">{fmt(n)}</div><div class="l">{label}</div></div>\n')
    w("</div>\n")
    w(f'<p class="desc">Linhas de código = linhas totais − brancos − comentários: {fmt(t["total"])} − {fmt(t["blank"])} − '
      f'{fmt(t["comment"])} = <strong>{fmt(t["code"])}</strong>. {fmt(t["files"])} arquivos-fonte contados, cada '
      f'caminho uma única vez; o total é a soma das linhas de todos os arquivos únicos.</p>\n')
    w('<div class="note-info"><p><strong>Fonte dos números:</strong> recontagem direta dos arquivos dentro da pasta '
      '<code>Migração NEXUS</code>. Nenhum arquivo fora dela (as pastas homônimas da raiz, como <code>FOLHA</code>, '
      '<code>SHARED</code> ou <code>CM</code>, não entram) e nenhum número de documentação '
      '(<code>INVENTARIO.md</code>, <code>inventario-arquivos.csv</code>, <code>inventario.html</code>, '
      '<code>Analise_linhas_dependencias.md</code>) foi usado. Esta contagem de linhas complementa a recontagem SFP '
      '(PFC-77) e não altera os totais de pontos de função.</p></div>\n</section>\n\n')

    # Por tipo
    w('<section id="por-tipo"><div class="section-title">📄 Por tipo de arquivo</div>\n<div class="table-wrap"><table>'
      '<thead><tr><th>Tipo</th><th>Arquivos</th><th>Linhas totais</th><th>Brancos</th><th>Comentários</th>'
      '<th>Linhas de código</th></tr></thead><tbody>\n')
    for ext in SOURCE_EXT:
        v = r["by_ext"].get(ext)
        if v:
            w(f'<tr><td><code>{ext}</code></td><td>{fmt(v["files"])}</td><td>{fmt(v["total"])}</td><td>{fmt(v["blank"])}'
              f'</td><td>{fmt(v["comment"])}</td><td>{fmt(v["code"])}</td></tr>\n')
    w(f'<tr><td><strong>Total</strong></td><td><strong>{fmt(t["files"])}</strong></td><td><strong>{fmt(t["total"])}'
      f'</strong></td><td><strong>{fmt(t["blank"])}</strong></td><td><strong>{fmt(t["comment"])}</strong></td><td>'
      f'<strong>{fmt(t["code"])}</strong></td></tr>\n</tbody></table></div>\n</section>\n\n')

    # Tamanho por módulo — imediatamente antes de Por pasta (PFC-82)
    w('<section id="por-modulo"><div class="section-title">Tamanho por módulo (pasta do módulo + dependências '
      'atribuídas)</div>\n'
      '<div class="table-wrap"><table><thead><tr><th>Módulo</th><th>Linhas da pasta do módulo</th>'
      '<th>Linhas de dependências atribuídas</th><th>Total</th><th>Linhas de código</th></tr></thead><tbody>\n')
    gt = gc = 0
    for m in MODULES:
        pm = r["per_module"][m]
        tot = pm["own"]["total"] + pm["deps"]["total"]
        cod = pm["own"]["code"] + pm["deps"]["code"]
        gt, gc = gt + tot, gc + cod
        w(f"<tr><td><code>{m}</code></td><td>{fmt(pm['own']['total'])}</td><td>{fmt(pm['deps']['total'])}</td>"
          f"<td>{fmt(tot)}</td><td>{fmt(cod)}</td></tr>\n")
    w(f"<tr><td><strong>Total</strong></td><td></td><td></td><td><strong>{fmt(gt)}</strong></td><td><strong>{fmt(gc)}"
      f"</strong></td></tr>\n</tbody></table></div>\n")
    w(f'<p class="desc">A soma por módulo ({fmt(gt)} linhas, {fmt(gc)} de código) é igual ao total da pasta '
      f'({fmt(t["total"])} / {fmt(t["code"])}): nenhum arquivo e nenhuma dependência é contado duas vezes.</p>\n'
      if gt == t["total"] else
      f'<p class="desc">A soma por módulo ({fmt(gt)}) mais as dependências não referenciadas é igual ao total da pasta '
      f'({fmt(t["total"])}).</p>\n')
    w("</section>\n\n")

    # Por pasta
    w('<section id="por-pasta"><div class="section-title">📂 Por pasta (módulos e dependências)</div>\n'
      '<p class="desc">Cada pasta de primeiro nível da <code>Migração NEXUS</code>, cada arquivo em uma única pasta.</p>\n'
      '<div class="table-wrap"><table><thead><tr><th>Parcela</th><th>Arquivos</th><th>Linhas totais (Brancos e '
      'Comentários)</th><th>Linhas de código</th></tr></thead><tbody>\n')

    def row(label, v, strong=False):
        s, es = ("<strong>", "</strong>") if strong else ("", "")
        return (f'<tr><td>{s}{label}{es}</td><td>{s}{fmt(v["files"])}{es}</td><td>{s}{fmt(v["total"])}{es} '
                f'({fmt(v["blank"])} e {fmt(v["comment"])})</td><td>{s}{fmt(v["code"])}{es}</td></tr>\n')
    mod_sum = zero()
    for m in MODULES:
        v = r["by_folder"][m]
        w(row(f"Módulo <code>{m}</code>", v))
        for k in mod_sum:
            mod_sum[k] += v[k]
    w(row("Subtotal dos módulos", mod_sum, True))
    for d in r["deps"]:
        w(row(f"Dependência <code>{e(d)}</code>", r["by_folder"][d]))
    w(row("Subtotal das dependências (únicas)", r["dep_total"], True))
    w(row("Total Migração NEXUS", t, True))
    w("</tbody></table></div>\n</section>\n\n")

    # Dependências por módulo
    w(f'<section id="dependencias"><div class="section-title">🔗 Linhas únicas das dependências por módulo '
      f'({len(r["deps"])} dependências)</div>\n'
      '<p class="desc">As linhas de cada pasta de dependência entram uma única vez, no <strong>primeiro módulo que a '
      'usa</strong>, na ordem BENEFICIOPREV → CONTRIBUICAOPREV → FOLHA. Nos outros módulos que também a usam aparece '
      '<em>já contada</em> (0 linha); “—” indica que o módulo não usa a dependência. O uso é obtido dos próprios fontes '
      'da pasta: <code>uses</code> (inclusive <code>X in \'caminho\'</code>), <code>requires</code>/<code>contains</code>'
      ' dos <code>.dpk</code>, pacotes da linha <code>Packages=</code> dos <code>.dof</code> do módulo e '
      '<code>{$I arquivo}</code>, de forma transitiva.</p>\n'
      '<div class="table-wrap"><table><thead><tr><th>Dependência</th>')
    for m in MODULES:
        w(f"<th>{m}</th>")
    w("<th>Total (linhas únicas)</th><th>Linhas de código</th></tr></thead><tbody>\n")
    for d in r["deps"]:
        v = r["by_folder"][d]
        w(f"<tr><td><code>{e(d)}</code></td>")
        for m in MODULES:
            if r["owner"][d] == m:
                w(f"<td>{fmt(v['total'])}</td>")
            elif d in r["uses"][m]:
                w('<td class="desc">já contada (0)</td>')
            else:
                w("<td>—</td>")
        w(f"<td>{fmt(v['total'])}</td><td>{fmt(v['code'])}</td></tr>\n")
    if r["unattributed"]:
        ua = sum(r["by_folder"][d]["total"] for d in r["unattributed"])
        w(f'<tr><td colspan="{len(MODULES) + 1}">Não referenciadas por nenhum módulo</td><td>{fmt(ua)}</td><td></td></tr>\n')
    w("<tr><td><strong>Total</strong></td>")
    for m in MODULES:
        w(f"<td><strong>{fmt(r['per_module'][m]['deps']['total'])}</strong></td>")
    w(f"<td><strong>{fmt(r['dep_total']['total'])}</strong></td><td><strong>{fmt(r['dep_total']['code'])}</strong>"
      "</td></tr>\n</tbody></table></div>\n</section>\n\n")

    # Regras e exclusões
    exc = defaultdict(lambda: [0, ""])
    for p, kind, why in r["excluded"]:
        exc[kind][0] += 1
        exc[kind][1] = why
    w('<section id="regras"><div class="section-title">📜 Regras da contagem</div>\n<ul>\n'
      '<li><strong>Arquivos contados:</strong> fontes Delphi em texto — <code>.pas</code>, <code>.dfm</code> (formato '
      'texto), <code>.inc</code>, <code>.dpr</code> e <code>.dpk</code>. Cada arquivo é identificado pelo caminho dentro '
      'da pasta e entra uma única vez.</li>\n'
      '<li><strong>Branco:</strong> linha só com espaços/tabulações. <strong>Comentário:</strong> linha só com comentário '
      'Pascal (<code>{ }</code>, <code>(* *)</code> ou <code>//</code>, fora de strings). <strong>Código:</strong> todas as '
      'outras linhas, inclusive as que misturam código e comentário e as diretivas <code>{$ }</code>. Os <code>.dfm</code>'
      ' não têm comentário.</li>\n'
      '<li><strong>Módulos:</strong> as pastas <code>BENEFICIOPREV</code>, <code>CONTRIBUICAOPREV</code> e '
      '<code>FOLHA</code>. <strong>Dependências:</strong> todas as outras pastas de primeiro nível da '
      '<code>Migração NEXUS</code>.</li>\n'
      '<li><strong>Atribuição:</strong> uma dependência usada por mais de um módulo entra só no primeiro, na ordem '
      'BENEFICIOPREV → CONTRIBUICAOPREV → FOLHA.</li>\n'
      '<li><strong>Reprodução:</strong> <code>python3 -B docs/tools/contagem_linhas_nexus.py --check</code> reconta a '
      'pasta e confere que esta página é idêntica ao resultado.</li>\n</ul>\n'
      '<h3 style="margin-top:1.5rem">Arquivos da pasta fora da contagem de linhas</h3>\n'
      '<div class="table-wrap"><table><thead><tr><th>Tipo</th><th>Arquivos</th><th>Motivo</th></tr></thead><tbody>\n')
    for kind in sorted(exc, key=lambda k: (-exc[k][0], k)):
        w(f"<tr><td><code>{e(kind)}</code></td><td>{fmt(exc[kind][0])}</td><td>{e(exc[kind][1])}</td></tr>\n")
    w("</tbody></table></div>\n</section>\n\n</main>\n\n<footer>\n"
      "<p>Blueprint AS-IS — PFC-81 — Quantidade de linhas da Migração NEXUS — Módulos BENEFICIOPREV, CONTRIBUICAOPREV e "
      "FOLHA | Sistema legado Delphi 5 | pt-BR</p>\n</footer>\n</body>\n</html>\n")
    return "".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--write", action="store_true", help="gera a página")
    g.add_argument("--check", action="store_true", help="reconta e compara com a página existente")
    a = ap.parse_args()
    r = compute()
    t = r["total"]
    print(f"Arquivos: {t['files']}  total: {t['total']}  brancos: {t['blank']}  comentários: {t['comment']}  "
          f"código: {t['code']}")
    for d in r["deps"]:
        print(f"  {d:20} {r['by_folder'][d]['total']:>9}  dono: {r['owner'][d]}  "
              f"usada por: {[m for m in MODULES if d in r['uses'][m]]}")
    print(f"Dependências únicas: {r['dep_total']['total']}  não referenciadas: {r['unattributed']}")
    if r["ambiguous"]:
        print(f"Nomes ambíguos (todas as candidatas entram): {', '.join(r['ambiguous'])}")
    page = render(r)
    if a.write:
        PAGE.write_text(page, encoding="utf-8", newline="\n")
        print(f"Gravado: {PAGE.relative_to(REPO)}")
    elif a.check:
        if not PAGE.exists() or PAGE.read_text(encoding="utf-8") != page:
            print(f"ERRO: {PAGE.relative_to(REPO)} difere da recontagem (rode --write).")
            return 1
        print("OK: página igual à recontagem.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
