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

PFC-100 — distribuição por grupo: o mesmo quadro A–J do CONTAB (PFC-99), com as mesmas regras 1 a 3 (arquivos de
montagem, units só de pacote, telas sem chamada) e regras próprias a partir da 4 (ver classify_emprestimo), porque o
EMPRÉSTIMO não tem pasta Reports nem CtrlObjects/DbObjects: os relatórios e as telas-base são reconhecidos pela
classe-base declarada no fonte. Só o código da pasta "Módulos Contab-Emprestimo" é usado. O total não muda.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contagem_linhas_contab as base  # noqa: E402

fmt = base.fmt
OWN = ("EMPRESTIMO", "EMPRESTIMOBPL")

# ---------------------------------------------------------------------------------------------------------------
# PFC-100 — regras de agrupamento do EMPRÉSTIMO (a partir da regra 4; as regras 1 a 3 são as do CONTAB)
# ---------------------------------------------------------------------------------------------------------------
LAYOUT_BASES = {"tdtmreports", "tfrmcmreport"}                        # desenho do relatório impresso
FILTER_BASES = {"tcfgrel", "tfrmparamreports_padrao", "tcmparamrel", "tfrmconfigrelatorio"}   # tela de parâmetros
REPORT_PREFIXES = ("crel", "drel", "fprel", "fdrel")                  # nomes de unit de relatório do módulo
REPORT_HELPERS = ("uctrlrpt", "ucmctrlrpt")                           # rotina sem tela que monta dados de relatório
CM_RULE_DIRS = {"regra", "regramt"}                                   # subpastas de CM com o motor de regras/cálculo


def heirs(a, p):
    """Units contadas (fora a própria) que declaram uma classe derivada de uma classe declarada em p."""
    if not hasattr(a, "_derived"):
        a._derived, a._classes = {}, {}
        for q in a.order:
            if q.suffix.lower() != ".pas":
                continue
            found = base.CLASS_RE.findall(base.nx.read_text(q))
            a._classes[q] = [n.lower() for n, _ in found]
            for _, parent in found:
                a._derived.setdefault(parent.lower(), set()).add(q)
    out = set()
    for n in a._classes.get(p, ()):
        out |= a._derived.get(n, set())
    return out - {p}


def classify_emprestimo(a, p, form, own):
    """(grupo, subgrupo, motivo) de um .pas/.inc que não caiu nas regras 1 a 3. form = classe-base da tela (ou None)."""
    parts, stem = base.rel(p).lower().split("/"), p.stem.lower()
    low = form.lower() if form else None
    where = " do próprio módulo" if own else " compartilhada"
    if form is not None and heirs(a, p):
        return "comuns", "", f"tela-base{where} (outras telas herdam dela; classe-base {form})"
    if stem.startswith(REPORT_HELPERS):
        return "relatorios", "apoio", "rotina de apoio de relatório (unit uCtrlRpt*/uCmCtrlRpt*, sem formulário)"
    if low in LAYOUT_BASES:
        return "relatorios", "layout", f"layout de relatório (classe-base {form})"
    if low in FILTER_BASES or (own and form is not None and stem.startswith(REPORT_PREFIXES)):
        return "relatorios", "filtro", f"tela de filtro de relatório (classe-base {form})"
    if low == "tdatamodule":
        return "regras", "", "módulo de dados (classe-base TDataModule)"
    if low == "tframe":
        return "comuns", "", f"moldura{where} reutilizada dentro de várias telas (classe-base TFrame)"
    if form is not None and own:
        if low == "tform":
            return "comuns", "", "tela de apoio do próprio módulo (aguarde/progresso; classe-base TForm)"
        return "telas", "", f"tela do módulo (classe-base {form})"
    if form is not None:
        return "comuns", "", f"tela comum compartilhada (classe-base {form})"
    if own:
        if p.suffix.lower() == ".pas" and not a.users.get(p):
            return "comuns", "", "utilitário do próprio módulo (unit sem tela que nenhuma tela ou rotina cita)"
        return "regras", "", "unit sem tela do módulo (cálculo, integração e funções do Empréstimo)"
    if base.RULE_DIRS & set(parts[:-1]) or stem.startswith(("uctrl", "udb")):
        return "regras", "", "objeto de regra de negócio/acesso a dados (pasta CtrlObjects/DbObjects ou uCtrl*/uDb*)"
    if parts[0] != "cm" or (len(parts) > 2 and parts[1] in CM_RULE_DIRS):
        return "regras", "", ("unit sem tela de pacote de negócio (pasta de outro módulo ou CM/Regra, CM/RegraMT)")
    return "comuns", "", "componente ou utilitário compartilhado"


