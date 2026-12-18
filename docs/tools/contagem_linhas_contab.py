#!/usr/bin/env python3
"""PFC-92 — Quantidade de linhas do módulo CONTAB e das suas dependências (sem duplicidade).

Uso (a partir da raiz do repositório):
    python3 -B docs/tools/contagem_linhas_contab.py            # imprime o resumo da contagem
    python3 -B docs/tools/contagem_linhas_contab.py --write    # (re)gera a página e o CSV por arquivo
    python3 -B docs/tools/contagem_linhas_contab.py --check    # recontagem independente: página e CSV idênticos

Saídas:
    docs1/recontagem-emprestimo-contab/quantidade-linhas-contab.html          página de detalhes
    docs1/recontagem-emprestimo-contab/quantidade-linhas-contab-arquivos.csv  uma linha por arquivo contado
    docs1/recontagem-emprestimo-contab/index.html                             item "Quantidade de linhas — Contab"

Escopo de leitura da CONTAGEM: SÓ a pasta "Módulos Contab-Emprestimo". Nenhum arquivo de fora dela entra na contagem
e nenhum número de documentação (INVENTARIO.md, inventario-arquivos.csv, REVISAO-PFC-85.md, página da Migração NEXUS) é usado. Links
simbólicos não são seguidos. Deste repositório só se reaproveita CÓDIGO: as regras de classificação de linhas e o
leitor de cláusulas de docs/tools/contagem_linhas_nexus.py (PFC-81), para a contagem ser comparável.

Única exceção ao escopo de leitura (PFC-94): a coluna "Linhas totais módulo" da tabela por pasta e a conferência
"só as linhas da dependência são contadas". Para elas — e só para elas — é lida a pasta COMPLETA de cada módulo na
raiz do repositório (ex.: CM, FOLHA), com as mesmas regras de contagem; esses números não entram em nenhum total.

Como a pasta contém também o EMPRÉSTIMO, a contagem NÃO é o total da pasta: entra só o que tem vínculo com
CONTAB/Fontes/Contab.dpr, em duas fases, até não surgirem novos arquivos:

  Fase 1 — programa:
    * Contab.dpr;
    * units da cláusula uses do .dpr ("X in 'caminho'", caminho relativo ao .dpr);
    * uses (interface e implementation) de cada unit alcançada, de forma transitiva;
    * {$I arquivo}/{$INCLUDE arquivo} e o .dfm de mesmo nome das units que têm {$R *.DFM}.
  Fase 2 — pacotes do programa (o .dof tem UsePackages=1):
    * pacotes da linha Packages= de Contab.dof que têm .dpk na pasta e, recursivamente, os da cláusula requires;
    * units da cláusula contains desses .dpk e o respectivo fechamento (uses, {$I}, .dfm).

Resolução de um nome de unit (ordem do compilador; maiúsculas/minúsculas indiferentes, como no Windows):
    1. caminho explícito ("in 'caminho'") no próprio fonte;  2. unit declarada no Contab.dpr;
    3. pasta do programa (CONTAB/Fontes);                     4. unit de um pacote do programa (contains);
    5. pasta do fonte que faz a referência;                   6. único arquivo com esse nome em toda a pasta.
  Mais de um candidato no mesmo passo = ambiguidade: nenhum é escolhido nem contado; o caso é listado na página.
  Nenhum candidato = dependência não localizada na pasta (VCL/RTL do Delphi, componentes de terceiros etc.): listada.

PFC-99 (CONTAB) e PFC-100 (EMPRÉSTIMO, com regras próprias em contagem_linhas_emprestimo.py) — distribuição por grupo: cada arquivo contado é colocado em um único grupo (telas, dependências,
compartilhados, filtros e relatórios, e três grupos não migráveis); o quadro sai na página, na seção 5 de
recontagem-contab-pfc87.html e nas colunas grupo/migravel/item/criterio_do_grupo do CSV. A soma dos grupos tem de
ser igual ao total (assert). Regras em classify().

Contagem: fontes Delphi em texto (.pas, .dfm texto, .inc, .dpr, .dpk); branco / comentário / código pelas regras do
PFC-81; cada arquivo físico (caminho real resolvido) uma única vez; .dfm binário não é contado (listado).
"""
import argparse
import csv
import html
import io
import os
import re
import sys
from collections import defaultdict, deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contagem_linhas_nexus as nx  # noqa: E402  (só código: regras de contagem e leitor de cláusulas)

REPO = Path(__file__).resolve().parents[2]
FOLDER_NAME = "Módulos Contab-Emprestimo"
FOLDER = REPO / FOLDER_NAME
OUT_DIR = REPO / "docs1" / "recontagem-emprestimo-contab"
PAGE = OUT_DIR / "quantidade-linhas-contab.html"
CSV_FILE = OUT_DIR / "quantidade-linhas-contab-arquivos.csv"
INDEX = OUT_DIR / "index.html"
MODULE = "CONTAB"
ENTRY = "CONTAB/Fontes/Contab.dpr"
DOF = "CONTAB/Fontes/Contab.dof"
# Textos próprios do módulo. contagem_linhas_emprestimo.py (PFC-93) reutiliza este percurso e esta página trocando
# estes valores com setup(); com os valores abaixo a saída do CONTAB é a mesma do PFC-92.
NAME = "Contab"                    # rótulo do módulo no título e no item da lista
CARD = "PFC-92"
TOOL = "contagem_linhas_contab.py"
PROG = "Contab.dpr"
DOFN = "Contab.dof"
EXE = "Contab.exe"
OTHER = "o EMPRÉSTIMO"             # o outro módulo que divide a pasta
HEADER_DESC = ("Linhas de código-fonte do módulo <code>CONTAB</code> (Contabilidade, programa <code>Contab.dpr</code>) "
               "e das suas dependências diretas e transitivas encontradas na pasta <code>Módulos Contab-Emprestimo"
               "</code>, cada arquivo contado uma única vez.")
NAV = """  <a href="index.html">⬅ Recontagem Emprestimo/Contab</a>
  <a href="recontagem-emprestimo-contab.html">📊 Consolidado</a>
  <a href="recontagem-contab-pfc87.html">📒 CONTAB</a>
  <a href="../pontos-de-funcao/metodologia.html">📜 Metodologia da contagem</a>
  <a href="../index.html">⬅ Voltar ao Blueprint</a>"""
SFP_REF = "a recontagem SFP (PFC-87)"
MODULE_ROWS = [("CONTAB", "Módulo <code>CONTAB</code>")]   # pastas de primeiro nível que são o próprio módulo
MODULE_RULE = ("<strong>Módulo:</strong> a pasta <code>CONTAB</code>. <strong>Dependências:</strong> as outras pastas "
               "de primeiro nível, só nos arquivos alcançados.")
SEARCHPATH_NOTE = "(pacotes compilados, fora da pasta); não foi consultado."
INDEX_DESC = ("Linhas totais, brancos, comentários e código do módulo CONTAB e das dependências alcançadas a partir de "
              "<code>Contab.dpr</code> na pasta Módulos Contab-Emprestimo, cada arquivo contado uma única vez (PFC-92).")
EXTRA_SECTION = None               # função(r) -> HTML de seção adicional antes das limitações
EXTRA_CRITERIA = ""                # itens <li> adicionais da lista de critérios
GROUPING = True                    # PFC-99/PFC-100: quadro de distribuição por grupo
SFP_PAGE = OUT_DIR / "recontagem-contab-pfc87.html"   # PFC-99: a mesma análise é publicada também nesta página
                                   # (None = não publicar em outra página; é o caso do EMPRÉSTIMO, PFC-100)
DIST_CARD = "PFC-99"               # card da distribuição por grupo (título da seção)
MODULE_CLASSIFY = None             # PFC-100: função(a, p, base, own) -> (grupo, subgrupo, motivo), com as regras
                                   # próprias do módulo a partir da regra 4 (None = regras do CONTAB)
CRITERIA_ITEMS = None              # PFC-100: função() -> itens <li> das regras 4 em diante (None = texto do CONTAB)
CRITERIA_NOTE = ""                 # PFC-100: frase adicional no fim do parágrafo de abertura dos critérios
READING = {}                       # PFC-100: textos da coluna "Como ler" que diferem dos do CONTAB (por grupo)


def setup(**kw):
    """Troca os parâmetros do módulo (usado por contagem_linhas_emprestimo.py)."""
    unknown = set(kw) - set(globals())
    assert not unknown, unknown
    globals().update(kw)
    if "GROUPS" in kw:
        globals()["GROUP"] = {g[0]: g for g in kw["GROUPS"]}

SOURCE_EXT = nx.SOURCE_EXT
PASCAL_EXT = nx.PASCAL_EXT
KEYS = ("total", "blank", "comment", "code")

def links():
    """(código, rótulo) — na ordem em que os vínculos são procurados."""
    return [
        ("programa", f"Programa <code>{PROG}</code> (ponto de entrada)"),
        ("dpr", f"Units declaradas no <code>{PROG}</code> (<code>uses X in 'caminho'</code>) e seus <code>.dfm</code>"),
        ("uses", "Alcançados a partir do programa por <code>uses</code> / <code>{$I}</code> / <code>.dfm</code> "
                 "(transitivo)"),
        ("pacote", f"Pacotes do programa (<code>Packages=</code> do <code>{DOFN}</code> e <code>requires</code>): "
                   "arquivos <code>.dpk</code>"),
        ("contains", "Units dos pacotes do programa (<code>contains</code>) não alcançadas por <code>uses</code> a "
                     "partir do programa, e o que elas referenciam"),
    ]


# ---------------------------------------------------------------------------------------------------------------
# Inventário da pasta permitida (nomes apenas; nada é lido aqui)
# ---------------------------------------------------------------------------------------------------------------
def rel(p):
    return p.relative_to(FOLDER).as_posix()


def top_folder(r):
    return r.split("/", 1)[0] if "/" in r else "(raiz)"


def scan():
    files, skipped_links = [], []
    for dirpath, dirnames, filenames in os.walk(FOLDER, followlinks=False):
        for d in list(dirnames):
            if (Path(dirpath) / d).is_symlink():
                skipped_links.append(rel(Path(dirpath) / d))
                dirnames.remove(d)
        dirnames.sort()
        for name in sorted(filenames):
            p = Path(dirpath) / name
            if p.is_symlink():
                skipped_links.append(rel(p))
                continue
            files.append(p)
    return files, skipped_links


def is_binary_dfm(p):
    head = p.read_bytes()[:4]
    return head[:1] == b"\xff" or head == b"TPF0"


def directives(text):
    """Arquivos citados por {$R ...} (recursos) e se há {$R *.DFM} — fora de comentários e strings."""
    res, has_dfm = [], False
    for m in nx.TOKEN.finditer(text):
        t = m.group(0)
        if t.startswith("{$"):
            body = t[2:-1]
        elif t.startswith("(*$"):
            body = t[3:-2]
        else:
            continue
        mr = re.match(r"(?i)(?:R|RESOURCE)\s+(\S.*)$", body.strip())
        if mr:
            name = mr.group(1).strip().strip("'").split()[0].strip("'")
            if name.lower() == "*.dfm":
                has_dfm = True
            else:
                res.append(name)
    return res, has_dfm


