#!/usr/bin/env python3
"""PFC-84 — Pasta "Módulos Contab-Emprestimo": CONTAB, EMPRESTIMO e EMPRESTIMOBPL isolados com as suas dependências.

Uso (a partir da raiz do repositório):
    python3 -B docs/tools/modulos_contab_emprestimo.py            # simula: imprime o recorte
    python3 -B docs/tools/modulos_contab_emprestimo.py --write    # (re)cria a pasta e valida o resultado
    python3 -B docs/tools/modulos_contab_emprestimo.py --check    # só valida a pasta existente (integridade + inventário)

Mesmo modelo do PFC-75 (docs/tools/migracao_nexus.py, pasta "Migração NEXUS"), apontado para os programas
CONTAB/Fontes/Contab.dpr e EMPRESTIMO/Fontes/emprestimo.dpr. O que entra na pasta (caminhos relativos idênticos aos
da raiz do repositório = C:\\ProjetosCM5\\):
  1. Módulos (AC1): as pastas inteiras CONTAB/, EMPRESTIMO/ e EMPRESTIMOBPL/ (todos os arquivos versionados), byte a
     byte. EMPRESTIMOBPL contém os pacotes próprios do Empréstimo (CMObjetosEP50, CMIntegraEP50, CMExecEP50).
  2. Dependências (AC2): fechamento do PFC-26 (contagem_docs1.analyze_program: Packages= do .dof + requires recursivo
     dos .dpk próprios + units do .dpr com caminho explícito e do SearchPath). De cada dependência entram só as units
     do FECHAMENTO DE COMPILAÇÃO dos dois programas (migracao_nexus.compile_closure: uses transitivos a partir do .dpr
     e dos fontes das pastas dos módulos, inclusive units importadas implicitamente), com o .dfm de mesmo nome, os
     recursos {$R}/{$I}, o .dpk e o .dof/.cfg do pacote. Uma unit entra inteira.
  3. .dpk de dependência com units fora do fechamento: a cláusula contains é reduzida às units copiadas (comentário
     PFC-84 na linha do contains); requires não muda — todo pacote próprio requerido também está na pasta.
  4. Grupos de build da raiz (1-BPL.Padrao.bpg, 2-BPL.Negocio.bpg, 3-Sistemas.bpg): só os projetos cujos fontes estão
     na pasta.
  5. INVENTARIO.md e inventario-arquivos.csv (AC4).

Revisão PFC-85 (relatório: Módulos Contab-Emprestimo/REVISAO-PFC-85.md):
  * o fechamento de compilação é calculado com compile_closure(..., whole_packages=False): a regra do PFC-75 "pacote
    próprio sem nenhuma unit alcançada fica inteiro" não vale aqui. Cada arquivo de dependência copiado é alcançado por
    CONTAB ou EMPRESTIMO por uma cadeia de referências (uses, contains, "in 'caminho'", .dfm de mesmo nome, {$R}/{$I},
    {%File} e .dof/.cfg do pacote). Um pacote requerido sem nenhuma unit alcançada fica só com o .dpk (cláusula contains
    retirada, requires mantido) e os arquivos que o .dpk cita;
  * units alcançadas só por fontes dos módulos que o .dpr não compila são mantidas e marcadas como questão em aberto
    (seção 4.1 do inventário e coluna observacao do CSV);
  * referências {%File '...'} dos .dpk de dependência contam como referência de projeto (copiadas e validadas).

Validação (--write e --check), refazendo a análise com a raiz apontando para a pasta:
  * só as 3 pastas de módulo (cópias byte a byte de todos os arquivos versionados) e pastas que contêm apenas
    arquivos de dependência; nenhum outro programa (.dpr) do sistema dentro da pasta (AC1/AC3);
  * mesmo fechamento de pacotes, mesmas units do .exe, mesmo fechamento de compilação e nenhum
    contains/uses/requires/"in 'caminho'" próprio de fonte compilado sem arquivo dentro da pasta (AC2);
  * INVENTARIO.md e inventario-arquivos.csv iguais ao que o script gera a partir do conteúdo da pasta (AC4);
  * nenhum arquivo versionado fora da pasta alterado em relação ao HEAD (AC5);
  * nenhum {%File '...'} de .dpk de pacote próprio sem arquivo na pasta (PFC-85).
"""
import argparse
import csv
import io
import posixpath
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contagem_delphi5 as c18  # noqa: E402
import contagem_docs1 as c26  # noqa: E402
import migracao_nexus as mn  # noqa: E402

REPO = c18.ROOT
FOLDER = "Módulos Contab-Emprestimo"
INVENTORY = "INVENTARIO.md"
CSV_FILE = "inventario-arquivos.csv"
SCRIPT = "docs/tools/modulos_contab_emprestimo.py"
# chave, nome, pastas do módulo, .dpr, .dof
PROGRAMS = [
    ("contab", "CONTABILIDADE", ["CONTAB"], "CONTAB/Fontes/Contab.dpr", "CONTAB/Fontes/Contab.dof"),
    ("emprestimo", "EMPRÉSTIMO", ["EMPRESTIMO", "EMPRESTIMOBPL"],
     "EMPRESTIMO/Fontes/emprestimo.dpr", "EMPRESTIMO/Fontes/emprestimo.dof"),
]
MODULE_FOLDERS = [f for p in PROGRAMS for f in p[2]]
EXPECTED_MODULE_FILES = 1556  # arquivos versionados de CONTAB/ + EMPRESTIMO/ + EMPRESTIMOBPL/ (AC1)
TOP_BPG = ["1-BPL.Padrao.bpg", "2-BPL.Negocio.bpg", "3-Sistemas.bpg"]
COMPLEMENT = "Complemento (Library Path)"
PFC84_MARK = "{ PFC-84 (Módulos Contab-Emprestimo): cláusula contains reduzida às units alcançadas por CONTAB e EMPRESTIMO"
PFC85_MARK = ("{ PFC-85 (Módulos Contab-Emprestimo): cláusula de units retirada — nenhuma unit deste pacote é alcançada"
              " por CONTAB ou EMPRESTIMO; requires mantido porque o pacote continua citado em Packages=/requires")
