# PFC-85 — Revisão da segregação "Módulos Contab-Emprestimo"

> Revisão da pasta criada no PFC-84. Correções feitas **só** dentro de `Módulos Contab-Emprestimo/`, regenerando a pasta
> com `python3 -B docs/tools/modulos_contab_emprestimo.py --write`. Inventário atualizado: `INVENTARIO.md` e
> `inventario-arquivos.csv` (coluna `observacao` marca os itens do PFC-85).

## Resumo

| Item | PFC-84 | PFC-85 |
|---|---:|---:|
| Arquivos na pasta (sem inventário, relatório e `.bpg`) | 2.357 | 2.339 |
| Arquivos dos módulos `CONTAB/` + `EMPRESTIMO/` + `EMPRESTIMOBPL/` (cópia byte a byte) | 608 + 740 + 208 = 1.556 | 608 + 740 + 208 = 1.556 |
| Arquivos de dependência | 801 | 783 |
| Linhas totais / de código das dependências | 450.377 / 354.673 | 443.496 / 349.043 |
| Units de pacote de dependência não copiadas | 233 | 246 |
| `.dpk` de dependência com `contains` alterado | 12 | 16 (2 com a cláusula retirada) |
| Arquivos .NET (`FUNCEF.WebEmprestimo` ou outro) | 0 | 0 |

Causa das correções: o PFC-84 reutilizou a regra do PFC-75 "pacote próprio requerido sem nenhuma unit alcançada é
copiado inteiro". Com essa regra, `CMBussines50`, `CmParser50` e parte de `CmRelatsOld50`, `CMTotalPrev50`, `CMAdd50` e
`CMCompo50` estavam na pasta sem que nenhuma referência de CONTAB ou EMPRESTIMO os alcançasse. A ferramenta agora usa
`compile_closure(..., whole_packages=False)` (parâmetro novo em `docs/tools/migracao_nexus.py`, com padrão que mantém o
comportamento do PFC-75).

## 1. Arquivos e pastas removidos

Os 18 arquivos abaixo foram removidos só da pasta segregada (os originais do repositório continuam iguais). Nenhuma
pasta inteira foi removida. Motivo comum: no PFC-84 só entravam pela regra de pacote inteiro. Nenhuma cláusula `uses`,
`contains` ou `in 'caminho'`, nenhum `.dfm`, `{$R}`/`{$I}` ou `{%File}` alcançado a partir de `Contab.dpr`,
`emprestimo.dpr`, dos `.dpk` de `EMPRESTIMOBPL/` ou de qualquer fonte das pastas dos módulos os alcança. Também foi
feita uma busca textual pelos nomes das units e das classes (`TCMPendencia`, `TParser`, `TrelHeadFoot`, `TrelSimples`,
`TrelMestreDet`, `TfrmConsEnderGeral`, `TCMParams` ...) nos `.pas`/`.dfm`/`.dpr`/`.dpk` da pasta. Não há uso fora dos
próprios arquivos, nem carga por nome (`LoadPackage`/`FindClass`/`GetClass` só aparecem em `Dvdatavw.pas` do
ReportBuilder, que continua na pasta).