# ---------------------------------------------------------------------------------------------------------------
# Levantamento das dependências
# ---------------------------------------------------------------------------------------------------------------
class Analysis:
    def __init__(self, files):
        self.files = files
        self.by_path = {}
        collisions = defaultdict(list)
        for p in files:
            collisions[rel(p).lower()].append(p)
        self.case_collisions = sorted(k for k, v in collisions.items() if len(v) > 1)
        for k, v in collisions.items():
            if len(v) == 1:
                self.by_path[k] = v[0]
        self.units = defaultdict(list)     # nome da unit -> .pas
        self.dpks = defaultdict(list)      # nome do pacote -> .dpk
        self.by_name = defaultdict(list)   # nome do arquivo -> arquivos
        for p in files:
            ext = p.suffix.lower()
            self.by_name[p.name.lower()].append(p)
            if ext == ".pas":
                self.units[p.stem.lower()].append(p)
            elif ext == ".dpk":
                self.dpks[p.stem.lower()].append(p)
        self.entry = self.by_path[ENTRY.lower()]
        self.project_dir = self.entry.parent
        self.cache = {}
        self.link = {}            # arquivo -> (código do vínculo, texto da evidência)
        self.order = []
        self.missing_units = defaultdict(set)     # nome -> fontes que referenciam
        self.missing_pkgs = defaultdict(set)
        self.missing_paths = []                   # (fonte, tipo, caminho citado)
        self.ambiguous = {}                       # chave -> (candidatos, fontes)
        self.resources = {}                       # arquivo não-fonte referenciado -> evidência
        self.fallback_dir = set()
        self.fallback_unique = set()
        self.outside = []                         # referências que apontam para fora da pasta
        self.dpr_units = {}
        self.pkg_units = {}
        self.pkg_conflicts = {}
        self.packages = []
        self.users = defaultdict(set)             # unit -> fontes (fora o .dpr e os .dpk) que a citam em uses

    # -- leitura --------------------------------------------------------------------------------------------
    def parse(self, p):
        if p not in self.cache:
            text = nx.read_text(p)
            items, includes = nx.clauses(p)
            res, has_dfm = directives(text)
            self.cache[p] = (items, includes, res, has_dfm)
        return self.cache[p]

    def path(self, base, target, kind):
        """Caminho citado em um fonte -> arquivo da pasta (ou None). Nunca sai da pasta permitida."""
        t = target.replace("\\", "/")
        m = re.match(r"(?i)^[a-z]:/projetoscm5/(.*)$", t)
        if m:
            parts = [x for x in m.group(1).split("/") if x not in ("", ".")]
        elif re.match(r"(?i)^[a-z]:/", t) or t.startswith("/"):
            self.outside.append((rel(base), kind, target))
            return None
        else:
            parts = list(base.parent.relative_to(FOLDER).parts)
            for x in t.split("/"):
                if x in ("", "."):
                    continue
                if x == "..":
                    if not parts:
                        self.outside.append((rel(base), kind, target))
                        return None
                    parts.pop()
                else:
                    parts.append(x)
        return self.by_path.get("/".join(parts).lower())

    # -- resolução ------------------------------------------------------------------------------------------
    def note_ambiguous(self, key, cands, base):
        c, srcs = self.ambiguous.setdefault(key, (sorted(rel(x) for x in cands), set()))
        srcs.add(rel(base))

    def unit(self, base, name, in_path):
        key = name.lower()
        if in_path:
            p = self.path(base, in_path, "uses in")
            if p:
                return p
            self.missing_paths.append((rel(base), "uses … in", f"{name} in '{in_path}'"))
        if key in self.dpr_units:
            return self.dpr_units[key]
        cands = self.units.get(key, [])
        if not cands:
            self.missing_units[name.lower()].add(rel(base))
            return None
        sel = [c for c in cands if c.parent == self.project_dir]
        if len(sel) == 1:
            return sel[0]
        if key in self.pkg_conflicts:
            self.note_ambiguous(f"unit {key} (contida em mais de um pacote)", self.pkg_conflicts[key], base)
            return None
        if key in self.pkg_units:
            return self.pkg_units[key]
        sel = [c for c in cands if c.parent == base.parent]
        if len(sel) == 1:
            self.fallback_dir.add(rel(sel[0]))
            return sel[0]
        if len(cands) == 1:
            self.fallback_unique.add(rel(cands[0]))
            return cands[0]
        self.note_ambiguous(f"unit {key}", cands, base)
        return None

    def package(self, base, name):
        cands = self.dpks.get(name.lower(), [])
        if not cands:
            shown = next((k for k in self.missing_pkgs if k.lower() == name.lower()), name)
            self.missing_pkgs[shown].add(rel(base))
            return None
        if len(cands) > 1:
            self.note_ambiguous(f"pacote {name.lower()}", cands, base)
            return None
        return cands[0]

    def include(self, base, name):
        p = self.path(base, name, "{$I}")
        if p:
            return p
        cands = self.by_name.get(Path(name.replace("\\", "/")).name.lower(), [])
        sel = [c for c in cands if c.parent == self.project_dir] or cands
        if len(sel) == 1:
            self.fallback_unique.add(rel(sel[0]))
            return sel[0]
        if sel:
            self.note_ambiguous(f"include {name.lower()}", sel, base)
        else:
            self.missing_paths.append((rel(base), "{$I}", name))
        return None

    # -- percurso -------------------------------------------------------------------------------------------
    def add(self, p, code, evidence, queue):
        if p is None or p in self.link:
            return
        self.link[p] = (code, evidence)
        self.order.append(p)
        queue.append(p)

    def expand(self, f, code, queue):
        items, includes, res, has_dfm = self.parse(f)
        ext = f.suffix.lower()
        for kw, name, in_path in items:
            if kw == "requires":
                continue  # tratado no fechamento de pacotes
            if kw == "contains":
                continue  # idem (as units entram como semente da fase 2)
            p = self.unit(f, name, in_path)
            if p is not None and p != f:
                self.users[p].add(f)
            self.add(p, code, f"uses em {rel(f)}", queue)
        for inc in includes:
            self.add(self.include(f, inc), code, f"{{$I {inc}}} em {rel(f)}", queue)
        if has_dfm and ext == ".pas":
            d = self.by_path.get(rel(f.with_suffix(".dfm")).lower())
            if d is None:
                self.missing_paths.append((rel(f), "{$R *.DFM}", f.stem + ".dfm"))
            else:
                self.add(d, self.link[f][0], f"{{$R *.DFM}} em {rel(f)}", queue)
        for r in res:
            target = (f.stem + r[1:]) if r.startswith("*") else r
            p = self.path(f, target, "{$R}")
            if p is None:
                self.missing_paths.append((rel(f), "{$R}", r))
            else:
                self.resources.setdefault(p, f"{{$R {r}}} em {rel(f)}")

    def drain(self, queue, code):
        while queue:
            f = queue.popleft()
            if f.suffix.lower() in PASCAL_EXT:
                self.expand(f, code, queue)

    def run(self):
        # Pacotes do programa: Packages= do .dof + requires recursivo (só nomes de pacote; nada contado ainda).
        dof = self.by_path[DOF.lower()]
        self.dof_packages = nx.dof_packages(dof)
        pkg_link, todo = {}, deque()
        for name in self.dof_packages:
            p = self.package(dof, name)
            if p and p not in pkg_link:
                pkg_link[p] = f"Packages= de {rel(dof)}"
                todo.append(p)
        while todo:
            d = todo.popleft()
            for kw, name, _ in self.parse(d)[0]:
                if kw == "requires":
                    p = self.package(d, name)
                    if p and p not in pkg_link:
                        pkg_link[p] = f"requires em {rel(d)}"
                        todo.append(p)
        self.packages = sorted(pkg_link, key=rel)
        contains = []  # (dpk, unit, arquivo)
        owners = defaultdict(set)
        for d in self.packages:
            for kw, name, in_path in self.parse(d)[0]:
                if kw != "contains":
                    continue
                p = self.path(d, in_path, "contains in") if in_path else None
                if p is None:
                    c = [x for x in self.units.get(name.lower(), []) if x.parent == d.parent]
                    p = c[0] if len(c) == 1 else None
                if p is None:
                    self.missing_paths.append((rel(d), "contains", f"{name} in '{in_path}'" if in_path else name))
                    continue
                contains.append((d, name, p))
                owners[name.lower()].add(p)
        for k, v in owners.items():
            if len(v) == 1:
                self.pkg_units[k] = next(iter(v))
            else:
                self.pkg_conflicts[k] = sorted(v, key=rel)

        # Fase 1 — programa
        q = deque()
        self.add(self.entry, "programa", f"ponto de entrada (3-Sistemas.bpg: {EXE})", q)
        q.clear()
        for kw, name, in_path in self.parse(self.entry)[0]:
            if in_path:
                p = self.path(self.entry, in_path, "uses in")
                if p:
                    self.dpr_units[name.lower()] = p
        for kw, name, in_path in self.parse(self.entry)[0]:
            if in_path and name.lower() in self.dpr_units:
                self.add(self.dpr_units[name.lower()], "dpr", f"uses {name} in '{in_path}' em {ENTRY}", q)
            elif in_path:
                self.missing_paths.append((ENTRY, "uses … in", f"{name} in '{in_path}'"))
        declared = list(q)
        # .dfm das units declaradas ficam no mesmo vínculo; o restante do fechamento é "uses"
        for inc in self.parse(self.entry)[1]:
            self.add(self.include(self.entry, inc), "uses", f"{{$I {inc}}} em {ENTRY}", q)
        for r in self.parse(self.entry)[2]:
            target = (self.entry.stem + r[1:]) if r.startswith("*") else r
            p = self.path(self.entry, target, "{$R}")
            if p is None:
                self.missing_paths.append((ENTRY, "{$R}", r))
            else:
                self.resources.setdefault(p, f"{{$R {r}}} em {ENTRY}")
        for kw, name, in_path in self.parse(self.entry)[0]:
            if not in_path:
                self.add(self.unit(self.entry, name, None), "uses", f"uses em {ENTRY}", q)
        del declared
        self.drain(q, "uses")

        # Fase 2 — pacotes
        for d in self.packages:
            self.add(d, "pacote", pkg_link[d], q)
        q.clear()
        for d in self.packages:
            for inc in self.parse(d)[1]:
                self.add(self.include(d, inc), "contains", f"{{$I {inc}}} em {rel(d)}", q)
            for r in self.parse(d)[2]:
                target = (d.stem + r[1:]) if r.startswith("*") else r
                p = self.path(d, target, "{$R}")
                if p is None:
                    self.missing_paths.append((rel(d), "{$R}", r))
                else:
                    self.resources.setdefault(p, f"{{$R {r}}} em {rel(d)}")
        for d, name, p in contains:
            self.add(p, "contains", f"contains {name} em {rel(d)}", q)
        self.drain(q, "contains")
        return self