PFC85_DOUBT = "PFC-85: alcançada só por fonte do módulo que o .dpr não compila — mantida (questão em aberto)"
PFC85_WHOLE = "PFC-85: no PFC-84 só era copiada pela regra de pacote inteiro; nenhuma referência dos módulos a alcança"
REPORT = "REVISAO-PFC-85.md"
FILE_RE = re.compile(r"\{%File\s+'([^']+)'\s*\}", re.I)
# Pastas da raiz que são módulos fora do escopo; se existirem dentro da pasta, só podem ter arquivos de dependência.
OTHER_MODULES = ["FOLHA", "CPAGAR", "CRECEBER", "ORCAMENTO", "CFINAN", "BENEFICIOPREV", "CONTRIBUICAOPREV",
                 "INVESTIMENTOS", "CENTRALAP"]

# compile_closure (PFC-75) lê estes globais do módulo migracao_nexus.
mn.MODULE_FOLDERS = MODULE_FOLDERS
mn.COMPLEMENTS = {}


def set_root(root):
    mn.set_root(root)


def in_module(rel):
    return any(c26.in_folder(rel, f) for f in MODULE_FOLDERS)


def file_refs(index, rel):
    """Arquivos citados por {%File '...'} num .dpk (referência de projeto da IDE) que existem."""
    base = posixpath.dirname(rel)
    out = []
    for path in FILE_RE.findall(c26.read(rel)):
        found = c26.resolve(index, base, path)
        if found and found not in out:
            out.append(found)
    return out


def program_tuple(p):
    key, nome, folders, dpr, dof = p
    return key, nome, folders[0], dpr, dof


# ── Seleção ──────────────────────────────────────────────────────────────────────────────────────

def analyze(index, own, every_dpk, module_files, compare=False):
    """Fechamento PFC-26 + fechamento de compilação PFC-75 de cada programa, sem a regra de pacote inteiro (PFC-85).
    compare=True guarda também o fechamento com a regra (recorte do PFC-84), só para o inventário."""
    progs = []
    for p in PROGRAMS:
        a = c26.analyze_program(index, own, every_dpk, program_tuple(p))
        mf = [rel for f in p[2] for rel in module_files[f]]
        a["module_folders"] = p[2]
        a["cc"] = mn.compile_closure(index, a, mf, mn.OWN_NAMES, whole_packages=False)
        if compare:
            a["cc_pfc84"] = mn.compile_closure(index, a, mf, mn.OWN_NAMES)
        progs.append(a)
    return progs


def select():
    set_root(REPO)
    index = c26.build_path_index()
    own = mn.OWN_PACKAGES
    every_dpk = c26.all_dpks(index)
    module_files = {f: mn.tracked_files(f + "/") for f in MODULE_FOLDERS}
    progs = analyze(index, own, every_dpk, module_files, compare=True)
    closure = set().union(*(p["cc"]["files"] for p in progs))
    whole_only = set().union(*(p["cc_pfc84"]["files"] for p in progs)) - closure
    compiled = set().union(*(p["cc"]["compiled"] for p in progs))
    doubt = {rel for rel in closure if rel not in compiled}
    implicit = {}
    for p in progs:
        for rel, v in p["cc"]["implicit"].items():
            implicit.setdefault(rel, v)

    # Grupos de dependência (mesma regra do PFC-26: pacote próprio ou pasta de units compiladas no .exe).
    groups = {}
    for p in progs:
        for pname, info in p["closure"].items():
            if not info["own"] or in_module(info["dpk"]):
                continue
            g = groups.setdefault(("pkg", pname), {
                "kind": "pkg", "label": posixpath.splitext(posixpath.basename(info["dpk"]))[0],
                "folder": c26.package_folder(info["dpk"]), "dpk": info["dpk"], "users": [], "kept": [],
                "dropped": [], "implicit": [], "contains": info["contains"]})
            g["users"].append(p["nome"])
        for unit, (rel, _) in sorted(p["exe_units"].items()):
            if in_module(rel):
                continue
            d = posixpath.dirname(rel)
            g = groups.setdefault(("exe", d.lower()), {
                "kind": "exe", "label": d, "folder": d, "dpk": None, "users": [], "kept": [], "dropped": [],
                "implicit": [], "units": []})
            if p["nome"] not in g["users"]:
                g["users"].append(p["nome"])
            if (unit, rel) not in g["units"]:
                g["units"].append((unit, rel))
    groups = sorted(groups.values(), key=lambda g: (g["kind"] != "pkg", g["label"].lower()))

    files = {}  # rel -> [dependência, papel, set(usuários)]
    for f in MODULE_FOLDERS:
        nome = next(p["nome"] for p in progs if f in p["module_folders"])
        for rel in module_files[f]:
            files[rel] = [f, "módulo", {nome}]
    users_of = {}  # arquivo do fechamento -> programas que o compilam/alcançam
    for p in progs:
        for rel in p["cc"]["files"]:
            users_of.setdefault(rel, set()).add(p["nome"])

    dpk_edits = {}
    owner = {}
    for g in groups:
        if g["kind"] == "pkg":
            base = posixpath.dirname(g["dpk"])
            for unit, path in g["contains"]:
                rel = c26.resolve(index, base, path) if path else None
                (g["kept"] if rel and rel in closure else g["dropped"]).append((unit, rel or path))
            if g["dropped"]:
                dpk_edits[g["dpk"]] = {u for u, _ in g["kept"]}
                g["emptied"] = not g["kept"]
            files[g["dpk"]] = [g["label"], "pacote (.dpk)", set(g["users"])]
            for extra in (mn.resources(index, g["dpk"]) + file_refs(index, g["dpk"])
                          + [c26.sibling(index, g["dpk"], e) for e in (".dof", ".cfg")]):
                if extra and not in_module(extra):
                    files.setdefault(extra, [g["label"], "recurso do pacote", set(g["users"])])
        else:
            for unit, rel in g["units"]:
                (g["kept"] if rel in closure else g["dropped"]).append((unit, rel))
        for _, rel in g["kept"]:
            if rel and rel.lower().endswith(".pas"):
                owner.setdefault(rel, (g, "unit"))
    folders = sorted(((g["folder"].lower() + "/", g) for g in groups), key=lambda x: x[0])
    complements = []
    for rel in sorted(closure):
        if rel in owner or in_module(rel):
            continue
        unit, src = implicit.get(rel, (posixpath.splitext(posixpath.basename(rel))[0], "?"))
        home = [g for g in groups if unit.lower() in {u for u, _ in g["kept"] + g["dropped"]}]
        home = home or [g for f, g in folders if rel.lower().startswith(f)]
        g = home[-1] if home else None
        if g:
            g["implicit"].append((unit, rel))
        complements.append({"unit": unit, "path": rel, "src": src, "label": g["label"] if g else COMPLEMENT})
        owner[rel] = (g, "unit importada implicitamente (fora do contains/SearchPath)")
    for rel, (g, role) in owner.items():
        lbl = g["label"] if g else COMPLEMENT
        us = users_of.get(rel, set())
        files[rel] = [lbl, role, set(us)]
        for extra in [c26.sibling(index, rel, ".dfm")] + mn.resources(index, rel):
            if extra and not in_module(extra) and rel in doubt and extra not in files:
                doubt.add(extra)  # .dfm/recurso de unit mantida por dúvida (se outro arquivo o citar, sai abaixo)
            if extra and not in_module(extra):
                f = files.setdefault(extra, [lbl, "formulário (.dfm)" if extra.lower().endswith(".dfm")
                                             else "recurso da unit", set()])
                f[2] |= us
    # dependência usada por um programa = algum arquivo dela é usado por ele (o .dpk conta: requires/Packages=)
    users = {}
    for rel, (lbl, _, us) in files.items():
        users.setdefault(lbl, set()).update(us)
    order = [p["nome"] for p in progs]
    for g in groups:
        g["users"] = [n for n in order if n in users.get(g["label"], set())]
    unresolved = [(p["nome"],) + u for p in progs for u in p["cc"]["unresolved"]]
    broken = [(p["nome"],) + b for p in progs for b in p["cc"]["broken"]]
    # recurso marcado como dúvida que também é citado por arquivo alcançado por fonte compilado deixa de ser dúvida
    for rel, (lbl, role, us) in files.items():
        if rel in doubt or in_module(rel):
            continue
        for extra in [c26.sibling(index, rel, ".dfm")] + mn.resources(index, rel) + (
                file_refs(index, rel) if rel.lower().endswith(".dpk") else []):
            doubt.discard(extra)
    return {"progs": progs, "groups": groups, "files": files, "dpk_edits": dpk_edits, "complements": complements,
            "whole_only": whole_only, "doubt": doubt,
            "module_files": module_files, "unresolved": unresolved, "broken": broken,
            "users": {k: [n for n in order if n in v] for k, v in users.items()}}