| Arquivo removido | Pacote | Motivo específico |
|---|---|---|
| `CM/CmBussines/Source/CMPendencia.pas` | `CMBussines50` | componente `TCMPendencia`; nenhum módulo o usa |
| `CM/CmBussines/Source/CMBussinesObject.pas` | `CMBussines50` | classe base usada só por `CMPendencia` |
| `CM/CmBussines/Source/RegCmBussines50.pas` | `CMBussines50` | registro de paleta da IDE (`Register`) de `TCMPendencia` |
| `CM/CmBussines/Source/CM.inc` | `CMBussines50` | `{$I}` usado só por `CMPendencia.pas` |
| `CM/Parser/Source/parser10.pas` | `CmParser50` | componente `TParser` (pacote `{$DESIGNONLY}`); nenhum módulo o usa |
| `CM/Parser/Source/p10build.pas` | `CmParser50` | usado só por `parser10.pas` |
| `CM/Relats/Source/RHeadFoot.pas` + `.dfm` | `CmRelatsOld50` | relatório base QuickReport não herdado por nenhum fonte dos módulos |
| `CM/Relats/Source/RSimples.pas` + `.dfm` | `CmRelatsOld50` | idem (herda de `RHeadFoot`) |
| `CM/Relats/Source/RMestreDet.pas` + `.dfm` | `CmRelatsOld50` | idem (herda de `RSimples`) |
| `CM/TotalPrev/Source/FConsEnderGeral.pas` + `.dfm` | `CMTotalPrev50` | formulário de consulta de endereço não usado pelos módulos |
| `CM/TotalPrev/Source/uRegTotalPrev.pas` | `CMTotalPrev50` | registro de paleta da IDE (`Register`, `dsgnintf`) de `TConsPart`. `TConsPart` (em `UConsPart.pas`, mantido) é criado em código por `EMPRESTIMO/Fontes/FPrincipal.pas` e não aparece em nenhum `.dfm`, então o registro não é necessário para compilar, executar ou abrir os formulários dos módulos |
| `CM/ComponentesXT/CMAdd50/Source/FSM_DBFxLib.pas` | `CMAdd50` | usado só por `CMPendencia.pas` |
| `CM/ComponentesXT/CMAdd50/Source/FSMConsts.pas` | `CMAdd50` | usado só por `FSM_DBFxLib.pas` |
| `CM/componentescm/source/UParamsLib.pas` | `CMCompo50` | usado só por `CMPendencia.pas` |

## 2. Pacotes de apoio reduzidos e critério

**Critério (alcançabilidade em nível de arquivo).** Um arquivo de dependência fica na pasta só se for alcançado por
CONTAB ou EMPRESTIMO, diretamente ou por cadeia. Pontos de partida: `CONTAB/Fontes/Contab.dpr`,
`EMPRESTIMO/Fontes/emprestimo.dpr`, os `.dpk` de `EMPRESTIMOBPL/` e os demais fontes das pastas dos módulos. Arestas:

* código: `uses` de interface e implementation (os dois ramos de `{$IFDEF}`), itens `X in 'caminho'` dos `.dpr`;
* pacotes: `Packages=` dos `.dof` dos programas, `requires` recursivo e `contains` dos `.dpk`. O `.dpk` de um pacote
  requerido entra sempre, com o seu `.dof`/`.cfg`;
* formulários: o `.dfm` de mesmo nome de uma unit alcançada (todas usam `{$R *.DFM}`);
* recursos: `{$R}` e `{$I}` de unit ou `.dpk` alcançado, inclusive `*.RES`/`*.DCR`;
* projeto: `{%File '...'}` dos `.dpk` (referência da IDE; novo no PFC-85).

Uma unit alcançada entra inteira, sem cortes dentro do arquivo. Sem a regra de pacote inteiro, um pacote requerido sem
unit alcançada fica só com o `.dpk` (cláusula `contains` retirada, `requires` mantido) e os arquivos que o `.dpk` cita.

**Pacotes alterados neste PFC-85** (os demais reduzidos no PFC-84 não mudaram; lista completa na seção 5 do
`INVENTARIO.md`):

| Pacote | Units no original | Mantidas PFC-84 | Mantidas PFC-85 | Observação |
|---|---:|---:|---:|---|
| `CMBussines50` | 3 | 3 | 0 | `contains` retirado; `.dpk`, `.dof`, `.cfg`, `.res` e `CMPendencia.dcr` (citado por `{$R}` no `.dpk`) mantidos |
| `CmParser50` | 2 | 2 | 0 | `contains` retirado; `.dpk`, `.dof`, `.cfg`, `.res`, `PARSER.DCR` e `parser10.d32` (citado por `{%File}`) mantidos |
| `CmRelatsOld50` | 7 | 7 | 4 | `RHeadFoot`, `RSimples`, `RMestreDet` removidas |
| `CMTotalPrev50` | 14 | 14 | 12 | `FConsEnderGeral`, `uRegTotalPrev` removidas |
| `CMAdd50` | 32 | 15 | 13 | `FSM_DBFxLib`, `FSMConsts` removidas |
| `CMCompo50` | 100 | 84 | 83 | `UParamsLib` removida |