# ---------------------------------------------------------------------------------------------------------------
# Contagem
# ---------------------------------------------------------------------------------------------------------------
def zero():
    return {"files": 0, "total": 0, "blank": 0, "comment": 0, "code": 0}


def add(acc, c):
    acc["files"] += 1
    for k in KEYS:
        acc[k] += c[k]


def compute():
    files, skipped_links = scan()
    a = Analysis(files).run()
    root = FOLDER.resolve()

    counted, binary_dfm, unreadable, real_seen = {}, [], [], {}
    for p in a.order:
        ext = p.suffix.lower()
        assert ext in SOURCE_EXT, p  # o percurso só alcança fontes; recursos ficam em a.resources
        rp = p.resolve()
        assert root in rp.parents, f"fora da pasta permitida: {p}"          # AC1
        assert rp not in real_seen, f"arquivo físico repetido: {p}"          # AC2
        real_seen[rp] = p
        try:
            if ext == ".dfm" and is_binary_dfm(p):
                binary_dfm.append(p)
                continue
            counted[p] = nx.count_file(p)
        except OSError as exc:
            unreadable.append((p, str(exc)))

    total, by_ext, by_folder, by_link = zero(), defaultdict(zero), defaultdict(zero), defaultdict(zero)
    for p, c in counted.items():
        add(total, c)
        add(by_ext[p.suffix.lower()], c)
        add(by_folder[top_folder(rel(p))], c)
        add(by_link[a.link[p][0]], c)

    # Conferências (AC2 / AC5)
    assert len({rel(p).lower() for p in counted}) == len(counted)
    for c in counted.values():
        assert c["code"] == c["total"] - c["blank"] - c["comment"]
    assert total["code"] == total["total"] - total["blank"] - total["comment"]
    for group in (by_ext, by_folder, by_link):
        for k in ("files",) + KEYS:
            assert sum(v[k] for v in group.values()) == total[k]
    for k in KEYS:
        assert sum(c[k] for c in counted.values()) == total[k]

    # Arquivos da pasta fora da contagem
    reached = set(a.order)
    not_counted = defaultdict(lambda: defaultdict(int))  # motivo -> tipo -> quantidade
    unlinked_by_folder = defaultdict(zero_unlinked)
    for p in files:
        if p in counted:
            continue
        ext = p.suffix.lower() or "(sem extensão)"
        if p in binary_dfm:
            not_counted["bin"][".dfm (binário)"] += 1
        elif p in a.resources or rel(p).lower() in (DOF.lower(), DOF.lower()[:-4] + ".cfg"):
            not_counted["ref"][ext] += 1
        elif ext in SOURCE_EXT:
            u = unlinked_by_folder[top_folder(rel(p))]
            u["files"] += 1
            u[ext] += 1
        else:
            not_counted["other"][ext] += 1
    assert not (reached - set(counted) - set(binary_dfm) - {p for p, _ in unreadable})

    sizes, size_issues = module_sizes(counted, by_folder)
    return {"a": a, "dist": distribute(a, counted, total) if GROUPING else None, "files": files, "counted": counted, "total": total, "by_ext": dict(by_ext),
            "module_sizes": sizes, "size_issues": size_issues,
            "by_folder": dict(by_folder), "by_link": dict(by_link), "binary_dfm": binary_dfm,
            "unreadable": unreadable, "skipped_links": skipped_links, "not_counted": not_counted,
            "unlinked_by_folder": dict(unlinked_by_folder)}


# ---------------------------------------------------------------------------------------------------------------
# PFC-94 — tamanho total de cada módulo (pasta completa na raiz do repositório) e conferência do recorte
# ---------------------------------------------------------------------------------------------------------------
_FULL = {}


def full_module(folder):
    """Fontes em texto da pasta COMPLETA do módulo, na raiz do repositório: {caminho minúsculo: contagem}.

    Mesmas regras da contagem (tipos de SOURCE_EXT, .dfm binário fora, links simbólicos não seguidos); todos os
    arquivos da pasta entram, usados ou não. Só alimenta a coluna "Linhas totais módulo" e a conferência."""
    if folder not in _FULL:
        root, out, binary = REPO / folder, {}, 0
        assert root.is_dir() and not root.is_symlink(), f"pasta completa do módulo não encontrada: {folder}"
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            dirnames[:] = sorted(d for d in dirnames if not (Path(dirpath) / d).is_symlink())
            for name in sorted(filenames):
                p = Path(dirpath) / name
                ext = p.suffix.lower()
                if p.is_symlink() or ext not in SOURCE_EXT:
                    continue
                if ext == ".dfm" and is_binary_dfm(p):
                    binary += 1
                    continue
                key = p.relative_to(REPO).as_posix().lower()
                assert key not in out, key
                out[key] = nx.count_file(p)
        _FULL[folder] = (out, binary)
    return _FULL[folder]


def module_sizes(counted, by_folder):
    """Por pasta da contagem: tamanho do módulo completo e divergências (arquivo contado que não é do módulo ou que
    tem mais linhas que o original; pasta contada por inteiro ou acima do tamanho do módulo)."""
    sizes, issues = {}, defaultdict(list)
    for folder, v in by_folder.items():
        full, binary = full_module(folder)
        sizes[folder] = {"files": len(full), "total": sum(c["total"] for c in full.values()),
                         "code": sum(c["code"] for c in full.values()), "binary": binary, "reduced": 0}
    for p, c in counted.items():
        r_ = rel(p)
        folder = top_folder(r_)
        orig = _FULL[folder][0].get(r_.lower())
        if orig is None:
            issues[folder].append(f"<code>{html.escape(r_)}</code> contado ({fmt(c['total'])} linhas) não existe na "
                                  "pasta completa do módulo; valor correto: 0")
        elif c["total"] > orig["total"]:
            issues[folder].append(f"<code>{html.escape(r_)}</code> contado com {fmt(c['total'])} linhas; valor correto "
                                  f"(arquivo original): {fmt(orig['total'])}")
        elif c["total"] < orig["total"]:
            sizes[folder]["reduced"] += 1
    for folder, v in by_folder.items():
        m = sizes[folder]
        if v["total"] > m["total"] or v["files"] > m["files"]:
            issues[folder].append(f"contadas {fmt(v['total'])} linhas em {fmt(v['files'])} arquivos; o módulo completo "
                                  f"tem {fmt(m['total'])} linhas em {fmt(m['files'])} arquivos")
    return sizes, dict(issues)


# ---------------------------------------------------------------------------------------------------------------
# PFC-99 — distribuição das linhas contadas em grupos (migrável / não migrável)
# ---------------------------------------------------------------------------------------------------------------
# Cada arquivo contado cai em UM grupo, pela primeira regra que servir (ver classify). Fonte: só o código da pasta
# (tipo do arquivo, vínculo levantado no percurso, pasta, nome da unit e a classe-base declarada no .pas).
# (chave, letra, migrável?, nome, frase curta)
GROUPS = [
    ("telas", "B", True, "Telas do Contab",
     "Telas que o usuário abre no Contab (cadastros, lançamentos, processamentos, consultas e a tela principal), "
     "com o código e o desenho de cada tela."),
    ("regras", "C", True, "Dependências: regras de negócio e acesso a dados",
     "Código sem tela que as telas e os relatórios usam para calcular, validar, ler e gravar no banco de dados."),
    ("comuns", "D", True, "Compartilhados e utilitários",
     "Telas-base, componentes visuais e funções de uso geral, comuns a vários sistemas, que o Contab usa."),
    ("relatorios", "E", True, "Filtros e relatórios",
     "Telas de filtro (onde o usuário escolhe os parâmetros), layouts dos relatórios impressos e as rotinas que "
     "montam os dados dos relatórios."),
    ("montagem", "G", False, "Arquivos de montagem do programa e dos pacotes",
     "Arquivos que só dizem ao Delphi como montar o executável e os pacotes (lista de units e histórico de "
     "versões); não têm tela nem regra para migrar."),
    ("pacote_sem_uso", "H", False, "Código que vem nos pacotes e o Contab não usa",
     "Units que estão dentro dos pacotes carregados pelo Contab, mas que nenhuma tela, relatório ou rotina do "
     "Contab cita."),
    ("tela_sem_chamada", "I", False, "Telas listadas no projeto que nenhum menu ou rotina abre",
     "Telas que constam na lista do programa, mas que nenhum outro fonte do Contab cita e que o programa não "
     "cria ao iniciar."),
]
GROUP = {g[0]: g for g in GROUPS}
SUBGROUPS = [("filtro", "telas de filtro"), ("layout", "layouts de relatório"),
             ("apoio", "rotinas de apoio dos relatórios")]
CLASS_RE = re.compile(r"^[ \t]*(?:type[ \t]+)?(T\w+)[ \t]*=[ \t]*class[ \t]*\([ \t]*(T\w+)", re.I | re.M)
DFM_HEAD = re.compile(r"^\s*(?:object|inherited)\s+\w+\s*:\s*(\w+)", re.I)
RULE_DIRS = {"ctrlobjects", "dbobjects", "ctrlobjetos", "dbobjetos"}


def own_folders():
    return {f for f, _ in MODULE_ROWS}


def form_base(a, pas):
    """Classe-base da tela/módulo de dados de uma unit com {$R *.DFM} (None se a unit não tem formulário)."""
    if pas.suffix.lower() != ".pas" or not a.parse(pas)[3]:
        return None
    text = nx.read_text(pas)
    classes = CLASS_RE.findall(text)
    dfm = a.by_path.get(rel(pas.with_suffix(".dfm")).lower())
    if dfm is not None and not is_binary_dfm(dfm):
        m = DFM_HEAD.match(nx.read_text(dfm))
        if m:
            for name, base in classes:
                if name.lower() == m.group(1).lower():
                    return base
    return classes[0][1] if classes else "?"


def entry_body(a):
    """Corpo do programa (depois do último {$R}): o que o .dpr cria ao iniciar."""
    text = nx.read_text(a.entry)
    m = None
    for m in re.finditer(r"(?im)^\s*begin\b", text):
        break
    return text[m.start():].lower() if m else ""