# ── Escrita da pasta ─────────────────────────────────────────────────────────────────────────────

def trim_note(removed):
    return f" {PFC84_MARK}; {removed} unit(s) não alcançada(s) removida(s) — ver {FOLDER}/{INVENTORY} }}"


def drop_contains(text, removed):
    """PFC-85: pacote sem nenhuma unit alcançada — a cláusula contains inteira vira comentário (uma cláusula contains
    vazia não é sintaxe válida). requires e as diretivas {$R} ficam como no original."""
    m = re.search(r"^[ \t]*contains\b", text, re.I | re.M)
    if not m:
        raise SystemExit("contains não encontrado")
    end = text.index(";", m.end())
    names = [mm.group(1) for raw in text[m.end():end].split(",") if (mm := re.match(r"\s*([\w.]+)", raw))]
    note = (f"{PFC85_MARK}; {removed} unit(s) não alcançada(s) removida(s): {', '.join(names)} — ver "
            f"{FOLDER}/{INVENTORY} }}")
    out = text[:m.start()] + note + text[end + 1:]
    if c26.parse_units_clause(c26.clause(out, "contains")) or c26.clause(out, "requires") != c26.clause(text, "requires"):
        raise SystemExit("contains retirado diverge")
    return out


def build_groups(present):
    """Grupos de build da raiz filtrados: {bpg: (texto, mantidos, removidos)}."""
    out = {}
    for bpg in TOP_BPG:
        raw = (REPO / bpg).read_bytes().decode("cp1252")
        out[bpg] = mn.filter_bpg(raw, present)
    return out


def write_folder(sel):
    dest = REPO / FOLDER
    if dest.exists():
        shutil.rmtree(dest)
    for rel in sorted(sel["files"]):
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / rel, target)
    for dpk, keep in sel["dpk_edits"].items():
        raw = (REPO / dpk).read_bytes().decode("cp1252")
        _, contains = c26.parse_dpk(dpk)
        removed = len(contains) - len(keep)
        out = (mn.trim_contains(raw, keep, removed, note=trim_note(removed)) if keep
               else drop_contains(raw, removed))
        (dest / dpk).write_bytes(out.encode("cp1252"))
    for bpg, (text, _, _) in build_groups({rel.lower() for rel in sel["files"]}).items():
        (dest / bpg).write_bytes(text.encode("cp1252"))


# ── Validação sobre a pasta ──────────────────────────────────────────────────────────────────────