**Pacotes que continuam com 0 units removidas** e por quê: `CMContabObj50` (22), `CMRegra50` (10 + 1 implícita),
`CMRegra50MT` (11), `CMFBCOMUM50` (2), `CMResource50` (5), `CmSql50` (5) e `CMPrincipal50` (1). Sem a regra de pacote
inteiro, **todas** as units desses pacotes continuam alcançadas por `uses`. Eles ficam inteiros porque todos os seus
arquivos são usados, não porque parte deles é usada. As pastas `CENTRALAP/`, `CMCAPCARUTILOBJ50/` e `FOLHA/` têm só as
units compiladas pelo `emprestimo.dpr` com caminho explícito (mais o pacote `CMFBCOMUM50` em `FOLHA/`). Os grupos de
build da raiz continuam filtrados aos projetos presentes, e `CmParser50.bpl` e `CMBussines50.bpl` continuam neles
porque o `.dpk` está na pasta.

## 3. Itens mantidos por dúvida (questões em aberto)

1. **Units alcançadas só por fontes dos módulos que o `.dpr` não compila.** Os módulos entram inteiros (AC1),
   inclusive sobras e versões antigas. Estas units de dependência só são alcançadas a partir delas. Não são necessárias
   para compilar `Contab.exe`/`Emprestimo.exe`, mas foram **mantidas** (marcadas no CSV e na seção 4.1 do inventário):

   | Unit mantida (pacote) | Fonte do módulo, não compilado, que a alcança |
   |---|---|
   | `CM/Forms/CtrlObjects/uCtrlConfigRelatorio.pas` (`CMForms50`) | `CONTAB/FontesMT/FConfigRelatorioMT.pas` |
   | `CM/Forms/DbObjects/uDbCartacobranca.pas` (`CMForms50`) | via `uCtrlConfigRelatorio.pas` |
   | `CM/componentescm/source/MSScriptControl_TLB.pas` (`CMCompo50`) | `CONTAB/FontesMT/FCadRegrasContabMT.pas` |
   | `CM/componentescm/source/CMSQLScript.pas` (`CMCompo50`) | `EMPRESTIMOBPL/Objetos/Source/FSQL.pas` |
   | `CM/componentescm/source/Machklb.pas` + `CHKLB.res` (`CMCompo50`) | `EMPRESTIMO/Fontes/FPRelTabEmp.pas` |
   | `CM/Regra/Source/UDiasInUteis.pas` (`CMRegra50`) | `EMPRESTIMO/Fontes/UFuncoesEmptmo.pas` (cópia antiga; o pacote `CMIntegraEP50` compila `EMPRESTIMOBPL/Integra/Source/UFuncoesEmptmo.pas`, que não a usa), `FExecTrataDiverg.pas`, `FExecConcessaoAutomatica.pas`, `FExecFechaPatro.pas` ... |
   | `CM/Relats/Source/FCMParamRel.pas` + `.dfm` (`CmRelatsOld50`) | `EMPRESTIMO/Fontes/FPRelContratos.pas`, `FPRelTabEmp.pas` |
   | `CM/Relats/Source/RPai.pas` + `.dfm`, `FCMPreview.pas` + `.dfm` (`CmRelatsOld50`) | `EMPRESTIMO/Fontes/RCarta.pas` |

   *Pergunta:* esses fontes não compilados (relatórios antigos, `FontesMT`, `FSQL`) fazem parte do escopo a migrar? Se
   não fizerem, as units acima podem sair numa próxima revisão.
2. **Pacotes que ficam só com o `.dpk` (`CMBussines50`, `CmParser50`).** Continuam citados em `Packages=` de
   `Contab.dof`/`emprestimo.dof` e nos `.dof` de outros pacotes (`CMBussines50`), e em `requires` de `CMPlaneOrcObj50.dpk`
   (`CmParser50`). Esses arquivos não foram alterados, porque os módulos e os `.dof` são cópias fiéis. Por isso o `.dpk`
   foi mantido para que as referências continuem válidas. Um pacote sem `contains` é sintaxe válida de Delphi, mas isso
   **não foi compilado** (seção 5). *Perguntas:* esses dois pacotes podem sair de `Packages=`/`requires` na migração?
   É intencional o pacote `{$DESIGNONLY}` `CmParser50` ser requerido por um pacote de runtime?