def classify(a, p, body):
    """(grupo, subgrupo, motivo) de um arquivo .pas/.inc/.dpr/.dpk contado (o .dfm segue a sua unit)."""
    r_ = rel(p)
    ext, parts, stem = p.suffix.lower(), r_.lower().split("/"), p.stem.lower()
    code = a.link[p][0]
    own = top_folder(r_) in own_folders()
    base = form_base(a, p)
    if ext in (".dpr", ".dpk"):
        return "montagem", "", "arquivo de projeto/pacote do Delphi"
    if code == "contains":
        return "pacote_sem_uso", "", "unit de pacote não alcançada por uses a partir do programa"
    if own and code == "dpr" and ext == ".pas" and not a.users.get(p):
        names = [n.lower() for n, _ in CLASS_RE.findall(nx.read_text(p))]
        if base is not None and not any(re.search(r"\b" + re.escape(n) + r"\b", body) for n in names):
            return "tela_sem_chamada", "", f"declarada no {PROG}; nenhum outro fonte a cita e o programa não a cria"
    if MODULE_CLASSIFY:
        return MODULE_CLASSIFY(a, p, base, own)
    if own and ("reports" in parts or stem.startswith("uctrlrpt")):
        if base is None:
            return "relatorios", "apoio", "rotina de apoio de relatório (sem formulário)"
        if base.lower() == "tfrmcmreport":
            return "relatorios", "layout", "layout de relatório (classe-base TFrmCmReport)"
        return "relatorios", "filtro", f"tela de filtro de relatório (classe-base {base})"
    if base is not None and base.lower() == "tdatamodule":
        return "regras", "", "módulo de dados (classe-base TDataModule)"
    if own and base is not None:
        return "telas", "", f"tela do módulo (classe-base {base})"
    if RULE_DIRS & set(parts[:-1]) or stem.startswith(("uctrl", "udb")):
        return "regras", "", "objeto de regra de negócio/acesso a dados (pasta CtrlObjects/DbObjects ou uCtrl*/uDb*)"
    return "comuns", "", ("tela-base/tela comum" if base is not None else "componente ou utilitário") + \
        (" do próprio módulo" if own else " compartilhado")


def distribute(a, counted, total):
    body = entry_body(a)
    info = {}      # arquivo -> (grupo, subgrupo, motivo, item)
    items = {}     # item (.pas / arquivo avulso) -> {"group", "sub", "why", "base", "files": [...]}
    for p in counted:
        if p.suffix.lower() == ".dfm":
            continue
        g, sub, why = classify(a, p, body)
        info[p] = (g, sub, why, p)
        items[p] = {"group": g, "sub": sub, "why": why, "base": form_base(a, p), "files": [p]}
    for p in counted:
        if p.suffix.lower() != ".dfm":
            continue
        pas = a.by_path.get(rel(p.with_suffix(".pas")).lower())
        assert pas in items, f".dfm sem a sua unit na contagem: {p}"
        g, sub, why, _ = info[pas]
        info[p] = (g, sub, "formulário (.dfm) da unit " + pas.name, pas)
        items[pas]["files"].append(p)
    assert set(info) == set(counted)                       # cada arquivo em um único grupo

    def acc():
        d = zero()
        d["items"] = 0
        return d
    groups = {g[0]: acc() for g in GROUPS}
    subs = {s: acc() for s, _ in SUBGROUPS}
    for p, (g, sub, _, _) in info.items():
        add(groups[g], counted[p])
        if sub:
            add(subs[sub], counted[p])
    for it in items.values():
        groups[it["group"]]["items"] += 1
        if it["sub"]:
            subs[it["sub"]]["items"] += 1

    def total_of(keys):
        d = acc()
        for k in keys:
            for f in d:
                d[f] += groups[k][f]
        return d
    mig = total_of(g[0] for g in GROUPS if g[2])
    non = total_of(g[0] for g in GROUPS if not g[2])
    everything = total_of(g[0] for g in GROUPS)
    # Conferências (AC1/AC2/AC3): soma dos grupos = total publicado; código + comentários + vazias = total.
    for k in ("files",) + KEYS:
        assert everything[k] == total[k], (k, everything[k], total[k])
        assert mig[k] + non[k] == total[k]
        assert sum(subs[s][k] for s in subs) == groups["relatorios"][k]
    assert everything["items"] == len(items) and sum(len(i["files"]) for i in items.values()) == total["files"]
    for v in list(groups.values()) + list(subs.values()) + [mig, non]:
        assert v["code"] + v["comment"] + v["blank"] == v["total"]
    return {"info": info, "items": items, "groups": groups, "subs": subs, "mig": mig, "non": non,
            "all": everything}


def pct(n, d):
    return (f"{100 * n / d:.1f}".replace(".", ",") + "%") if d else "—"