def folder_analysis(root):
    """Refaz o fechamento com a raiz na pasta. Pacotes de terceiros não são copiados (pré-requisito do ambiente
    Delphi 5), mas os seus .dpk participam do fechamento de requires (ex.: ip50_d5 requer CmSql50), então os
    manifestos de terceiros são lidos do repositório (mesma regra do PFC-75)."""
    set_root(REPO)
    third = {n: rel for n, rel in c26.all_dpks(c26.build_path_index()).items() if n not in mn.OWN_PACKAGES}
    orig_all, orig_parse = c26.all_dpks, c26.parse_dpk

    def all_dpks(index):
        found = orig_all(index)
        for n, rel in third.items():
            found.setdefault(n, rel)
        return found

    def parse_dpk(rel):
        if (c26.ROOT / rel).is_file():
            return orig_parse(rel)
        text = (REPO / rel).read_text(encoding="cp1252", errors="replace")
        requires = [n for n, _ in c26.parse_units_clause(c26.clause(text, "requires"))]
        return requires, c26.parse_units_clause(c26.clause(text, "contains"))

    set_root(root)
    c26.all_dpks, c26.parse_dpk = all_dpks, parse_dpk
    try:
        index = c26.build_path_index()
        # pacotes próprios = os compilados pelos grupos de build filtrados da própria pasta
        orig_bg, c26.BUILD_GROUPS = c26.BUILD_GROUPS, TOP_BPG
        try:
            own = c26.parse_build_groups(index)
        finally:
            c26.BUILD_GROUPS = orig_bg
        module_files = {f: sorted(q.relative_to(root).as_posix() for q in (root / f).rglob("*") if q.is_file())
                        for f in MODULE_FOLDERS}
        progs = analyze(index, own, all_dpks(index), module_files)
        problems = []
        for p in progs:
            for name in p["missing"]:
                if name in mn.OWN_PACKAGES:
                    problems.append(f"{p['nome']}: pacote próprio {name} (Packages=/requires) fora da pasta")
            for info in p["closure"].values():
                if not info["own"]:
                    continue
                base = posixpath.dirname(info["dpk"])
                for unit, path in info["contains"]:
                    if not (path and c26.resolve(index, base, path)):
                        problems.append(f"{p['nome']}: {info['dpk']} contains {unit} in '{path}' sem arquivo")
                for path in FILE_RE.findall(c26.read(info["dpk"])):
                    if not c26.resolve(index, base, path):
                        problems.append(f"{p['nome']}: {info['dpk']} {{%File '{path}'}} sem arquivo")
            for src, unit, target, compiled in p["cc"]["unresolved"]:
                if compiled:
                    problems.append(f"{p['nome']}: {src} uses {unit} → {target} (fora da pasta)")
            for item in p["missing_dpr"]:
                problems.append(f"{p['nome']}: .dpr {item} sem arquivo na pasta")
        return progs, problems
    finally:
        c26.all_dpks, c26.parse_dpk = orig_all, orig_parse
        set_root(REPO)


def changed_outside():
    """AC5: arquivos versionados fora da pasta alterados em relação ao HEAD (ferramentas de docs/ são permitidas)."""
    out = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "-z", "--untracked-files=all"],
                         check=True, capture_output=True).stdout.decode("utf-8")
    bad = []
    entries = [e for e in out.split("\0") if e]
    for e in entries:
        path = e[3:]
        if path.startswith((FOLDER + "/", "docs/")):
            continue
        bad.append(e)
    return bad


def validate_folder(sel, progs_n, problems):
    errors = list(problems)
    root = REPO / FOLDER
    top = sorted(p.name for p in root.iterdir() if p.is_dir())
    expected_top = sorted({rel.split("/")[0] for rel in sel["files"]})
    if top != expected_top:
        errors.append(f"pastas na raiz {top} != {expected_top}")
    for f in MODULE_FOLDERS:
        if f not in top:
            errors.append(f"pasta de módulo {f} ausente")
    # AC1: módulos inteiros, byte a byte
    n_mod = 0
    for f in MODULE_FOLDERS:
        src = mn.tracked_files(f + "/")
        n_mod += len(src)
        got = sorted(p.relative_to(root).as_posix() for p in (root / f).rglob("*") if p.is_file())
        if src != got:
            errors.append(f"{f}: arquivos diferentes da origem ({len(src)} × {len(got)})")
        for rel in src:
            if (root / rel).is_file() and (REPO / rel).read_bytes() != (root / rel).read_bytes():
                errors.append(f"{rel}: conteúdo alterado")
    if n_mod != EXPECTED_MODULE_FILES:
        errors.append(f"módulos com {n_mod} arquivos versionados; esperado {EXPECTED_MODULE_FILES}")
    # AC3: só arquivos selecionados (dependências) fora das pastas dos módulos
    allowed = set(sel["files"]) | set(TOP_BPG) | {INVENTORY, CSV_FILE, REPORT}
    for q in root.rglob("*"):
        if q.is_file():
            rel = q.relative_to(root).as_posix()
            if rel not in allowed:
                errors.append(f"{rel}: arquivo que não é módulo nem dependência")
    for rel in sel["files"]:
        if not (root / rel).is_file():
            errors.append(f"{rel}: ausente na pasta")
        elif rel not in sel["dpk_edits"] and (REPO / rel).read_bytes() != (root / rel).read_bytes():
            errors.append(f"{rel}: conteúdo alterado")
    for f in OTHER_MODULES:
        for q in (root / f).rglob("*.dpr") if (root / f).is_dir() else []:
            errors.append(f"programa de outro módulo na pasta: {q.relative_to(root).as_posix()}")
    keep_dpr = {p[3].lower() for p in PROGRAMS}
    for q in root.rglob("*.dpr"):
        rel = q.relative_to(root).as_posix()
        if rel.lower() not in keep_dpr and not in_module(rel):
            errors.append(f"programa (.dpr) fora do escopo na pasta: {rel}")
    for bpg in TOP_BPG:
        if not (root / bpg).is_file():
            errors.append(f"grupo de build {bpg} ausente")
    # AC2: mesmo fechamento dentro da pasta
    for po, pn in zip(sel["progs"], progs_n):
        if set(po["closure"]) != set(pn["closure"]):
            errors.append(f"{po['nome']}: fechamento de pacotes diferente: "
                          f"{sorted(set(po['closure']) ^ set(pn['closure']))}")
        eo = {u: r for u, (r, _) in po["exe_units"].items()}
        en = {u: r for u, (r, _) in pn["exe_units"].items()}
        if eo != en:
            errors.append(f"{po['nome']}: units do .exe diferentes: {sorted(set(eo.items()) ^ set(en.items()))}")
        if po["cc"]["files"] != pn["cc"]["files"]:
            diff = sorted(po["cc"]["files"] ^ pn["cc"]["files"])
            errors.append(f"{po['nome']}: fechamento de compilação diferente do repositório: {diff[:10]}")
        if po["cc"]["compiled"] != pn["cc"]["compiled"]:
            errors.append(f"{po['nome']}: units compiladas diferentes do repositório")
        if sorted(set(po["cc"]["unresolved"])) != sorted(set(pn["cc"]["unresolved"])):
            errors.append(f"{po['nome']}: referências sem arquivo diferentes do repositório")
        if po["cc"]["broken"] != pn["cc"]["broken"]:
            errors.append(f"{po['nome']}: caminhos do .dpr diferentes do repositório")
    # AC5
    if not (root / REPORT).is_file():
        errors.append(f"relatório da revisão {REPORT} ausente")
    for e in changed_outside():
        errors.append(f"arquivo fora de '{FOLDER}' e de docs/ alterado: {e}")
    return errors


