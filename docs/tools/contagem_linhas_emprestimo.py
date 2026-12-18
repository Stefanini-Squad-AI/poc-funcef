#!/usr/bin/env python3
"""PFC-93 — Quantidade de linhas do módulo EMPRESTIMO e das suas dependências (sem duplicidade).

Uso (a partir da raiz do repositório):
    python3 -B docs/tools/contagem_linhas_emprestimo.py            # imprime o resumo da contagem
    python3 -B docs/tools/contagem_linhas_emprestimo.py --write    # (re)gera a página e o CSV por arquivo
    python3 -B docs/tools/contagem_linhas_emprestimo.py --check    # recontagem independente: página e CSV idênticos

Saídas:
    docs1/recontagem-emprestimo-contab/quantidade-linhas-emprestimo.html          página de detalhes
    docs1/recontagem-emprestimo-contab/quantidade-linhas-emprestimo-arquivos.csv  uma linha por arquivo contado
    docs1/recontagem-emprestimo-contab/index.html                                 item "Quantidade de linhas — Emprestimo"

É a mesma contagem de docs/tools/contagem_linhas_contab.py (PFC-92) — mesmo percurso de dependências, mesma resolução
de nomes, mesmas regras de classificação de linhas (PFC-81) e mesma página —, aplicada a outro ponto de entrada:

    programa   EMPRESTIMO/Fontes/emprestimo.dpr   (emprestimo.exe em 3-Sistemas.bpg)
    pacotes    linha Packages= de EMPRESTIMO/Fontes/emprestimo.dof (UsePackages=1) e o requires de cada pacote;
               entre eles os pacotes próprios do módulo, em EMPRESTIMOBPL: CMObjetosEP50, CMIntegraEP50, CMExecEP50.

Escopo de leitura da contagem: SÓ a pasta "Módulos Contab-Emprestimo" (ver o cabeçalho de contagem_linhas_contab.py;
a única exceção é a coluna "Linhas totais módulo" e a conferência do PFC-94, que leem as pastas completas). Nenhum
número da contagem do CONTAB, da Migração NEXUS ou de documentos de inventário é reaproveitado: tudo é recontado a
partir dos arquivos. O percurso do CONTAB é refeito aqui apenas para informar quantos arquivos as duas contagens têm
em comum (seção "Arquivos em comum com a contagem do CONTAB"), para que os dois totais não sejam somados.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contagem_linhas_contab as base  # noqa: E402

fmt = base.fmt
OWN = ("EMPRESTIMO", "EMPRESTIMOBPL")


def searchpath_note():
    """O que cada entrada do SearchPath de emprestimo.dof representa dentro da pasta permitida (só nomes)."""
    files, _ = base.scan()
    dirs = {}
    for p in files:
        d = p.parent.relative_to(base.FOLDER).as_posix().lower()
        dirs.setdefault(d, 0)
        if p.suffix.lower() in base.SOURCE_EXT:
            dirs[d] += 1
    known = set()
    for d in dirs:
        parts = d.split("/")
        known.update("/".join(parts[:i]) for i in range(1, len(parts) + 1))
    dof = base.FOLDER / "EMPRESTIMO" / "Fontes" / "emprestimo.dof"
    out = []
    for ln in base.nx.read_text(dof).splitlines():
        if not ln.lower().startswith("searchpath="):
            continue
        for entry in ln.split("=", 1)[1].split(";"):
            entry = entry.strip()
            low = entry.replace("\\", "/").lower()
            prefix = "c:/projetoscm5/"
            if not entry:
                continue
            if not low.startswith(prefix):
                out.append(f"<code>{base.html.escape(entry)}</code> aponta para fora da pasta")
                continue
            d = low[len(prefix):].strip("/")
            if d not in known:
                out.append(f"<code>{base.html.escape(entry)}</code> não existe na pasta (pacotes compilados)")
            else:
                n = dirs.get(d, 0)
                out.append(f"<code>{base.html.escape(entry)}</code> existe na pasta e tem {n} fonte(s) Delphi "
                           "diretamente nela" + (" (os fontes ficam na subpasta <code>Fontes</code>, que é a pasta do "
                                                 "programa)" if n == 0 else ""))
    return ("— " + "; ".join(out) + ". Nenhum caminho de fora da pasta foi consultado, e o <code>SearchPath</code> "
            "não acrescentou nem decidiu nenhuma dependência.")


def shared_section(contab_counted):
    def section(r):
        counted = {base.rel(p): c for p, c in r["counted"].items()}
        # Conferências próprias do PFC-93 (AC3)
        in_contab_folder = [x for x in counted if x.split("/", 1)[0] == "CONTAB"]
        assert not in_contab_folder, in_contab_folder
        assert all(p in r["a"].link for p in r["counted"])
        both, only = base.zero(), base.zero()
        by_folder = {}
        for x, c in counted.items():
            if x in contab_counted:
                assert contab_counted[x] == c, x
                base.add(both, c)
                base.add(by_folder.setdefault(base.top_folder(x), base.zero()), c)
            else:
                base.add(only, c)
        t = r["total"]
        assert both["files"] + only["files"] == t["files"] and both["total"] + only["total"] == t["total"]
        only_contab = [x for x in contab_counted if x not in counted]
        oc_folder = sum(1 for x in only_contab if x.split("/", 1)[0] == "CONTAB")
        cells = lambda v, b=False: "".join(  # noqa: E731
            f"<td>{'<strong>' if b else ''}{fmt(v[k])}{'</strong>' if b else ''}</td>"
            for k in ("files",) + base.KEYS)
        out = ['<section id="comum-contab"><div class="section-title">🔀 Arquivos em comum com a contagem do CONTAB'
               '</div>\n<p class="desc">O EMPRESTIMO e o CONTAB usam as mesmas bibliotecas da casa (<code>CM</code>, '
               '<code>CMBACK</code> etc.). Os arquivos abaixo estão nesta contagem <strong>e</strong> na página '
               '<a href="quantidade-linhas-contab.html">Quantidade de linhas — Contab</a>, cada um com vínculo próprio '
               'com o EMPRESTIMO (coluna <code>evidencia</code> da lista por arquivo). Por isso os totais das duas '
               'páginas <strong>não devem ser somados</strong>: a soma contaria estes arquivos duas vezes.</p>\n'
               '<div class="table-wrap"><table><thead><tr><th>Parcela desta contagem</th><th>Arquivos</th>'
               '<th>Linhas totais</th><th>Brancos</th><th>Comentários</th><th>Linhas de código</th></tr></thead><tbody>\n',
               f'<tr><td>Só nesta contagem (não estão na contagem do CONTAB)</td>{cells(only)}</tr>\n']
        for folder in sorted(by_folder):
            out.append(f'<tr><td>Em comum com a contagem do CONTAB — <code>{base.html.escape(folder)}</code></td>'
                       f'{cells(by_folder[folder])}</tr>\n')
        out.append(f'<tr><td><strong>Subtotal em comum com a contagem do CONTAB</strong></td>{cells(both, True)}</tr>\n'
                   f'<tr><td><strong>Total EMPRESTIMO + dependências</strong></td>{cells(t, True)}</tr>\n'
                   '</tbody></table></div>\n'
                   '<p class="desc">Arquivos da pasta <code>CONTAB</code> nesta contagem: <strong>0</strong>. '
                   f'A contagem do CONTAB tem {fmt(len(only_contab))} arquivos que não estão nesta: '
                   f'{fmt(oc_folder)} da pasta <code>CONTAB</code> e {fmt(len(only_contab) - oc_folder)} de pastas de '
                   'dependências; nenhum deles entrou aqui. A '
                   'comparação foi feita refazendo o percurso do CONTAB sobre os mesmos arquivos, e não lendo os '
                   'números da outra página.</p>\n</section>\n\n')
        return "".join(out)
    return section


def main():
    contab = base.compute()   # percurso do CONTAB (PFC-92), só para a seção de arquivos em comum
    contab_counted = {base.rel(p): c for p, c in contab["counted"].items()}
    base.setup(
        MODULE="EMPRESTIMO", ENTRY="EMPRESTIMO/Fontes/emprestimo.dpr", DOF="EMPRESTIMO/Fontes/emprestimo.dof",
        NAME="Emprestimo", CARD="PFC-93", TOOL="contagem_linhas_emprestimo.py", PROG="emprestimo.dpr",
        DOFN="emprestimo.dof", EXE="emprestimo.exe", OTHER="o CONTAB",
        GROUPING=False,   # o quadro de distribuição por grupo (PFC-99) é só do CONTAB
        PAGE=base.OUT_DIR / "quantidade-linhas-emprestimo.html",
        CSV_FILE=base.OUT_DIR / "quantidade-linhas-emprestimo-arquivos.csv",
        HEADER_DESC=("Linhas de código-fonte do módulo <code>EMPRESTIMO</code> (Empréstimo, programa "
                     "<code>emprestimo.dpr</code> e pacotes próprios de <code>EMPRESTIMOBPL</code>) e das suas "
                     "dependências diretas e transitivas encontradas na pasta <code>Módulos Contab-Emprestimo</code>, "
                     "cada arquivo contado uma única vez."),
        NAV="""  <a href="index.html">⬅ Recontagem Emprestimo/Contab</a>
  <a href="recontagem-emprestimo-contab.html">📊 Consolidado</a>
  <a href="../pontos-de-funcao/recontagem-emprestimo.html">💰 EMPRÉSTIMO</a>
  <a href="quantidade-linhas-contab.html">🧮 Quantidade de linhas — Contab</a>
  <a href="../pontos-de-funcao/metodologia.html">📜 Metodologia da contagem</a>
  <a href="../index.html">⬅ Voltar ao Blueprint</a>""",
        SFP_REF="a recontagem SFP do EMPRÉSTIMO (PFC-89)",
        MODULE_ROWS=[("EMPRESTIMO", "Módulo <code>EMPRESTIMO</code> (programa)"),
                     ("EMPRESTIMOBPL", "Módulo <code>EMPRESTIMOBPL</code> (pacotes próprios: Objetos, Integra, "
                                       "Interface)")],
        MODULE_RULE=("<strong>Módulo:</strong> as pastas <code>EMPRESTIMO</code> (programa) e <code>EMPRESTIMOBPL"
                     "</code> (pacotes próprios <code>CMObjetosEP50</code>, <code>CMIntegraEP50</code> e "
                     "<code>CMExecEP50</code>). <strong>Dependências:</strong> as outras pastas de primeiro nível, só "
                     "nos arquivos alcançados."),
        SEARCHPATH_NOTE=searchpath_note(),
        INDEX_DESC=("Linhas totais, brancos, comentários e código do módulo EMPRESTIMO e das dependências alcançadas a "
                    "partir de <code>emprestimo.dpr</code> na pasta Módulos Contab-Emprestimo, cada arquivo contado "
                    "uma única vez (PFC-93)."),
        EXTRA_SECTION=shared_section(contab_counted),
        EXTRA_CRITERIA=(
            "<li><strong>Pontos de entrada.</strong> O programa <code>emprestimo.dpr</code> é o único ponto de "
            "partida. Os pacotes próprios (<code>CMObjetosEP50</code>, <code>CMIntegraEP50</code>, "
            "<code>CMExecEP50</code>) não foram tomados como do módulo pelo nome nem pela pasta: entram porque estão "
            "na linha <code>Packages=</code> de <code>emprestimo.dof</code> (e em <code>Emprestimo.bpg</code>).</li>\n"
            "<li><strong>Pastas do módulo.</strong> <code>EMPRESTIMO</code> e <code>EMPRESTIMOBPL</code> aparecem como "
            "“módulo” na tabela por pasta, mas só com os arquivos alcançados; fontes dessas pastas sem referência a "
            "partir do programa ou dos seus pacotes ficaram fora.</li>\n"
            "<li><strong>Dependências compartilhadas com o CONTAB.</strong> Entram quando alcançadas a partir do "
            "EMPRESTIMO, ainda que o CONTAB também as use (inclusive <code>CMCONTABOBJ50</code>, exigido por "
            "<code>requires</code> de pacote do programa); nenhum arquivo da pasta <code>CONTAB</code> foi alcançado."
            "</li>\n"),
    )
    return base.main(__doc__)


if __name__ == "__main__":
    sys.exit(main())