def criteria_items():
    g = base.GROUP
    return (
        f'<li><strong>{g["comuns"][3]} — telas-base:</strong> unit com tela da qual outras telas contadas herdam '
        '(por exemplo <code>CRel</code>, <code>FWizardMTEP</code>, <code>FSairAjudaImob</code>, de '
        '<code>EMPRESTIMOBPL/Objetos</code>, e as telas-base da pasta <code>CM</code>). Esta regra vem antes das de '
        'relatório e de tela para que a tela-base não seja contada como tela nem como relatório.</li>\n'
        f'<li><strong>{g["relatorios"][3]}:</strong> o Emprestimo não tem pasta <code>Reports</code>; o relatório é '
        'reconhecido pela classe-base, em qualquer pasta. Layout de relatório = classe-base <code>TdtmReports</code> '
        'ou <code>TFrmCmReport</code> (units <code>dRel*</code>); tela de filtro = classe-base <code>TcfgRel</code>, '
        '<code>TfrmParamReports_Padrao</code>, <code>TCMParamRel</code> ou <code>TFrmConfigRelatorio</code>, e as '
        'units com tela do módulo de nome <code>CRel*</code>, <code>dRel*</code>, <code>FPRel*</code> ou '
        '<code>FDRel*</code>; rotina de apoio = unit sem tela de nome <code>uCtrlRpt*</code>/<code>uCmCtrlRpt*</code>. '
        'Entram aqui também os relatórios de outros módulos que o programa usa (2ª via de contracheque da '
        '<code>FOLHA</code> e relatórios de <code>CM/TotalPrev</code>).</li>\n'
        f'<li><strong>{g["regras"][3]}:</strong> módulos de dados (classe-base <code>TDataModule</code>); units sem '
        'tela das pastas <code>EMPRESTIMO</code> e <code>EMPRESTIMOBPL</code> citadas por alguma tela ou rotina '
        '(cálculo, integração e funções do Empréstimo, como <code>UCalcEmptmo</code> e <code>UIntegraEmptmo</code>); '
        'units das pastas <code>CtrlObjects</code>/<code>DbObjects</code> ou de nome <code>uCtrl*</code>/'
        '<code>uDb*</code>; e as demais units sem tela das dependências de negócio — todas as pastas de dependência '
        'fora de <code>CM</code>, mais <code>CM/Regra</code> e <code>CM/RegraMT</code> (motor de regras e fórmulas).'
        '</li>\n'
        f'<li><strong>{g["telas"][3]}:</strong> units das pastas <code>EMPRESTIMO</code> e <code>EMPRESTIMOBPL</code> '
        'que têm tela (<code>{$R *.DFM}</code>) e não caíram nas regras anteriores, incluindo as consultas em tela '
        '(units <code>R*</code>) e a tela principal. Ficam de fora, em “Compartilhados e utilitários”, as molduras '
        '(classe-base <code>TFrame</code>, units <code>m*</code>, que são pedaços de tela usados dentro de várias '
        'telas) e as telas de apoio de classe-base <code>TForm</code> (aguarde/progresso).</li>\n'
        f'<li><strong>{g["comuns"][3]} — restante:</strong> tudo o mais que o programa alcança — telas comuns, '
        'molduras, componentes visuais e funções de uso geral da pasta <code>CM</code> (fora <code>CM/Regra</code> e '
        '<code>CM/RegraMT</code>), telas das outras dependências, arquivos <code>.inc</code> e units sem tela do '
        'módulo que nenhuma tela ou rotina cita.</li>\n')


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
        # PFC-100: mesmo quadro do CONTAB (PFC-99), só nesta página, com regras de agrupamento próprias
        GROUPING=True, SFP_PAGE=None, DIST_CARD="PFC-100", MODULE_CLASSIFY=classify_emprestimo,
        CRITERIA_ITEMS=criteria_items,
        CRITERIA_NOTE=(" A classificação usou somente o código-fonte dessa pasta, sem consulta a documentação, "
                       "inventários ou outros artefatos. As regras 1 a 3 são as mesmas do Contab; as seguintes foram ajustadas ao Emprestimo, que "
                       "tem programa e pacotes próprios (<code>EMPRESTIMO</code> e <code>EMPRESTIMOBPL</code>) e "
                       "organiza relatórios e telas-base de outra forma."),
        GROUPS=[g[:3] + tuple(x.replace("Contab", "Emprestimo") for x in g[3:]) if g[0] != "telas" else
                g[:3] + ("Telas do Emprestimo",
                         "Telas que o usuário abre no Emprestimo (cadastros, execuções, cancelamentos, consultas e a "
                         "tela principal), com o código e o desenho de cada tela.")
                for g in base.GROUPS],
        READING={"regras": "dependências: módulos de dados, units de cálculo e integração do Empréstimo e objetos de "
                           "regra de negócio e de acesso a dados dos pacotes de negócio",
                 "comuns": "telas-base, molduras, telas comuns, componentes e utilitários compartilhados"},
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