# ── Contagem e inventário (AC4) ──────────────────────────────────────────────────────────────────

def fmt(n):
    return c18.fmt(n)


def count_files(sel, root):
    """Linhas por arquivo, contadas sobre a pasta. Módulos: regras PFC-18 (contagem_delphi5.count_module, que exclui
    DFM binário, cópias/backups e duplicatas). Dependências: regras PFC-18 arquivo a arquivo (count_file).
    Retorna {rel: (total, código, motivo_exclusão)}; arquivos não-fonte ficam com motivo "não é fonte Delphi"."""
    set_root(root)
    try:
        out = {}
        for p in PROGRAMS:
            r = c18.count_module(p[0], {"nome": p[1], "dirs": p[2]})
            for f in r["files"]:
                out[f["path"]] = (f["total"], f["code"], "")
            for rel, reason in r["excluded"]:
                out[rel] = (0, 0, reason)
        for rel in sel["files"]:
            if rel in out:
                continue
            if not (root / rel).is_file():
                out[rel] = (0, 0, "ausente na pasta")
                continue
            if posixpath.splitext(rel)[1].lower() not in c18.EXTS:
                out[rel] = (0, 0, "não é fonte Delphi (.pas/.dfm/.dpr/.dpk)")
                continue
            rec, reason = c26.count_file(rel)
            out[rel] = (rec["total"], rec["code"], "") if rec else (0, 0, reason)
        for rel in sel["files"]:
            if rel not in out:
                out[rel] = (0, 0, "não é fonte Delphi (.pas/.dfm/.dpr/.dpk)")
        return out
    finally:
        set_root(REPO)


def agg(rels, counts):
    t = c = n = 0
    for rel in rels:
        tot, code, reason = counts[rel]
        if not reason:
            t, c, n = t + tot, c + code, n + 1
    return {"files": len(rels), "n": n, "total": t, "code": c}