3. **Registro de componentes na IDE.** `uRegTotalPrev.pas` e `RegCmBussines50.pas` foram removidos por serem só de
   design-time e não alcançados. Se a equipe for **instalar** os pacotes na IDE Delphi 5 a partir desta pasta, `TConsPart`
   não aparecerá na paleta (o componente continua disponível em código). *Pergunta:* a pasta precisa servir para
   instalar os pacotes na IDE ou só para análise e compilação?
4. **Carga por nome em tempo de execução** (limitação conhecida). A análise lê só referências escritas no código. A
   busca por `LoadPackage`/`FindClass`/`GetClass`/`RegisterClass` na pasta só encontrou `CM/Forms/Source/Relatorios/Dvdatavw.pas`
   (ReportBuilder, mantido). As 246 units de pacote não copiadas (233 do PFC-84 + 13 deste PFC) seguem sem verificação
   em execução.
5. **Observações herdadas (confirmadas, não alteradas).** Fontes dos módulos **não compilados** citam units de outros
   módulos, que **não** foram copiadas: `EMPRESTIMO/Fontes/FDesvioAutomatico.pas`, `FExecTrataParcela.pas` e
   `FExecTrataParcela_old.pas` → `UBiblioteca` (`REGRA/Fontes/UBiblioteca.pas`); `EMPRESTIMO/Fontes/RCarta.pas` →
   `FPRelCarta` (`ASSISTENCIAL/Fontes/FPRelCarta.pas`). Nenhum fonte compilado tem referência sem arquivo.
6. **Escopo do Empréstimo.** Confirmado por esta história: "módulo EMPRESTIMO" = pastas Delphi `EMPRESTIMO/` e
   `EMPRESTIMOBPL/`. `FUNCEF.WebEmprestimo` (.NET) fica fora. A única menção a ele na pasta é texto do histórico de
   alterações em `EMPRESTIMO/Fontes/Emprestimo.alt` e `EMPRESTIMOBPL/Integra/Source/Emprestimo.ALT` (arquivos dos
   módulos, mantidos byte a byte).

Nenhum arquivo necessário existe só em `Migração NEXUS`. Todos os arquivos da pasta vêm do restante do repositório.

## 4. Pré-requisitos externos

Não são código a migrar e **não** foram copiados (mesma regra do PFC-26/PFC-75). Continuam citados em
`Packages=`/`requires`. A análise mostrou que nenhum arquivo específico deles é necessário na pasta: 0 referências
próprias sem arquivo.

* **Delphi 5 / Borland VCL e RTL**: `vcl50`, `vclx50`, `vcldb50`, `vclbde50`, `vcldbx50`, `vclmid50`, `vclado50`,
  `vclib50`, `vclie50`, `vcljpg50`, `vclsmp50`, `inet50`, `inetdb50`, `webmid50`, `nmfast50`, `dss50`, `ibevnt50` e
  pacotes de design (`dclaxserver50`, `dclocx50`, `dclsmp50`).
* **QuickReport** (`qrpt50`, `dclqrt50`) e **TeeChart** (`tee50`, `teedb50`, `teeqr50`, `teeui50`).
* **ReportBuilder 7.5** (`rbbde75`, `rbdad75`, `rbdb75`, `rbide75`, `rbrcl75`, `dclrap75`, `dclrbc75`, `dclrbe75`,
  `dclrbu75`).
* **InfoPower 2000** (`ip50_d5`, `ip50d_d5`, `ip50client_d5`, `ip50word_d5`). Atenção: `ip50_d5` requer o pacote próprio
  `CmSql50`, que está na pasta.
* **Developer Express** (`dxcomnd5`, `dxdbedd5`, `dxedtrd5`, `dxelibd5`, `dxpscored5`, `dxpsdxdbctrllnkd5`,
  `dxpsdxdbgrlnkd5`, `dxpstllnkd5`, `ecqdbcd5`, `eqgridd5`, `eqtld5`).