def render_distribution(r):
    """Corpo da análise PFC-99 (igual nas duas páginas): quadro, quantidades, listas e critérios."""
    d, t, counted, a, e = r["dist"], r["total"], r["counted"], r["a"], html.escape
    G, out = d["groups"], []
    w = out.append
    mig_keys = [g for g in GROUPS if g[2]]
    non_keys = [g for g in GROUPS if not g[2]]
    diff = d["all"]["total"] - t["total"]

    w('<div class="stats">\n')
    for n, label in ((G["telas"]["items"], "Telas migráveis"),
                     (G["regras"]["items"], "Dependências (regras de negócio e acesso a dados)"),
                     (G["comuns"]["items"], "Compartilhados e utilitários"),
                     (G["relatorios"]["items"], "Filtros e relatórios (itens)"),
                     (d["mig"]["code"], "Linhas migráveis (sem comentários e vazias)"),
                     (d["non"]["total"], "Linhas não migráveis (com comentários e vazias)")):
        w(f'  <div class="stat"><div class="n">{fmt(n)}</div><div class="l">{label}</div></div>\n')
    w('</div>\n')
    w(f'<p class="desc">As <strong>{fmt(t["total"])}</strong> linhas totais do {NAME} e das suas dependências '
      '(com comentários e linhas vazias) distribuídas em grupos. Cada um dos '
      f'{fmt(t["files"])} arquivos contados está em um único grupo; o total não mudou, só foi repartido. '
      'O destaque de linhas migráveis mostra só as linhas de código a migrar (igual à coluna '
      f'«Linhas de código» da linha F: <strong>{fmt(d["mig"]["code"])}</strong>); o de linhas não migráveis '
      'permanece em linhas totais, com comentários e vazias. '
      'Em cada linha do quadro: linhas de código + comentários + vazias = linhas totais.</p>\n')

    def cells(v, strong=False):
        s, es = ("<strong>", "</strong>") if strong else ("", "")
        return (f'<td>{s}{fmt(v["items"])}{es}</td><td>{s}{fmt(v["files"])}{es}</td>'
                + "".join(f'<td>{s}{fmt(v[k])}{es}</td>' for k in ("total", "code", "comment", "blank"))
                + f'<td>{s}{pct(v["total"], t["total"])}{es}</td>')
    hl = ' style="background:rgba(16,185,129,.14)"'
    hl2 = ' style="background:rgba(148,163,184,.14)"'
    w('<div class="table-wrap"><table><thead><tr><th>Nº</th><th>Grupo — o que contém</th><th>Itens</th>'
      '<th>Arquivos</th><th>Linhas totais</th><th>Linhas de código</th><th>Comentários</th><th>Vazias</th>'
      '<th>% do total</th></tr></thead><tbody>\n')
    w(f'<tr{hl2}><td><strong>A</strong></td><td><strong>Total geral do {NAME} e dependências</strong><br><small>Tudo '
      f'o que foi contado: o programa <code>{PROG}</code> e o que ele alcança na pasta.</small></td>'
      f'{cells(d["all"], True)}</tr>\n')
    w('<tr><td colspan="9"><strong>O que será migrado</strong></td></tr>\n')
    for key, letter, _, name, phrase in mig_keys:
        w(f'<tr><td><strong>{letter}</strong></td><td><strong>{name}</strong><br><small>{phrase}</small></td>'
          f'{cells(G[key])}</tr>\n')
        if key == "relatorios":
            for s, label in SUBGROUPS:
                w(f'<tr><td></td><td>&nbsp;&nbsp;↳ {label}</td>{cells(d["subs"][s])}</tr>\n')
    formula = " + ".join(g[1] for g in mig_keys)
    w(f'<tr{hl}><td><strong>F</strong></td><td><strong>Total de linhas migráveis ({formula})</strong><br><small>'
      'Soma dos grupos que serão migrados, incluindo filtros e relatórios.</small></td>'
      f'{cells(d["mig"], True)}</tr>\n')
    w('<tr><td colspan="9"><strong>O que não será migrado</strong></td></tr>\n')
    for key, letter, _, name, phrase in non_keys:
        w(f'<tr><td><strong>{letter}</strong></td><td><strong>{name}</strong><br><small>{phrase}</small></td>'
          f'{cells(G[key])}</tr>\n')
    nformula = " + ".join(g[1] for g in non_keys)
    w(f'<tr{hl2}><td><strong>J</strong></td><td><strong>Total de linhas não migráveis ({nformula})</strong><br>'
      f'<small>Soma dos grupos que ficam fora da migração.</small></td>{cells(d["non"], True)}</tr>\n')
    w('</tbody></table></div>\n')

    def sums(keys, field):
        return " + ".join(fmt(G[g[0]][field]) for g in keys)
    w('<div class="note-info"><p><strong>Fórmulas e conferência.</strong> '
      f'Total de linhas migráveis (F) = {formula} = {sums(mig_keys, "total")} = '
      f'<strong>{fmt(d["mig"]["total"])}</strong> linhas totais ({fmt(d["mig"]["code"])} de código, '
      f'{fmt(d["mig"]["comment"])} comentários e {fmt(d["mig"]["blank"])} vazias). '
      f'Total não migrável (J) = {nformula} = {sums(non_keys, "total")} = <strong>{fmt(d["non"]["total"])}</strong>. '
      f'F + J = {fmt(d["mig"]["total"])} + {fmt(d["non"]["total"])} = <strong>{fmt(d["all"]["total"])}</strong>; '
      f'total publicado = {fmt(t["total"])}; <strong>diferença = {fmt(diff)}</strong>. '
      f'Arquivos: {" + ".join(fmt(G[g[0]]["files"]) for g in GROUPS)} = {fmt(d["all"]["files"])} '
      f'(contados: {fmt(t["files"])}).</p></div>\n')
    assert diff == 0   # se um dia o total mudar, este texto precisa trazer o novo valor, a diferença e o motivo

    # Quantidades
    w('<h3 style="margin-top:1.5rem">Quantidade de itens por grupo</h3>\n'
      '<p class="desc"><strong>Item</strong> = uma unidade de código (<code>.pas</code>) junto com o desenho da sua '
      'tela (<code>.dfm</code>), quando existe, ou um arquivo avulso (<code>.inc</code>, <code>.dpr</code>, '
      '<code>.dpk</code>). Por isso há mais arquivos que itens. Cada quantidade é o número de itens listados no '
      f'grupo, abaixo e na coluna <code>grupo</code> da <a href="{CSV_FILE.name}">lista por arquivo (CSV)</a>.</p>\n'
      '<div class="table-wrap"><table><thead><tr><th>Grupo</th><th>Itens</th><th>Como ler</th></tr></thead><tbody>\n')
    S = d["subs"]
    reading = {
        "telas": "telas migráveis (cada uma com código e desenho)",
        "regras": "dependências: objetos de regra de negócio, objetos de acesso a dados e módulos de dados",
        "comuns": "telas-base, componentes e utilitários compartilhados",
        "relatorios": (f'{fmt(S["filtro"]["items"])} telas de filtro + {fmt(S["layout"]["items"])} layouts de '
                       f'relatório + {fmt(S["apoio"]["items"])} rotinas de apoio'),
        "montagem": "o programa e os arquivos de pacote",
        "pacote_sem_uso": f"units de pacote sem uso pelo {NAME}",
        "tela_sem_chamada": "tela(s) sem chamada",
    }
    reading.update(READING)
    for key, letter, _, name, _ in GROUPS:
        w(f'<tr><td>{letter} — {name}</td><td>{fmt(G[key]["items"])}</td><td>{reading[key]}</td></tr>\n')
    w(f'<tr><td><strong>Total</strong></td><td><strong>{fmt(d["all"]["items"])}</strong></td><td>'
      f'{fmt(d["mig"]["items"])} itens migráveis + {fmt(d["non"]["items"])} não migráveis</td></tr>\n'
      '</tbody></table></div>\n')

    # Listas
    def item_tot(it):
        v = zero()
        for f in it["files"]:
            add(v, counted[f])
        return v

    def item_table(key, kind=None):
        rows = sorted((p for p, it in d["items"].items() if it["group"] == key), key=lambda x: rel(x).lower())
        w('<div class="table-wrap"><table><thead><tr><th>#</th><th>Item</th>'
          + ('<th>Tipo</th>' if kind else '') + '<th>Classe-base</th><th>Arquivos</th><th>Linhas totais</th>'
          '<th>Linhas de código</th><th>Comentários</th><th>Vazias</th></tr></thead><tbody>\n')
        for i, p in enumerate(rows, 1):
            it, v = d["items"][p], None
            v = item_tot(it)
            w(f'<tr><td>{i}</td><td><code>{e(rel(p))}</code></td>'
              + (f'<td>{kind[it["sub"]]}</td>' if kind else '')
              + f'<td>{("<code>" + e(it["base"]) + "</code>") if it["base"] else "—"}</td><td>{fmt(v["files"])}</td>'
              f'<td>{fmt(v["total"])}</td><td>{fmt(v["code"])}</td><td>{fmt(v["comment"])}</td>'
              f'<td>{fmt(v["blank"])}</td></tr>\n')
        w('</tbody></table></div>\n')
        assert len(rows) == G[key]["items"]

    def folder_table(key):
        by = defaultdict(lambda: dict(zero(), items=0))
        for p, it in d["items"].items():
            if it["group"] != key:
                continue
            k = "/".join(rel(p).split("/")[:2]) if rel(p).count("/") > 1 else top_folder(rel(p))
            by[k]["items"] += 1
            for f in it["files"]:
                add(by[k], counted[f])
        w('<div class="table-wrap"><table><thead><tr><th>Pasta</th><th>Itens</th><th>Arquivos</th><th>Linhas totais'
          '</th><th>Linhas de código</th><th>Comentários</th><th>Vazias</th></tr></thead><tbody>\n')
        for k in sorted(by, key=str.lower):
            v = by[k]
            w(f'<tr><td><code>{e(k)}</code></td><td>{fmt(v["items"])}</td><td>{fmt(v["files"])}</td>'
              f'<td>{fmt(v["total"])}</td><td>{fmt(v["code"])}</td><td>{fmt(v["comment"])}</td>'
              f'<td>{fmt(v["blank"])}</td></tr>\n')
        v = G[key]
        w(f'<tr><td><strong>Total do grupo</strong></td><td><strong>{fmt(v["items"])}</strong></td>'
          f'<td><strong>{fmt(v["files"])}</strong></td><td><strong>{fmt(v["total"])}</strong></td>'
          f'<td><strong>{fmt(v["code"])}</strong></td><td><strong>{fmt(v["comment"])}</strong></td>'
          f'<td><strong>{fmt(v["blank"])}</strong></td></tr>\n</tbody></table></div>\n')
        assert sum(x["items"] for x in by.values()) == v["items"]

    w('<h3 style="margin-top:1.5rem">Itens de cada grupo</h3>\n')
    kinds = {"filtro": "filtro", "layout": "relatório", "apoio": "apoio"}
    for key, letter, _, name, _ in GROUPS:
        v = G[key]
        w(f'<details><summary><strong>{letter} — {name}</strong> — {fmt(v["items"])} itens, {fmt(v["files"])} '
          f'arquivos, {fmt(v["total"])} linhas</summary>\n')
        if key in ("regras", "comuns", "pacote_sem_uso"):
            w('<p class="desc">Resumo por pasta; a relação item a item está na coluna <code>grupo</code> da '
              f'<a href="{CSV_FILE.name}">lista por arquivo (CSV)</a>.</p>\n')
            folder_table(key)
        else:
            item_table(key, kinds if key == "relatorios" else None)
        w('</details>\n')

    # Critérios
    w('<h3 style="margin-top:1.5rem">Como cada arquivo foi colocado em um grupo</h3>\n'
      '<p class="desc">Só o código-fonte da pasta <code>Módulos Contab-Emprestimo</code> foi usado (tipo do arquivo, '
      'quem cita quem em <code>uses</code>, pasta, nome da unit e a classe-base declarada no fonte). Nenhum documento '
      'de inventário foi consultado. As regras são aplicadas nesta ordem e o arquivo fica no primeiro grupo que '
      'servir; o <code>.dfm</code> acompanha sempre a sua unit.' + CRITERIA_NOTE + '</p>\n<ol>\n'
      f'<li><strong>{GROUP["montagem"][3]}:</strong> arquivos <code>.dpr</code> e <code>.dpk</code>. O '
      f'<code>{PROG}</code> tem {fmt(counted[a.entry]["total"])} linhas, das quais '
      f'{fmt(counted[a.entry]["comment"])} são o histórico de versões em comentário.</li>\n'
      f'<li><strong>{GROUP["pacote_sem_uso"][3]}:</strong> units que entraram na contagem só por estarem na lista '
      '<code>contains</code> de um pacote carregado pelo programa (vínculo “contains” da tabela “Por vínculo”), sem '
      'nenhuma cadeia de <code>uses</code> que parta do programa.</li>\n'
      f'<li><strong>{GROUP["tela_sem_chamada"][3]}:</strong> tela do módulo declarada no <code>{PROG}</code> que '
      'nenhum outro fonte contado cita em <code>uses</code> e que o programa não cria ao iniciar.</li>\n'
      + (CRITERIA_ITEMS() if CRITERIA_ITEMS else
      f'<li><strong>{GROUP["relatorios"][3]}:</strong> units da pasta <code>{MODULE}/Reports</code> e units '
      '<code>uCtrlRpt*</code> do módulo. Layout de relatório = classe-base <code>TFrmCmReport</code>; tela de filtro '
      '= as demais telas; rotina de apoio = unit sem tela.</li>\n'
      f'<li><strong>{GROUP["regras"][3]}:</strong> módulos de dados (classe-base <code>TDataModule</code>) e units '
      'das pastas <code>CtrlObjects</code>/<code>DbObjects</code> ou de nome <code>uCtrl*</code>/<code>uDb*</code>, '
      'do módulo ou das dependências.</li>\n'
      f'<li><strong>{GROUP["telas"][3]}:</strong> units da pasta <code>{MODULE}</code> que têm tela '
      '(<code>{$R *.DFM}</code>).</li>\n'
      f'<li><strong>{GROUP["comuns"][3]}:</strong> todo o restante alcançado pelo programa — telas-base e telas '
      'comuns da pasta <code>CM</code>, componentes e funções de uso geral.</li>\n') + '</ol>\n'
      '<p class="desc"><strong>Limites desta leitura:</strong> a classificação é estática (o sistema não foi '
      'executado). Os grupos H e I indicam ausência de referência no código do ' + NAME + '; se a equipe decidir migrar '
      'algum deles, basta somar as linhas do grupo ao total migrável. Formulários <code>.dfm</code> em formato '
      'binário não têm linhas de texto e continuam fora do total, como na contagem original.</p>\n')
    return "".join(out)


PFC99_BEGIN = "<!-- PFC-99:inicio — gerado por docs/tools/contagem_linhas_contab.py --write; não editar manualmente -->"
PFC99_END = "<!-- PFC-99:fim -->"


def sfp_fragment(r):
    """A mesma análise, como seção da página da recontagem do CONTAB (PFC-87)."""
    return (PFC99_BEGIN + '\n<section id="s5-distribuicao-linhas"><div class="section-title">5. Distribuição das '
            'linhas de código — o que é migrável e o que não é (PFC-99)</div>\n'
            f'<p class="desc">Mesmo quadro e mesmos números da página <a href="{PAGE.name}#distribuicao">Quantidade '
            'de linhas — Contab</a>. É uma contagem de linhas de código-fonte; não altera os pontos de função '
            'desta recontagem.</p>\n' + render_distribution(r) + '</section>\n' + PFC99_END + '\n')


def sfp_with_fragment(r):
    text = SFP_PAGE.read_text(encoding="utf-8")
    frag = sfp_fragment(r)
    if PFC99_BEGIN in text:
        i, j = text.index(PFC99_BEGIN), text.index(PFC99_END) + len(PFC99_END) + 1
        return text[:i] + frag + text[j:]
    anchor = '<section><div class="section-title">🔗 Navegação</div>'
    assert text.count(anchor) == 1, f"{SFP_PAGE.name}: ponto de inserção não encontrado"
    return text.replace(anchor, frag + "\n" + anchor, 1)


def zero_unlinked():
    d = {"files": 0}
    d.update({e: 0 for e in SOURCE_EXT})
    return d


# ---------------------------------------------------------------------------------------------------------------
# Saídas
# ---------------------------------------------------------------------------------------------------------------
fmt = nx.fmt
LINK_SHORT = {"programa": "programa", "dpr": "unit do .dpr", "uses": "uses a partir do programa",
              "pacote": "pacote do programa", "contains": "contains de pacote do programa"}


def render_csv(r):
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";", lineterminator="\n")
    dist = r.get("dist")
    extra = ["grupo", "migravel", "item", "criterio_do_grupo"] if dist else []
    w.writerow(["arquivo", "pasta", "tipo", "linhas_totais", "brancos", "comentarios", "codigo", "vinculo",
                "evidencia"] + extra)
    a = r["a"]
    for p in sorted(r["counted"], key=lambda x: rel(x).lower()):
        c = r["counted"][p]
        code, ev = a.link[p]
        more = []
        if dist:
            g, _, why, item = dist["info"][p]
            more = [f"{GROUP[g][1]} - {GROUP[g][3]}", "sim" if GROUP[g][2] else "não", rel(item), why]
        w.writerow([rel(p), top_folder(rel(p)), p.suffix.lower(), c["total"], c["blank"], c["comment"], c["code"],
                    LINK_SHORT[code], ev] + more)
    t = r["total"]
    w.writerow(["TOTAL", "", f"{t['files']} arquivos", t["total"], t["blank"], t["comment"], t["code"], "", ""]
               + [""] * len(extra))
    return buf.getvalue()