def render_inventory(sel, counts, bpgs):
    by_label = {}
    for rel, (lbl, _, _) in sel["files"].items():
        by_label.setdefault(lbl, []).append(rel)
    progs = sel["progs"]
    L = []
    a = L.append
    a(f"# {FOLDER} — inventário (PFC-84, revisado no PFC-85)")
    a("")
    a(f"> PFC-84 / PFC-85 · Gerado por `{SCRIPT} --write` — não editar manualmente.")
    a(f"> Relatório da revisão PFC-85 (remoções, reduções, dúvidas, pré-requisitos, validações): `{REPORT}`.")
    a(f"> Conferência: `python3 -B {SCRIPT} --check`.")
    a("> Modelo: pasta \"Migração NEXUS\" (PFC-75, `docs/tools/migracao_nexus.py`); fechamento de dependências do PFC-26")
    a("> (`docs/tools/contagem_docs1.py`); regras de contagem de linhas do PFC-18 (`docs/tools/contagem_delphi5.py`).")
    a("")
    a("Esta pasta isola os dois módulos que serão migrados — **Contabilidade** (`CONTAB/`) e **Empréstimo** (`EMPRESTIMO/` +")
    a("`EMPRESTIMOBPL/`) — e as dependências necessárias para compilá-los e executá-los. O restante do sistema CM")
    a("Contabilidade fica fora. A raiz desta pasta faz o papel de `C:\\ProjetosCM5\\` (raiz dos `SearchPath` dos `.dof`) e")
    a("cada arquivo mantém o caminho que tem na raiz do repositório, por isso os caminhos relativos dos `.dpr`/`.dpk`")
    a("(`in '..\\..\\Cm\\...'`) e os grupos de build continuam válidos.")
    a("")
    a("## 1. Módulos (copiados inteiros)")
    a("")
    a("| Módulo | Pastas | Programa (`.dpr`) | Arquivos copiados | Fontes contados | Linhas totais | Linhas de código |")
    a("|---|---|---|---:|---:|---:|---:|")
    mt = {"files": 0, "n": 0, "total": 0, "code": 0}
    for p in PROGRAMS:
        rels = [r for f in p[2] for r in by_label.get(f, [])]
        t = agg(rels, counts)
        for k in mt:
            mt[k] += t[k]
        a(f"| {p[1]} | {', '.join(f'`{f}/`' for f in p[2])} | `{p[3]}` | {fmt(t['files'])} | {fmt(t['n'])} | "
          f"{fmt(t['total'])} | {fmt(t['code'])} |")
    a(f"| **Total** | | | **{fmt(mt['files'])}** | **{fmt(mt['n'])}** | **{fmt(mt['total'])}** | **{fmt(mt['code'])}** |")
    a("")
    a("Por pasta:")
    a("")
    a("| Pasta | Arquivos copiados | Fontes contados | Linhas totais | Linhas de código |")
    a("|---|---:|---:|---:|---:|")
    for f in MODULE_FOLDERS:
        t = agg(by_label.get(f, []), counts)
        a(f"| `{f}/` | {fmt(t['files'])} | {fmt(t['n'])} | {fmt(t['total'])} | {fmt(t['code'])} |")
    a("")
    a("Cada pasta de módulo é cópia integral dos arquivos versionados (`Fontes`, `CtrlObjects`, `DbObjects`, `FontesMT`,")
    a("`Reports`, `.dpr`, `.dof`, `.cfg`, `.res`, `.bpg`, planilhas ...), byte a byte. Os pacotes próprios do Empréstimo")
    a("(`CMObjetosEP50`, `CMIntegraEP50`, `CMExecEP50`) ficam em `EMPRESTIMOBPL/` e vêm junto com o módulo; a")
    a("Contabilidade não tem pasta de pacote própria (os objetos contábeis estão no pacote `CMContabObj50`, seção 2).")
    a("Fontes contados = `.pas`/`.dfm`/`.dpr`/`.dpk` texto, sem cópias/backups e duplicatas (regras PFC-18).")
    a("")
    a("### 1.1 Pastas na raiz")
    a("")
    a("Só três pastas são módulos. As demais existem apenas para manter o caminho original dos arquivos das dependências")
    a("(os `.dpk`/`.dpr` os citam por caminho relativo) e contêm somente esses arquivos — nenhuma é um módulo completo")
    a("(por exemplo, `FOLHA/` só tem o pacote `CMFBCOMUM50` e as units de 2ª via de contracheque que o `emprestimo.dpr`")
    a("compila; o programa `Folha.dpr` e o resto do módulo não estão aqui).")
    a("")
    a("| Pasta | Papel | Arquivos | Dependências |")
    a("|---|---|---:|---|")
    tops = {}
    for rel, (lbl, _, _) in sel["files"].items():
        t = tops.setdefault(rel.split("/")[0], [0, set()])
        t[0] += 1
        t[1].add(lbl)
    for bpg in TOP_BPG:
        tops.setdefault(bpg, [1, set()])
    for top in sorted(tops, key=lambda x: (x not in MODULE_FOLDERS, x in TOP_BPG, x.lower())):
        n, lbls = tops[top]
        if top in MODULE_FOLDERS:
            a(f"| `{top}/` | **módulo** | {fmt(n)} | — |")
        elif top in TOP_BPG:
            a(f"| `{top}` | grupo de build filtrado (seção 5) | 1 | — |")
        else:
            a(f"| `{top}/` | dependência | {fmt(n)} | {', '.join(f'`{x}`' for x in sorted(lbls, key=str.lower))} |")
    a("")
    groups = sel["groups"]
    has_comp = COMPLEMENT in by_label
    a(f"## 2. Dependências incluídas ({len(groups)}{' + complemento' if has_comp else ''})")
    a("")
    a("* **Tipo** — `pacote`: pacote de runtime próprio (`Packages=` do `.dof` e `requires` recursivo); `executável`: units")
    a("  compiladas dentro do `.exe` com caminho explícito no `.dpr` (`X in '..\\..\\PASTA\\...'`).")
    a("* **Usado por** — programa(s) que exigem a dependência (pacote no fechamento de `Packages=`/`requires`, ou unit")
    a("  alcançada pelo fechamento de compilação).")
    a("* **Units copiadas** — units do `contains` (ou do `.exe`) alcançadas pelo fechamento de compilação dos dois programas;")
    a("  **implícitas** — units fora do `contains` importadas por estarem no `uses` de uma unit copiada;")
    a("  **removidas** — units do `contains` que nenhum dos dois programas alcança (não copiadas). Desde o PFC-85 não há")
    a("  regra de pacote inteiro: um pacote requerido sem nenhuma unit alcançada fica só com o `.dpk` e os arquivos que ele")
    a("  cita (seção 5).")
    a("* **Linhas** — arquivos `.pas`/`.dfm`/`.dpk` copiados, inteiros (regras de contagem do PFC-18).")
    a("")
    a("| # | Dependência | Tipo | Pasta | Usado por | Units copiadas | Implícitas | Removidas | Arquivos copiados | Fontes contados | Linhas totais | Linhas de código |")
    a("|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|")
    tot = dict.fromkeys(("kept", "imp", "dropped", "files", "n", "total", "code"), 0)
    rows = [(g["label"], g) for g in groups] + ([(COMPLEMENT, None)] if has_comp else [])
    for i, (lbl, g) in enumerate(rows, 1):
        t = agg(by_label.get(lbl, []), counts)
        vals = {"kept": len(g["kept"]) if g else 0, "imp": len(g["implicit"]) if g else len(by_label[lbl]),
                "dropped": len(g["dropped"]) if g else 0, **{k: t[k] for k in ("files", "n", "total", "code")}}
        for k, v in vals.items():
            tot[k] += v
        kind = ("pacote" if g["kind"] == "pkg" else "executável") if g else "complemento"
        folder = f"`{g['folder']}/`" if g else "—"
        a(f"| {i} | `{lbl}` | {kind} | {folder} | {', '.join(sel['users'].get(lbl, []))} | {fmt(vals['kept'])} | "
          f"{fmt(vals['imp'])} | {fmt(vals['dropped'])} | {fmt(vals['files'])} | {fmt(vals['n'])} | "
          f"{fmt(vals['total'])} | {fmt(vals['code'])} |")
    a(f"| | **Total** | | | | **{fmt(tot['kept'])}** | **{fmt(tot['imp'])}** | **{fmt(tot['dropped'])}** | "
      f"**{fmt(tot['files'])}** | **{fmt(tot['n'])}** | **{fmt(tot['total'])}** | **{fmt(tot['code'])}** |")
    a("")
    a("### 2.1 Dependências por módulo")
    a("")
    a("| Módulo | Dependências | Só deste módulo | Compartilhadas com o outro | Arquivos usados | Linhas totais usadas | Linhas de código usadas |")
    a("|---|---:|---:|---:|---:|---:|---:|")
    for p in progs:
        mine = [lbl for lbl, _ in rows if p["nome"] in sel["users"].get(lbl, [])]
        only = [lbl for lbl in mine if len(sel["users"].get(lbl, [])) == 1]
        rels = [rel for rel, (lbl, _, us) in sel["files"].items() if lbl not in MODULE_FOLDERS and p["nome"] in us]
        t = agg(rels, counts)
        a(f"| {p['nome']} | {fmt(len(mine))} | {fmt(len(only))} | {fmt(len(mine) - len(only))} | {fmt(t['files'])} | "
          f"{fmt(t['total'])} | {fmt(t['code'])} |")
    a("")
    a("Arquivos usados = arquivos de dependência que o programa compila ou carrega (coluna `usado_por` do CSV); um arquivo")
    a("compartilhado entra nas duas linhas.")
    a("")
    a("## 3. Totais")
    a("")
    allr = list(sel["files"])
    deps_r = [r for r, (lbl, _, _) in sel["files"].items() if lbl not in MODULE_FOLDERS]
    ta, td = agg(allr, counts), agg(deps_r, counts)
    a("| Recorte | Arquivos | Fontes contados | Linhas totais | Linhas de código |")
    a("|---|---:|---:|---:|---:|")
    a(f"| Módulos (CONTAB + EMPRESTIMO + EMPRESTIMOBPL) | {fmt(mt['files'])} | {fmt(mt['n'])} | {fmt(mt['total'])} | {fmt(mt['code'])} |")
    a(f"| Dependências | {fmt(td['files'])} | {fmt(td['n'])} | {fmt(td['total'])} | {fmt(td['code'])} |")
    a(f"| **Total da pasta** (sem este inventário e os `.bpg`) | **{fmt(ta['files'])}** | **{fmt(ta['n'])}** | "
      f"**{fmt(ta['total'])}** | **{fmt(ta['code'])}** |")
    a("")
    a(f"Fisicamente, {fmt(tot['dropped'])} units de pacotes de dependência não alcançadas por nenhum dos dois programas não")
    a("foram copiadas. Uma unit alcançada entra inteira, porque cortar rotinas dentro de um `.pas` quebraria a compilação.")
    a("")
    a("## 4. Units importadas implicitamente")
    a("")
    a("Units usadas por fontes compilados que não estão no `contains` de nenhum pacote do fechamento nem no `SearchPath`")
    a("do `.dof` (no ambiente original o Delphi as acha pelo Library Path ou as importa implicitamente). Foram copiadas")
    a("para que nenhum `uses` compilado aponte para fora desta pasta.")
    a("")
    a("| Unit | Arquivo | Dependência | Usada por |")
    a("|---|---|---|---|")
    for c in sel["complements"]:
        a(f"| `{c['unit']}` | `{c['path']}` | `{c['label']}` | `{c['src']}` |")
    if not sel["complements"]:
        a("| — | — | — | — |")
    a("")
    a("### 4.1 Units mantidas por dúvida (PFC-85)")
    a("")
    a("Units de dependência alcançadas **só** por fontes das pastas dos módulos que o `.dpr` não compila (sobras/versões")
    a("antigas, que também entram inteiras por fazerem parte do módulo). Não são necessárias para compilar `Contab.exe` e")
    a("`Emprestimo.exe`, mas foram mantidas porque esses fontes são parte do módulo e podem voltar a ser usados — questão")
    a(f"em aberto registrada em `{REPORT}` (coluna `observacao` do CSV).")
    a("")
    a("| Arquivo | Dependência |")
    a("|---|---|")
    doubt_units = sorted((r for r in sel["doubt"] if r.lower().endswith(".pas")), key=str.lower)
    for rel in doubt_units:
        a(f"| `{rel}` | `{sel['files'][rel][0]}` |")
    if not doubt_units:
        a("| — | — |")
    a("")
    a("## 5. Alterações em relação aos originais")
    a("")
    a("Todos os arquivos são cópias byte a byte, exceto:")
    a("")
    for g in groups:
        if g["dpk"] in sel["dpk_edits"] and g.get("emptied"):
            a(f"* `{g['dpk']}` — cláusula `contains` retirada: nenhuma das {len(g['dropped'])} units é alcançada "
              "(comentário PFC-85 no arquivo; `requires` e `{$R}` inalterados, porque o pacote continua em "
              "`Packages=`/`requires`) (PFC-85).")
        elif g["dpk"] in sel["dpk_edits"]:
            a(f"* `{g['dpk']}` — `contains` reduzido a {len(g['kept'])} de {len(g['kept']) + len(g['dropped'])} units "
              "(comentário PFC-84 no arquivo; `requires` inalterado).")
    for bpg, (_, keep, removed) in bpgs.items():
        a(f"* `{bpg}` — {len(keep)} projeto(s) mantido(s) ({', '.join(f'`{k}`' for k in keep)}); "
          f"{len(removed)} retirado(s) por não ter(em) fonte na pasta.")
    a("")
    a(f"Units removidas por pacote e todos os arquivos copiados (origem, dependência, papel, usado por, linhas): `{CSV_FILE}`.")
    a("")
    a("## 6. Observações herdadas do original (não alteradas)")
    a("")
    broken = sorted({(b[1], b[2], b[3], b[4]) for b in sel["broken"]})
    if broken:
        a(f"* {len(broken)} item(ns) `X in 'caminho'` dos `.dpr` apontam para arquivos que não existem já no repositório")
        a("  original; a unit é fornecida pelo pacote de runtime indicado e está na pasta:")
        a("")
        a("| Programa | Unit | Caminho no `.dpr` (inexistente) | Arquivo usado (pacote) |")
        a("|---|---|---|---|")
        for src, unit, path, rel in broken:
            a(f"| `{src}` | `{unit}` | `{path}` | `{rel}` |")
        a("")
    else:
        a("* Todos os itens `X in 'caminho'` dos dois `.dpr` apontam para arquivos existentes (e copiados).")
    stray = sorted({(u[1], u[2], u[3]) for u in sel["unresolved"] if not u[-1]})
    if stray:
        a("* Fontes das pastas dos módulos que **não são compilados** pelo `.dpr` (sobras/versões antigas) e citam units de")
        a("  outros módulos. As units citadas não foram copiadas, porque não fazem parte da compilação:")
        a("")
        for src, unit, target in stray:
            a(f"  * `{src}` → `{unit}` (`{target}`)")
        a("")
    a("## 7. Fora da pasta")
    a("")
    a("* Todos os demais módulos e pacotes do sistema (ex.: `FOLHA` (exceto os arquivos citados na seção 1.1), `CPAGAR`,")
    a("  `CRECEBER`, `ORCAMENTO`, `CFINAN`, `INVESTIMENTOS`, `BENEFICIOPREV`, `CONTRIBUICAOPREV` ...) e os demais grupos de")
    a("  build (`Contábeis.bpg`, `Previdenciario.bpg`, `CapCar.bpg` ...).")
    a("* A aplicação web `FUNCEF.WebEmprestimo` (.NET Framework 4.8, contada no PFC-20) e qualquer outro código .NET:")
    a("  \"módulo EMPRESTIMO\" são só as pastas Delphi `EMPRESTIMO/` e `EMPRESTIMOBPL/` (escopo confirmado no PFC-85).")
    a("* VCL/RTL da Borland e componentes de terceiros (Developer Express, InfoPower, ReportBuilder, QuickReport, TeeChart,")
    a("  Indy, Multilizer, Toolbar97, Halcyon, 1stClass ...): pré-requisitos do ambiente Delphi 5, não código a migrar")
    a("  (mesmo recorte do PFC-26/PFC-75). Continuam citados em `Packages=`/`requires`.")
    a("* A pasta \"Migração NEXUS\" (PFC-75) não foi alterada; pacotes comuns (ex.: `CMContabObj50`) foram copiados de novo")
    a("  a partir do repositório.")
    a("")
    a("## 8. Limitações")
    a("")
    a("* A alcançabilidade é estática (cláusulas `uses`). Uma unit removida de um pacote cujo `initialization` registrasse")
    a("  classes usadas só por nome (`FindClass`/`GetClass`) não seria vista.")
    a("* Dependências entram só com as units alcançadas pelos dois módulos; os módulos CONTAB e EMPRESTIMO entram")
    a("  inteiros. Diferente do PFC-75/PFC-84, um pacote requerido sem unit alcançada não é copiado inteiro (PFC-85).")
    a("* Não há ambiente Delphi 5 nesta validação: compilação e execução não foram testadas (só análise estática).")
    a("")
    a("## 9. Como reproduzir")
    a("")
    a("```bash")
    a(f"python3 -B {SCRIPT} --write   # recria esta pasta e valida")
    a(f"python3 -B {SCRIPT} --check   # valida integridade, dependências e este inventário")
    a("```")
    a("")
    return "\n".join(L)