* **Indy** (`indy50`), **Multilizer** (`ml42db50`, `ml42nd50`), **Toolbar97** (`tb97_d5`), **Halcyon** (`halcyon6d5`),
  **1stClass 2000** (`firstclass2000_vcl5`), **JEDI JCL** (`djcl50`), **EMS QuickExport** (`qexport3rt_d5`) e
  `xdevice5`/`xformat5`.
* Os fontes de parte desses terceiros estão no repositório (ex.: `CM/ComponentesXT/...`, `CM/JCL/`,
  `CM/EMS.Quick.Export/`) e podem ser usados para montar o ambiente. Não fazem parte da pasta.
* Ambiente: banco de dados e alias BDE/ADO usados pelos programas, e a estrutura `C:\ProjetosCM5\` (a raiz desta pasta
  faz esse papel nos `SearchPath`).

## 5. Validações realizadas, resultados e limitações

| Validação | Resultado |
|---|---|
| `python3 -B docs/tools/modulos_contab_emprestimo.py --check` | **OK**: 1.556 arquivos dos 3 módulos íntegros; 26 dependências; 0 referências próprias (`uses`/`requires`/`contains`/`in 'caminho'`/`{%File}` de `.dpk`) de fonte compilado fora da pasta; mesmo fechamento de pacotes, units do `.exe` e fechamento de compilação calculados na pasta e no repositório; inventário igual ao conteúdo da pasta |
| AC1: arquivos por módulo (pasta × `git ls-files` do original) e conteúdo | `CONTAB/` 608 = 608, `EMPRESTIMO/` 740 = 740, `EMPRESTIMOBPL/` 208 = 208; 0 arquivos diferentes (comparação byte a byte no `--check`) |
| AC2: busca por `.sln`, `.csproj`, `.cs`, `.vb`, `.aspx`, `.ascx`, `.asax`, `.config`, `.cshtml`, `.resx`, `.dll`, `.exe`, `.js`, `.html` ... e por `FUNCEF.*`/`WebEmprestimo` em nomes de arquivo | 0 arquivos. Extensões fora dos módulos: só `.pas`, `.dfm`, `.dpk`, `.dof`, `.cfg`, `.res`, `.dcr`, `.inc`, `.d32` e os `.bpg` |
| AC3: todo `.dfm` de dependência é ligado pela sua unit (`{$R *.DFM}`); todo `.res`/`.dcr`/`.inc`/`.d32` é citado por unit ou `.dpk` mantido | OK (verificação feita à parte, além do `--check`) |
| AC4: arquivos alterados fora da pasta (`git status`) | 0 fontes do sistema e 0 arquivos em `Migração NEXUS`. Fora da pasta só mudaram as ferramentas `docs/tools/modulos_contab_emprestimo.py` (seleção e validação PFC-85) e `docs/tools/migracao_nexus.py` (parâmetro opcional `whole_packages`, padrão igual ao comportamento anterior) |
| `python3 -B docs/tools/migracao_nexus.py --check` (PFC-75), antes e depois da mudança na ferramenta | **OK** nas duas execuções, com saída idêntica: o recorte de `Migração NEXUS` não muda |
| Origem dos arquivos | Todos copiados de caminhos do repositório fora de `Migração NEXUS` (o script só copia `REPO/<caminho>`; 0 caminhos `Migração NEXUS` no CSV) |

Limitações:

* **Nenhuma compilação nem execução foi feita**: não há ambiente Delphi 5 disponível. Todas as conclusões vêm de análise
  estática dos fontes (`uses`, `.dpk`, `.dof`, `.dpr`, `.dfm`, diretivas de recurso). Em particular, os `.dpk` sem
  `contains` (`CMBussines50`, `CmParser50`) e os `.dpk` reduzidos não foram compilados.
* Carga por nome em tempo de execução (`FindClass`, strings de classe em banco ou arquivo de configuração) não é
  detectada. Ver questão 4.
* Referências em arquivos não Delphi (planilhas, `.txt`, `.reg`, scripts SQL) não são seguidas.