def index_item(r):
    """Item "Quantidade de linhas — <módulo>" da lista de index.html (mesmo formato do item da Recontagem Nexus)."""
    t = r["total"]
    return (f'<li><a href="{PAGE.name}"><strong>Quantidade de linhas — {NAME}</strong></a>'
            f'<span class="uc-meta"><code>{MODULE}</code> + dependências comprovadas · <strong>{fmt(t["total"])} linhas'
            f'</strong> ({fmt(t["code"])} de código)</span><span class="uc-meta">{INDEX_DESC}</span></li>\n')


def index_with_item(r):
    text = INDEX.read_text(encoding="utf-8")
    item = index_item(r)
    old = re.compile(r'<li><a href="' + re.escape(PAGE.name) + r'">.*?</li>\n')
    if old.search(text):
        return old.sub(lambda m: item, text, count=1)
    assert text.count("</ul>") == 1, "index.html: lista não encontrada"
    return text.replace("</ul>", item + "</ul>", 1)


def code_list(names):
    return ", ".join(f"<code>{html.escape(n)}</code>" for n in names)


def render(r):
    a, t, e = r["a"], r["total"], html.escape
    out = []
    w = out.append
    w(f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Quantidade de linhas — {NAME} — Recontagem Emprestimo/Contab — Blueprint AS-IS</title>
<link rel="stylesheet" href="../assets/css/style.css">
</head>
<body>
<!-- {CARD} — gerado por docs/tools/{TOOL} --write; não editar manualmente.
     Conferência: python3 -B docs/tools/{TOOL} --check -->
<header>
  <div class="badge">Blueprint AS-IS — Delphi 5 — {CARD}</div>
  <h1>🧮 Quantidade de linhas — {NAME}</h1>
  <p>{HEADER_DESC}</p>
</header>
<nav>
{NAV}
</nav>

<main>
""")
    # Totais
    w(f'<section id="totais"><div class="section-title">🧮 Totais do {MODULE} e dependências</div>\n<div class="stats">\n')
    for n, label in ((t["total"], "Linhas totais"), (t["blank"], "Linhas em branco"),
                     (t["comment"], "Linhas de comentário"), (t["code"], "Linhas de código")):
        w(f'  <div class="stat"><div class="n">{fmt(n)}</div><div class="l">{label}</div></div>\n')
    w("</div>\n")
    w(f'<p class="desc">Linhas de código = linhas totais − brancos − comentários: {fmt(t["total"])} − '
      f'{fmt(t["blank"])} − {fmt(t["comment"])} = <strong>{fmt(t["code"])}</strong>. {fmt(t["files"])} arquivos-fonte '
      f'contados, cada caminho uma única vez; o total é a soma das linhas de todos os arquivos únicos '
      f'(<a href="{CSV_FILE.name}">lista por arquivo, CSV</a>).</p>\n')
    n_all = len(r["files"])
    w('<div class="note-info"><p><strong>Fonte dos números:</strong> contagem direta dos arquivos da pasta '
      f'<code>Módulos Contab-Emprestimo</code> que têm vínculo com <code>{ENTRY}</code>. A pasta contém '
      f'também {OTHER}, por isso o número <strong>não</strong> é o total da pasta ({fmt(n_all)} arquivos): só '
      'entram os arquivos alcançados a partir do programa. Nenhum arquivo de fora da pasta entra na contagem (as '
      'pastas completas dos módulos são lidas só para a coluna “Linhas totais módulo” e a conferência da tabela por '
      'pasta — PFC-94) e nenhum número de documentação (<code>INVENTARIO.md</code>, <code>inventario-arquivos.csv</code>, '
      '<code>REVISAO-PFC-85.md</code>) ou da contagem da Migração NEXUS foi usado; nada é estimado. Esta contagem de '
      f'linhas complementa {SFP_REF} e não altera os totais de pontos de função.</p></div>\n'
      '</section>\n\n')

    if r.get("dist"):
        w('<section id="distribuicao"><div class="section-title">🧩 Distribuição das linhas por grupo — o que é '
          f'migrável e o que não é ({DIST_CARD})</div>\n' + render_distribution(r) +
          (f'<p class="desc">O mesmo quadro está publicado na página <a href="{SFP_PAGE.name}#s5-distribuicao-linhas">'
           'Recontagem CONTAB (PFC-87)</a>.</p>\n' if SFP_PAGE else '') + '</section>\n\n')

    def cells(v, strong=False):
        s, es = ("<strong>", "</strong>") if strong else ("", "")
        return "".join(f"<td>{s}{fmt(v[k])}{es}</td>" for k in ("files",) + KEYS)

    head6 = ('<th>Arquivos</th><th>Linhas totais</th><th>Brancos</th><th>Comentários</th><th>Linhas de código</th>'
             '</tr></thead><tbody>\n')
    # Por tipo
    w('<section id="por-tipo"><div class="section-title">📄 Por tipo de arquivo</div>\n<div class="table-wrap"><table>'
      '<thead><tr><th>Tipo</th>' + head6)
    for ext in SOURCE_EXT:
        v = r["by_ext"].get(ext)
        if v:
            w(f'<tr><td><code>{ext}</code></td>{cells(v)}</tr>\n')
    w(f'<tr><td><strong>Total</strong></td>{cells(t, True)}</tr>\n</tbody></table></div>\n')
    absent = [x for x in SOURCE_EXT if x not in r["by_ext"]]
    if absent:
        w(f'<p class="desc">Nenhum arquivo {code_list(absent)} com vínculo com o {MODULE} foi encontrado.</p>\n')
    w('</section>\n\n')

    # Por pasta
    w('<section id="por-pasta"><div class="section-title">📂 Por pasta (módulo e dependências)</div>\n'
      '<p class="desc">Cada pasta de primeiro nível de <code>Módulos Contab-Emprestimo</code> com arquivos vinculados '
      'ao ' + MODULE + '; cada arquivo em uma única pasta. De cada pasta entram só os arquivos alcançados — não a pasta '
      'inteira. <strong>Linhas totais módulo</strong> (PFC-94) é o tamanho da pasta completa do módulo na raiz do '
      'repositório — todas as linhas (com brancos e comentários) de todos os fontes em texto, usados ou não pelo '
      + MODULE + ' —, para comparar com as linhas contadas; não entra em nenhum total da contagem.</p>\n'
      '<div class="table-wrap"><table><thead><tr><th>Parcela</th><th>Arquivos</th><th>Linhas totais (Brancos e '
      'Comentários)</th><th>Linhas de código</th><th>Linhas totais módulo</th></tr></thead><tbody>\n')
    ms = r["module_sizes"]

    def row(label, v, size, strong=False):
        s, es = ("<strong>", "</strong>") if strong else ("", "")
        return (f'<tr><td>{s}{label}{es}</td><td>{s}{fmt(v["files"])}{es}</td><td>{s}{fmt(v["total"])}{es} '
                f'({fmt(v["blank"])} e {fmt(v["comment"])})</td><td>{s}{fmt(v["code"])}{es}</td>'
                f'<td>{s}{fmt(size)}{es}</td></tr>\n')
    own = [f for f, _ in MODULE_ROWS]
    deps = sorted(f for f in r["by_folder"] if f not in own)
    dep_total, own_total = zero(), zero()
    own_size = sum(ms[f]["total"] for f in own)
    dep_size = sum(ms[d]["total"] for d in deps)
    for folder, label in MODULE_ROWS:
        w(row(label, r["by_folder"][folder], ms[folder]["total"]))
        for k in own_total:
            own_total[k] += r["by_folder"][folder][k]
    if len(MODULE_ROWS) > 1:
        w(row("Subtotal do módulo (programa e pacotes próprios)", own_total, own_size, True))
    for d in deps:
        w(row(f"Dependência <code>{e(d)}</code>", r["by_folder"][d], ms[d]["total"]))
        for k in dep_total:
            dep_total[k] += r["by_folder"][d][k]
    w(row("Subtotal das dependências (únicas)", dep_total, dep_size, True))
    w(row(f"Total {MODULE} + dependências", t, own_size + dep_size, True))
    w("</tbody></table></div>\n")
    w('<p class="desc">Nas linhas de subtotal e de total, “Linhas totais módulo” é a soma dos módulos listados acima. '
      'Formulários <code>.dfm</code> em formato binário não têm linhas de texto e ficam fora também do tamanho do '
      'módulo.</p>\n')

    # Confirmação (PFC-94): só as linhas da dependência são contadas
    issues = {d: r["size_issues"][d] for d in deps if d in r["size_issues"]}
    whole = [d for d in deps if r["by_folder"][d]["files"] == ms[d]["files"] and d not in issues]
    ok = not issues and not whole
    reduced = sum(ms[d]["reduced"] for d in deps)
    w(f'<h3 style="margin-top:1.5rem">Confirmação: as dependências contam só as linhas usadas? '
      f'{"Sim" if ok else "Não"}</h3>\n'
      f'<div class="note-info"><p><strong>{"Sim" if ok else "Não"}</strong> — '
      + (f'nas {len(deps)} dependências do {MODULE} (100%) entram somente os arquivos vinculados ao módulo, e não a '
         'pasta inteira.' if ok else
         f'em {len(issues) + len(whole)} das {len(deps)} dependências do {MODULE} a conferência não se confirmou; '
         'os casos estão listados abaixo, com o valor encontrado e o valor correto.')
      + ' Conferido (PFC-94) para cada dependência: (1) cada arquivo contado tem vínculo próprio com o programa — o '
        f'fonte e a cláusula que o referencia estão na coluna <code>evidencia</code> da <a href="{CSV_FILE.name}">lista '
        'por arquivo</a>; nenhum entra por estar na pasta; (2) cada arquivo contado existe, no mesmo caminho, na pasta '
        'completa do módulo e não tem mais linhas que o original; (3) os arquivos e as linhas contados são menos que '
        'os da pasta completa. A contagem é por arquivo: o arquivo alcançado entra inteiro, sem recorte por rotina.'
      + (f' Em {fmt(reduced)} arquivo(s) <code>.dpk</code> o contado é menor que o original, porque a cláusula '
         '<code>contains</code> foi reduzida às units usadas (PFC-84/PFC-85).' if reduced else '')
      + '</p></div>\n')
    if issues or whole:
        w('<ul>\n')
        for d in sorted(set(issues) | set(whole)):
            for msg in issues.get(d, []):
                w(f'<li>Dependência <code>{e(d)}</code>: {msg}.</li>\n')
            if d in whole:
                w(f'<li>Dependência <code>{e(d)}</code>: todos os {fmt(ms[d]["files"])} arquivos da pasta completa '
                  'foram alcançados (a pasta inteira está vinculada).</li>\n')
        w('</ul>\n')
    w('<div class="table-wrap"><table><thead><tr><th>Dependência</th><th>Arquivos contados</th><th>Arquivos do módulo '
      'completo</th><th>Linhas totais contadas</th><th>Linhas totais módulo</th><th>Parte usada (linhas)</th>'
      '<th>Só o vinculado?</th></tr></thead><tbody>\n')
    for d in deps:
        v, m = r["by_folder"][d], ms[d]
        share = f'{100 * v["total"] / m["total"]:.1f}'.replace(".", ",") + "%" if m["total"] else "—"
        w(f'<tr><td><code>{e(d)}</code></td><td>{fmt(v["files"])}</td><td>{fmt(m["files"])}</td>'
          f'<td>{fmt(v["total"])}</td><td>{fmt(m["total"])}</td><td>{share}</td>'
          f'<td>{"Não" if d in issues or d in whole else "Sim"}</td></tr>\n')
    dv = {"files": sum(ms[d]["files"] for d in deps)}
    share = f'{100 * dep_total["total"] / dep_size:.1f}'.replace(".", ",") + "%" if dep_size else "—"
    w(f'<tr><td><strong>Dependências</strong></td><td><strong>{fmt(dep_total["files"])}</strong></td>'
      f'<td><strong>{fmt(dv["files"])}</strong></td><td><strong>{fmt(dep_total["total"])}</strong></td>'
      f'<td><strong>{fmt(dep_size)}</strong></td><td><strong>{share}</strong></td>'
      f'<td><strong>{"Sim" if ok else "Não"}</strong></td></tr>\n</tbody></table></div>\n')
    all_tops = sorted({top_folder(rel(p)) for p in r["files"]} - {"(raiz)"})
    no_link = [f for f in all_tops if f not in r["by_folder"]]
    w(f'<p class="desc">Pastas de <code>Módulos Contab-Emprestimo</code> sem nenhum arquivo vinculado ao {MODULE} '
      f'(0 linha nesta contagem): {code_list(no_link) if no_link else "nenhuma"}.</p>\n</section>\n\n')

    # Por vínculo
    w(f'<section id="dependencias"><div class="section-title">🔗 Por vínculo com o {MODULE}</div>\n'
      '<p class="desc">Cada arquivo contado aparece em um único vínculo — o primeiro pelo qual foi alcançado, na ordem '
      'abaixo. A evidência de cada arquivo (o fonte e a cláusula que o referencia) está na coluna '
      f'<code>evidencia</code> da <a href="{CSV_FILE.name}">lista por arquivo</a>.</p>\n'
      '<div class="table-wrap"><table><thead><tr><th>Vínculo</th>' + head6)
    for code, label in links():
        v = r["by_link"].get(code)
        if v:
            w(f'<tr><td>{label}</td>{cells(v)}</tr>\n')
    w(f'<tr><td><strong>Total</strong></td>{cells(t, True)}</tr>\n</tbody></table></div>\n')
    prog = zero()
    for code in ("programa", "dpr", "uses"):
        for k in prog:
            prog[k] += r["by_link"].get(code, zero())[k]
    w(f'<p class="desc">Leitura: o programa e tudo o que ele alcança por <code>uses</code> somam '
      f'<strong>{fmt(prog["total"])}</strong> linhas ({fmt(prog["code"])} de código) em {fmt(prog["files"])} arquivos; '
      f'as demais linhas são dos pacotes de execução que o <code>{EXE}</code> carrega '
      '(<code>UsePackages=1</code>): entram por serem parte da estrutura do projeto, ainda que nenhuma unit do '
      'programa as cite diretamente.</p>\n')
    w('<div class="table-wrap"><table><thead><tr><th>Pacote do programa com <code>.dpk</code> na pasta</th>'
      '<th>Origem</th></tr></thead><tbody>\n')
    for d in a.packages:
        w(f'<tr><td><code>{e(rel(d))}</code></td><td>{e(a.link[d][1])}</td></tr>\n')
    w('</tbody></table></div>\n</section>\n\n')

    # Regras
    w('<section id="regras"><div class="section-title">📜 Regras da contagem</div>\n<ul>\n'
      '<li><strong>Arquivos contados:</strong> fontes Delphi em texto — <code>.pas</code>, <code>.dfm</code> (formato '
      'texto), <code>.inc</code>, <code>.dpr</code> e <code>.dpk</code> — com vínculo com o ' + MODULE + '. Cada arquivo é '
      'identificado pelo caminho real dentro da pasta e entra uma única vez; arquivos distintos com o mesmo nome ou '
      'conteúdo não são mesclados.</li>\n'
      '<li><strong>Branco:</strong> linha só com espaços/tabulações. <strong>Comentário:</strong> linha só com comentário '
      'Pascal (<code>{ }</code>, <code>(* *)</code> ou <code>//</code>, fora de strings). <strong>Código:</strong> todas as '
      'outras linhas, inclusive as que misturam código e comentário e as diretivas <code>{$ }</code>. Os <code>.dfm</code>'
      ' não têm comentário. São as mesmas regras (e o mesmo código de classificação) da página '
      '<a href="../recontagem-nexus/quantidade-linhas.html">Quantidade de linhas — Migração NEXUS</a>.</li>\n'
      '<li><strong>Linhas físicas:</strong> CR, LF ou CRLF terminam uma linha; a última linha sem quebra final também '
      'conta; comentários de bloco que atravessam linhas contam como comentário em cada linha.</li>\n'
      '<li>' + MODULE_RULE + '</li>\n'
      '<li><strong>Ponto de entrada:</strong> <code>' + ENTRY + '</code> (<code>' + EXE + '</code> em '
      '<code>3-Sistemas.bpg</code>). <strong>Percurso:</strong> units do <code>.dpr</code> '
      '(<code>X in \'caminho\'</code>); <code>uses</code> das seções <code>interface</code> e '
      '<code>implementation</code>; <code>{$I arquivo}</code>; <code>.dfm</code> de mesmo nome das units com '
      '<code>{$R *.DFM}</code>; pacotes da linha <code>Packages=</code> de <code>' + DOFN + '</code>, o '
      '<code>requires</code> desses pacotes e as units do <code>contains</code> — repetido até não surgirem novos '
      'arquivos.</li>\n'
      '<li><strong>Resolução de nomes:</strong> caminho explícito; unit declarada no <code>' + PROG + '</code>; pasta do '
      'programa; unit contida em pacote do programa; pasta do fonte que faz a referência; único arquivo com esse nome '
      'na pasta. Com mais de um candidato no mesmo passo nada é escolhido (ver Limitações).</li>\n'
      '<li><strong>Reprodução:</strong> <code>python3 -B docs/tools/' + TOOL + ' --check</code> refaz o '
      'levantamento e a contagem e confere que esta página e a lista por arquivo são idênticas ao resultado.</li>\n'
      '</ul>\n')

    # Fora da contagem
    w('<h3 style="margin-top:1.5rem">Arquivos da pasta fora da contagem de linhas</h3>\n'
      f'<p class="desc">A pasta <code>Módulos Contab-Emprestimo</code> tem {fmt(n_all)} arquivos; {fmt(t["files"])} '
      f'foram contados e {fmt(n_all - t["files"])} ficaram fora, pelos motivos abaixo.</p>\n'
      '<div class="table-wrap"><table><thead><tr><th>Tipo</th><th>Arquivos</th><th>Motivo</th></tr></thead><tbody>\n')
    out_sum = 0
    unl = r["unlinked_by_folder"]
    for folder in sorted(unl):
        u = unl[folder]
        detail = ", ".join(f"{fmt(u[x])} {x}" for x in SOURCE_EXT if u[x])
        w(f'<tr><td>Fontes de <code>{e(folder)}</code> ({detail})</td><td>{fmt(u["files"])}</td><td>fonte Delphi sem '
          f'vínculo com o {MODULE} (não alcançado a partir de <code>{PROG}</code>)</td></tr>\n')
        out_sum += u["files"]
    reasons = (("bin", "formulário em formato binário — sem linhas de texto (vinculado ao " + MODULE + "; não contado "
                       "nem estimado)"),
               ("ref", "referenciado pelo " + MODULE + " (<code>{$R}</code> ou configuração do projeto), mas não é fonte "
                       "Delphi em texto"),
               ("other", "não é fonte Delphi em texto"))
    for key, why in reasons:
        kinds = r["not_counted"].get(key, {})
        for kind in sorted(kinds, key=lambda k: (-kinds[k], k)):
            w(f'<tr><td><code>{e(kind)}</code></td><td>{fmt(kinds[kind])}</td><td>{why}</td></tr>\n')
            out_sum += kinds[kind]
    assert out_sum == n_all - t["files"], (out_sum, n_all, t["files"])
    w(f'<tr><td><strong>Total fora da contagem</strong></td><td><strong>{fmt(out_sum)}</strong></td><td></td></tr>\n'
      '</tbody></table></div>\n</section>\n\n')

    if EXTRA_SECTION:
        w(EXTRA_SECTION(r))

    # Limitações
    w('<section id="limitacoes"><div class="section-title">⚠️ Limitações e critérios adotados</div>\n')
    # 1. não localizadas
    pk = sorted(a.missing_pkgs, key=str.lower)
    un = sorted(a.missing_units)
    w('<h3>1. Dependências referenciadas e não localizadas na pasta</h3>\n'
      '<p class="desc">Não foram procuradas fora de <code>Módulos Contab-Emprestimo</code> e não têm nenhuma linha na '
      'contagem. São, em geral, bibliotecas do Delphi 5 (VCL/RTL) e componentes de terceiros, cujo fonte não faz parte '
      'da pasta.</p>\n')
    w(f'<p><strong>Pacotes sem <code>.dpk</code> na pasta ({len(pk)}):</strong> '
      f'{code_list(pk) if pk else "nenhum"}.</p>\n')
    w(f'<p><strong>Units citadas em <code>uses</code> sem <code>.pas</code> na pasta ({len(un)}):</strong> '
      f'{code_list(un) if un else "nenhuma"}.</p>\n')
    mp = sorted(set(a.missing_paths))
    w(f'<p><strong>Arquivos citados por caminho (<code>in \'…\'</code>, <code>contains</code>, <code>{{$I}}</code>, '
      f'<code>{{$R}}</code>) e não encontrados ({len(mp)}):</strong>{"" if mp else " nenhum."}</p>\n')
    if mp:
        w('<div class="table-wrap"><table><thead><tr><th>Fonte que referencia</th><th>Tipo</th><th>Referência</th>'
          '</tr></thead><tbody>\n')
        for src, kind, ref in mp:
            w(f'<tr><td><code>{e(src)}</code></td><td><code>{e(kind)}</code></td><td><code>{e(ref)}</code></td></tr>\n')
        w('</tbody></table></div>\n')
    outs = sorted(set(a.outside))
    w(f'<p><strong>Referências que apontam para fora da pasta permitida ({len(outs)}):</strong> '
      + ("; ".join(f"<code>{e(ref)}</code> em <code>{e(src)}</code>" for src, _, ref in outs) + " — não seguidas."
         if outs else "nenhuma.") + '</p>\n')
    sp = [ln.split("=", 1)[1].strip() for ln in nx.read_text(a.by_path[DOF.lower()]).splitlines()
          if ln.lower().startswith("searchpath=")]
    w(f'<p class="desc">O <code>SearchPath</code> de <code>{DOFN}</code> é <code>{e(";".join(sp))}</code> '
      f'{SEARCHPATH_NOTE}</p>\n')

    # 2. ambiguidades
    w('<h3 style="margin-top:1.5rem">2. Ambiguidades de arquivos com o mesmo nome</h3>\n')
    if a.ambiguous or a.case_collisions:
        w('<p class="desc">Referências com mais de um arquivo candidato e sem regra que decida: nenhum candidato foi '
          'escolhido e nenhum entrou na contagem por essa referência.</p>\n'
          '<div class="table-wrap"><table><thead><tr><th>Referência</th><th>Candidatos</th><th>Citada em</th></tr>'
          '</thead><tbody>\n')
        for key in sorted(a.ambiguous):
            cands, srcs = a.ambiguous[key]
            w(f'<tr><td><code>{e(key)}</code></td><td>{code_list(cands)}</td><td>{code_list(sorted(srcs))}</td></tr>\n')
        for k in a.case_collisions:
            w(f'<tr><td><code>{e(k)}</code></td><td>caminhos que diferem só por maiúsculas/minúsculas</td><td>—</td>'
              '</tr>\n')
        w('</tbody></table></div>\n')
    else:
        w('<p>Nenhuma ocorrência: toda referência resolvida apontou para um único arquivo, e não há caminhos que '
          'difiram só por maiúsculas/minúsculas.</p>\n')
    dup = {k: v for k, v in a.units.items() if len(v) > 1}
    used_dup = sorted(k for k, v in dup.items() if any(p in r["counted"] for p in v))
    if used_dup:
        w(f'<p class="desc">Há {len(dup)} nomes de unit com mais de um <code>.pas</code> na pasta; {len(used_dup)} '
          'deles têm arquivo na contagem, e em todos a referência foi decidida por caminho explícito, pela declaração '
          f'no <code>{PROG}</code>, pela pasta do programa ou pelo <code>contains</code> de um pacote do programa — '
          'sem escolha arbitrária. O arquivo homônimo não referenciado não foi contado:</p>\n'
          '<div class="table-wrap"><table><thead><tr><th>Unit</th><th>Contado</th><th>Homônimo não contado</th></tr>'
          '</thead><tbody>\n')
        for k in used_dup:
            inn = [rel(p) for p in dup[k] if p in r["counted"]]
            outn = [rel(p) for p in dup[k] if p not in r["counted"]]
            w(f'<tr><td><code>{e(k)}</code></td><td>{code_list(inn)}</td>'
              f'<td>{code_list(outn) if outn else "— (todos referenciados por caminho próprio)"}</td></tr>\n')
        w('</tbody></table></div>\n')
    else:
        w('<p class="desc">Nenhum nome de unit com mais de um <code>.pas</code> na pasta tem arquivo na contagem.</p>\n')

    # 3. não legíveis / binários
    w('<h3 style="margin-top:1.5rem">3. Arquivos não legíveis ou em formato binário</h3>\n')
    if r["binary_dfm"]:
        w(f'<p><strong>{len(r["binary_dfm"])} formulário(s) <code>.dfm</code> em formato binário</strong> vinculado(s) '
          f'ao {MODULE}: não têm linhas de texto, não foram contados e nenhuma quantidade foi estimada.</p>\n'
          '<div class="table-wrap"><table><thead><tr><th>Arquivo</th><th>Vínculo</th></tr></thead><tbody>\n')
        for p in sorted(r["binary_dfm"], key=rel):
            w(f'<tr><td><code>{e(rel(p))}</code></td><td>{e(a.link[p][1])}</td></tr>\n')
        w('</tbody></table></div>\n')
    else:
        w(f'<p>Nenhum <code>.dfm</code> em formato binário entre os arquivos vinculados ao {MODULE}.</p>\n')
    if r["unreadable"]:
        w('<p><strong>Arquivos que não puderam ser lidos (não contados):</strong> '
          + "; ".join(f"<code>{e(rel(p))}</code> ({e(msg)})" for p, msg in r["unreadable"]) + '.</p>\n')
    else:
        w('<p>Nenhum arquivo ilegível: todos os fontes alcançados foram lidos por inteiro.</p>\n')
    res = sorted(a.resources, key=rel)
    w(f'<p>Recursos binários referenciados por <code>{{$R}}</code> e presentes na pasta ({len(res)}), não contados: '
      f'{code_list([rel(p) for p in res]) if res else "nenhum"}.</p>\n')
    w('<p>Links simbólicos ou atalhos na pasta: '
      + (code_list(r["skipped_links"]) + " — não seguidos." if r["skipped_links"] else "nenhum.") + '</p>\n')

    # 4. critérios
    w('<h3 style="margin-top:1.5rem">4. Critérios adotados onde a referência é omissa</h3>\n<ul>\n'
      '<li><strong>Recorte por arquivo, não por pasta.</strong> A página de referência conta a pasta inteira; aqui a '
      'pasta tem outro módulo, então cada arquivo precisa de vínculo próprio com o ' + MODULE + '. Fontes da própria pasta '
      '<code>' + MODULE + '</code> que o programa não referencia ficaram fora (ver “Arquivos da pasta fora da contagem”).</li>\n'
      '<li><strong>Pacotes de execução.</strong> O projeto usa pacotes (<code>UsePackages=1</code>). As units do '
      '<code>contains</code> dos pacotes do programa presentes na pasta entram como estrutura do projeto, e ficam '
      'separadas na tabela “Por vínculo” para quem quiser considerar só o que o programa alcança por <code>uses</code>.'
      '</li>\n'
      '<li><strong>Compilação condicional.</strong> <code>uses</code> dentro de <code>{$IFDEF}</code> são seguidos em '
      'todos os ramos (as definições de compilação não são avaliadas).</li>\n'
      '<li><strong>Configurações.</strong> <code>.dof</code>, <code>.cfg</code> e <code>.bpg</code> servem só para '
      'identificar dependências; não são contados, como na referência.</li>\n'
      '<li><strong>Caminhos.</strong> Comparados sem diferenciar maiúsculas de minúsculas (o projeto é Windows: o '
      '<code>.dpr</code> cita <code>..\\..\\Cm\\…</code> e a pasta é <code>CM</code>); <code>C:\\ProjetosCM5\\…</code> '
      'é lido como a raiz da pasta.</li>\n' + EXTRA_CRITERIA)
    fd, fu = sorted(a.fallback_dir), sorted(a.fallback_unique)
    w(f'<li><strong>Units resolvidas pela pasta do fonte que as referencia ({len(fd)}):</strong> '
      f'{code_list(fd) if fd else "nenhuma"}.</li>\n'
      f'<li><strong>Arquivos resolvidos por serem o único com o nome citado na pasta ({len(fu)}):</strong> '
      f'{code_list(fu) if fu else "nenhum"}.'
      + (' Não estão em nenhum projeto ou pacote; entram porque um fonte do ' + MODULE + ' os cita em <code>uses</code> e não '
         'há outro arquivo com o mesmo nome.' if fu else '') + '</li>\n</ul>\n')
    w('</section>\n\n</main>\n\n<footer>\n'
      f'<p>Blueprint AS-IS — {CARD} — Quantidade de linhas do {MODULE} e dependências — pasta Módulos Contab-Emprestimo | '
      'Sistema legado Delphi 5 | pt-BR</p>\n</footer>\n</body>\n</html>\n')
    return "".join(out)


def main(doc=None):
    ap = argparse.ArgumentParser(description=doc or __doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--write", action="store_true", help="gera a página e o CSV")
    g.add_argument("--check", action="store_true", help="reconta e compara com a página e o CSV existentes")
    args = ap.parse_args()
    r = compute()
    a, t = r["a"], r["total"]
    print(f"Arquivos: {t['files']}  total: {t['total']}  brancos: {t['blank']}  comentários: {t['comment']}  "
          f"código: {t['code']}")
    for f in sorted(r["by_folder"]):
        v = r["by_folder"][f]
        print(f"  {f:20} {v['files']:>5} arq {v['total']:>9} linhas {v['code']:>9} código"
              f"   módulo completo: {r['module_sizes'][f]['total']:>9} linhas")
    print("Divergências da conferência PFC-94 (só linhas vinculadas): "
          + (str(r["size_issues"]) if r["size_issues"] else "nenhuma"))
    for code, _ in links():
        v = r["by_link"].get(code, zero())
        print(f"  vínculo {code:9} {v['files']:>5} arq {v['total']:>9} linhas")
    if r.get("dist"):
        d = r["dist"]
        for key, letter, mig, name, _ in GROUPS:
            v = d["groups"][key]
            print(f"  grupo {letter} {name[:48]:48} {v['items']:>4} itens {v['files']:>4} arq {v['total']:>8} linhas "
                  f"{v['code']:>8} código {v['comment']:>6} coment. {v['blank']:>6} vazias")
        print(f"  migrável: {d['mig']['total']}  não migrável: {d['non']['total']}  "
              f"diferença para o total: {d['all']['total'] - t['total']}")
    print(f"Não localizados: {len(a.missing_pkgs)} pacotes, {len(a.missing_units)} units, "
          f"{len(set(a.missing_paths))} caminhos; ambiguidades: {len(a.ambiguous)}; .dfm binários: "
          f"{len(r['binary_dfm'])}; ilegíveis: {len(r['unreadable'])}")
    page, table = render(r), render_csv(r)
    if args.write:
        PAGE.write_text(page, encoding="utf-8", newline="\n")
        CSV_FILE.write_text(table, encoding="utf-8", newline="\n")
        INDEX.write_text(index_with_item(r), encoding="utf-8", newline="\n")
        if r.get("dist") and SFP_PAGE:
            SFP_PAGE.write_text(sfp_with_fragment(r), encoding="utf-8", newline="\n")
            print(f"Gravado: seção PFC-99 em {SFP_PAGE.relative_to(REPO)}")
        print(f"Gravado: {PAGE.relative_to(REPO)}, {CSV_FILE.relative_to(REPO)} e item em {INDEX.relative_to(REPO)}")
    elif args.check:
        bad = [f for f, want in ((PAGE, page), (CSV_FILE, table))
               if not f.exists() or f.read_text(encoding="utf-8") != want]
        if index_item(r) not in INDEX.read_text(encoding="utf-8"):
            bad.append(INDEX)
        if r.get("dist") and SFP_PAGE and sfp_fragment(r) not in SFP_PAGE.read_text(encoding="utf-8"):
            bad.append(SFP_PAGE)
        if bad:
            print("ERRO: difere da recontagem (rode --write): " + ", ".join(str(f.relative_to(REPO)) for f in bad))
            return 1
        print("OK: página, CSV e item da lista iguais à recontagem.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