def render_csv(sel, counts):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["situacao", "arquivo", "dependencia", "papel", "usado_por", "linhas_totais", "linhas_codigo",
                "observacao"])
    for rel in sorted(sel["files"], key=str.lower):
        lbl, role, us = sel["files"][rel]
        if rel in sel["dpk_edits"]:
            role += " — contains reduzido (PFC-84)"
        tot, code, reason = counts[rel]
        if rel in sel["dpk_edits"] and not sel["dpk_edits"][rel]:
            role = role.replace("contains reduzido (PFC-84)", "contains retirado: nenhuma unit alcançada (PFC-85)")
        tot, code, reason = counts[rel]
        users = [p["nome"] for p in sel["progs"] if p["nome"] in us]
        obs = "; ".join(x for x in (reason, PFC85_DOUBT if rel in sel["doubt"] else "") if x)
        w.writerow(["copiado", rel, lbl, role, "/".join(users), "" if reason else tot, "" if reason else code, obs])
    for g in sel["groups"]:
        for unit, rel in g["dropped"]:
            w.writerow(["removido (unit não alcançável)", rel, g["label"], "unit", "", "", "",
                        PFC85_WHOLE if rel in sel["whole_only"] else ""])
    return buf.getvalue()


# ── main ─────────────────────────────────────────────────────────────────────────────────────────

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    set_root(REPO)
    idx = c26.build_path_index()
    mn.OWN_PACKAGES = c26.parse_build_groups(idx)
    mn.OWN_NAMES = mn.own_unit_names(idx, mn.OWN_PACKAGES)
    sel = select()
    print(f"arquivos selecionados: {len(sel['files'])}; dependências: {len(sel['groups'])}; "
          f".dpk com contains reduzido: {len(sel['dpk_edits'])}")
    for g in sel["groups"]:
        print(f"  {g['label']:<36} {'/'.join(g['users']):<26} copiadas={len(g['kept']):>4} "
              f"implícitas={len(g['implicit']):>3} removidas={len(g['dropped']):>4}")
    if not (args.write or args.check):
        return 0
    root = REPO / FOLDER
    if args.write:
        write_folder(sel)
    elif not root.is_dir():
        print(f"pasta {FOLDER} ausente; rode --write")
        return 1
    bpgs = build_groups({rel.lower() for rel in sel["files"]})
    progs_n, problems = folder_analysis(root)
    counts = count_files(sel, root)
    outputs = {INVENTORY: render_inventory(sel, counts, bpgs), CSV_FILE: render_csv(sel, counts)}
    errors = []
    for name, content in outputs.items():
        path = root / name
        if args.write:
            path.write_text(content, encoding="utf-8")
            print(f"escrito: {FOLDER}/{name}")
        elif not path.is_file() or path.read_text(encoding="utf-8") != content:
            errors.append(f"{FOLDER}/{name} desatualizado ou diferente do conteúdo da pasta")
    for bpg, (text, _, _) in bpgs.items():
        if (root / bpg).is_file() and (root / bpg).read_bytes() != text.encode("cp1252"):
            errors.append(f"{FOLDER}/{bpg} diferente do grupo de build filtrado")
    for dpk, keep in sel["dpk_edits"].items():
        got = {u for u, _ in c26.parse_units_clause(c26.clause(
            (root / dpk).read_text(encoding="cp1252", errors="replace"), "contains"))} if (root / dpk).is_file() else set()
        if got != keep:
            errors.append(f"{FOLDER}/{dpk}: contains diferente das units copiadas")
    errors = list(dict.fromkeys(validate_folder(sel, progs_n, problems) + errors))
    if errors:
        print("ERROS DE VALIDAÇÃO:\n  " + "\n  ".join(errors))
        return 1
    n_mod = sum(len(v) for v in sel["module_files"].values())
    print(f"Validação OK: {n_mod} arquivos dos 3 módulos íntegros; {len(sel['groups'])} dependências; 0 referências "
          "próprias (uses/requires/contains/in 'caminho'/{%File}) fora da pasta; inventário confere com o conteúdo da "
          "pasta.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
