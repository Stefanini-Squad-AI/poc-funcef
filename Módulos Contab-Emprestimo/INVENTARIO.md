# Módulos Contab-Emprestimo — inventário (PFC-84, revisado no PFC-85)

> PFC-84 / PFC-85 · Gerado por `docs/tools/modulos_contab_emprestimo.py --write` — não editar manualmente.
> Relatório da revisão PFC-85 (remoções, reduções, dúvidas, pré-requisitos, validações): `REVISAO-PFC-85.md`.
> Conferência: `python3 -B docs/tools/modulos_contab_emprestimo.py --check`.
> Modelo: pasta "Migração NEXUS" (PFC-75, `docs/tools/migracao_nexus.py`); fechamento de dependências do PFC-26
> (`docs/tools/contagem_docs1.py`); regras de contagem de linhas do PFC-18 (`docs/tools/contagem_delphi5.py`).

Esta pasta isola os dois módulos que serão migrados — **Contabilidade** (`CONTAB/`) e **Empréstimo** (`EMPRESTIMO/` +
`EMPRESTIMOBPL/`) — e as dependências necessárias para compilá-los e executá-los. O restante do sistema CM
Contabilidade fica fora. A raiz desta pasta faz o papel de `C:\ProjetosCM5\` (raiz dos `SearchPath` dos `.dof`) e
cada arquivo mantém o caminho que tem na raiz do repositório, por isso os caminhos relativos dos `.dpr`/`.dpk`
(`in '..\..\Cm\...'`) e os grupos de build continuam válidos.

## 1. Módulos (copiados inteiros)

| Módulo | Pastas | Programa (`.dpr`) | Arquivos copiados | Fontes contados | Linhas totais | Linhas de código |
|---|---|---|---:|---:|---:|---:|
| CONTABILIDADE | `CONTAB/` | `CONTAB/Fontes/Contab.dpr` | 608 | 554 | 454.205 | 411.285 |
| EMPRÉSTIMO | `EMPRESTIMO/`, `EMPRESTIMOBPL/` | `EMPRESTIMO/Fontes/emprestimo.dpr` | 948 | 831 | 770.730 | 664.999 |
| **Total** | | | **1.556** | **1.385** | **1.224.935** | **1.076.284** |

Por pasta:

| Pasta | Arquivos copiados | Fontes contados | Linhas totais | Linhas de código |
|---|---:|---:|---:|---:|
| `CONTAB/` | 608 | 554 | 454.205 | 411.285 |
| `EMPRESTIMO/` | 740 | 676 | 614.945 | 542.080 |
| `EMPRESTIMOBPL/` | 208 | 155 | 155.785 | 122.919 |

Cada pasta de módulo é cópia integral dos arquivos versionados (`Fontes`, `CtrlObjects`, `DbObjects`, `FontesMT`,
`Reports`, `.dpr`, `.dof`, `.cfg`, `.res`, `.bpg`, planilhas ...), byte a byte. Os pacotes próprios do Empréstimo
(`CMObjetosEP50`, `CMIntegraEP50`, `CMExecEP50`) ficam em `EMPRESTIMOBPL/` e vêm junto com o módulo; a
Contabilidade não tem pasta de pacote própria (os objetos contábeis estão no pacote `CMContabObj50`, seção 2).
Fontes contados = `.pas`/`.dfm`/`.dpr`/`.dpk` texto, sem cópias/backups e duplicatas (regras PFC-18).

### 1.1 Pastas na raiz

Só três pastas são módulos. As demais existem apenas para manter o caminho original dos arquivos das dependências
(os `.dpk`/`.dpr` os citam por caminho relativo) e contêm somente esses arquivos — nenhuma é um módulo completo
(por exemplo, `FOLHA/` só tem o pacote `CMFBCOMUM50` e as units de 2ª via de contracheque que o `emprestimo.dpr`
compila; o programa `Folha.dpr` e o resto do módulo não estão aqui).

| Pasta | Papel | Arquivos | Dependências |
|---|---|---:|---|
| `CONTAB/` | **módulo** | 608 | — |
| `EMPRESTIMO/` | **módulo** | 740 | — |
| `EMPRESTIMOBPL/` | **módulo** | 208 | — |
| `CENTRALAP/` | dependência | 1 | `CENTRALAP/Fontes` |
| `CM/` | dependência | 526 | `CMAdd50`, `CMBussines50`, `CMCompo50`, `CMForms50`, `CMOld50`, `CmParser50`, `CMPrincipal50`, `CMRad50`, `CMRegra50`, `CMRegra50MT`, `CmRelatsOld50`, `CMResource50`, `CmSql50`, `CMTotalPrev50` |
| `CMBACK/` | dependência | 21 | `CmBack50` |
| `CMCAPCAROBJ50/` | dependência | 23 | `CMCapCarObj50` |
| `CMCAPCARUTILOBJ50/` | dependência | 1 | `CMCAPCARUTILOBJ50/CtrlObjects` |
| `CMCFINANOBJ50/` | dependência | 14 | `CMCfinanObj50` |
| `CMCONTABOBJ50/` | dependência | 27 | `CMContabObj50` |
| `CMGLOBALOBJ50/` | dependência | 22 | `CmGlobalObj50` |
| `CMINTBANCOMT50/` | dependência | 97 | `CMIntBancoMT50` |
| `CMIRRFOBJ50/` | dependência | 7 | `CMIRRFobj50` |
| `CMPLANEORCOBJ50/` | dependência | 30 | `CMPlaneOrcObj50` |
| `FOLHA/` | dependência | 13 | `CMFBCOMUM50`, `FOLHA/CMFolhaObjMt/Source` |
| `IRRF/` | dependência | 1 | `CMCapCarObj50` |
| `1-BPL.Padrao.bpg` | grupo de build filtrado (seção 5) | 1 | — |
| `2-BPL.Negocio.bpg` | grupo de build filtrado (seção 5) | 1 | — |
| `3-Sistemas.bpg` | grupo de build filtrado (seção 5) | 1 | — |

## 2. Dependências incluídas (26)

* **Tipo** — `pacote`: pacote de runtime próprio (`Packages=` do `.dof` e `requires` recursivo); `executável`: units
  compiladas dentro do `.exe` com caminho explícito no `.dpr` (`X in '..\..\PASTA\...'`).
* **Usado por** — programa(s) que exigem a dependência (pacote no fechamento de `Packages=`/`requires`, ou unit
  alcançada pelo fechamento de compilação).
* **Units copiadas** — units do `contains` (ou do `.exe`) alcançadas pelo fechamento de compilação dos dois programas;
  **implícitas** — units fora do `contains` importadas por estarem no `uses` de uma unit copiada;
  **removidas** — units do `contains` que nenhum dos dois programas alcança (não copiadas). Desde o PFC-85 não há
  regra de pacote inteiro: um pacote requerido sem nenhuma unit alcançada fica só com o `.dpk` e os arquivos que ele
  cita (seção 5).
* **Linhas** — arquivos `.pas`/`.dfm`/`.dpk` copiados, inteiros (regras de contagem do PFC-18).

| # | Dependência | Tipo | Pasta | Usado por | Units copiadas | Implícitas | Removidas | Arquivos copiados | Fontes contados | Linhas totais | Linhas de código |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `CMAdd50` | pacote | `CM/ComponentesXT/CMAdd50/` | CONTABILIDADE, EMPRÉSTIMO | 13 | 0 | 19 | 24 | 14 | 7.991 | 5.635 |
| 2 | `CmBack50` | pacote | `CMBACK/` | CONTABILIDADE, EMPRÉSTIMO | 12 | 0 | 22 | 21 | 17 | 21.894 | 18.543 |
| 3 | `CMBussines50` | pacote | `CM/CmBussines/` | CONTABILIDADE, EMPRÉSTIMO | 0 | 0 | 3 | 6 | 1 | 150 | 40 |
| 4 | `CMCapCarObj50` | pacote | `CMCAPCAROBJ50/` | EMPRÉSTIMO | 17 | 0 | 44 | 24 | 20 | 31.421 | 20.231 |
| 5 | `CMCfinanObj50` | pacote | `CMCFINANOBJ50/` | EMPRÉSTIMO | 9 | 0 | 2 | 14 | 10 | 5.578 | 3.626 |
| 6 | `CMCompo50` | pacote | `CM/componentescm/` | CONTABILIDADE, EMPRÉSTIMO | 83 | 0 | 17 | 122 | 93 | 46.144 | 37.438 |
| 7 | `CMContabObj50` | pacote | `CMCONTABOBJ50/` | CONTABILIDADE, EMPRÉSTIMO | 22 | 0 | 0 | 27 | 23 | 15.056 | 10.679 |
| 8 | `CMFBCOMUM50` | pacote | `FOLHA/CMFbComum50/` | CONTABILIDADE, EMPRÉSTIMO | 2 | 0 | 0 | 8 | 4 | 3.661 | 3.013 |
| 9 | `CMForms50` | pacote | `CM/Forms/` | CONTABILIDADE, EMPRÉSTIMO | 115 | 1 | 43 | 184 | 154 | 75.486 | 64.035 |
| 10 | `CmGlobalObj50` | pacote | `CMGLOBALOBJ50/` | CONTABILIDADE, EMPRÉSTIMO | 17 | 0 | 68 | 22 | 18 | 10.091 | 6.819 |
| 11 | `CMIntBancoMT50` | pacote | `CMINTBANCOMT50/` | EMPRÉSTIMO | 61 | 0 | 3 | 97 | 93 | 53.789 | 44.253 |
| 12 | `CMIRRFobj50` | pacote | `CMIRRFOBJ50/` | EMPRÉSTIMO | 1 | 0 | 5 | 7 | 3 | 1.483 | 968 |
| 13 | `CMOld50` | pacote | `CM/ComponentesCMOld/` | CONTABILIDADE, EMPRÉSTIMO | 7 | 0 | 5 | 16 | 8 | 1.558 | 1.223 |
| 14 | `CmParser50` | pacote | `CM/Parser/` | CONTABILIDADE, EMPRÉSTIMO | 0 | 0 | 2 | 7 | 1 | 73 | 32 |
| 15 | `CMPlaneOrcObj50` | pacote | `CMPLANEORCOBJ50/` | CONTABILIDADE, EMPRÉSTIMO | 22 | 0 | 3 | 30 | 25 | 13.010 | 8.688 |
| 16 | `CMPrincipal50` | pacote | `CM/Forms/` | CONTABILIDADE, EMPRÉSTIMO | 1 | 0 | 0 | 7 | 3 | 1.398 | 1.291 |
| 17 | `CMRad50` | pacote | `CM/CMRad50/` | CONTABILIDADE, EMPRÉSTIMO | 36 | 0 | 5 | 59 | 52 | 29.966 | 25.776 |
| 18 | `CMRegra50` | pacote | `CM/Regra/` | CONTABILIDADE, EMPRÉSTIMO | 10 | 1 | 0 | 21 | 12 | 31.973 | 21.827 |
| 19 | `CMRegra50MT` | pacote | `CM/RegraMT/` | EMPRÉSTIMO | 11 | 0 | 0 | 20 | 12 | 29.972 | 20.983 |
| 20 | `CmRelatsOld50` | pacote | `CM/Relats/` | CONTABILIDADE, EMPRÉSTIMO | 4 | 0 | 3 | 13 | 8 | 1.265 | 1.149 |
| 21 | `CMResource50` | pacote | `CM/CMResource50/` | CONTABILIDADE, EMPRÉSTIMO | 5 | 0 | 0 | 11 | 6 | 2.232 | 1.555 |
| 22 | `CmSql50` | pacote | `CM/CmSql/` | CONTABILIDADE, EMPRÉSTIMO | 5 | 0 | 0 | 10 | 6 | 2.798 | 2.066 |
| 23 | `CMTotalPrev50` | pacote | `CM/TotalPrev/` | CONTABILIDADE, EMPRÉSTIMO | 12 | 0 | 2 | 26 | 22 | 48.891 | 42.724 |
| 24 | `CENTRALAP/Fontes` | executável | `CENTRALAP/Fontes/` | EMPRÉSTIMO | 1 | 0 | 0 | 1 | 1 | 89 | 45 |
| 25 | `CMCAPCARUTILOBJ50/CtrlObjects` | executável | `CMCAPCARUTILOBJ50/CtrlObjects/` | EMPRÉSTIMO | 1 | 0 | 0 | 1 | 1 | 2.551 | 2.020 |
| 26 | `FOLHA/CMFolhaObjMt/Source` | executável | `FOLHA/CMFolhaObjMt/Source/` | EMPRÉSTIMO | 3 | 0 | 0 | 5 | 5 | 4.976 | 4.384 |
| | **Total** | | | | **470** | **2** | **246** | **783** | **612** | **443.496** | **349.043** |

### 2.1 Dependências por módulo

| Módulo | Dependências | Só deste módulo | Compartilhadas com o outro | Arquivos usados | Linhas totais usadas | Linhas de código usadas |
|---|---:|---:|---:|---:|---:|---:|
| CONTABILIDADE | 18 | 0 | 18 | 498 | 191.965 | 154.141 |
| EMPRÉSTIMO | 26 | 8 | 18 | 748 | 432.164 | 340.722 |

Arquivos usados = arquivos de dependência que o programa compila ou carrega (coluna `usado_por` do CSV); um arquivo
compartilhado entra nas duas linhas.

## 3. Totais

| Recorte | Arquivos | Fontes contados | Linhas totais | Linhas de código |
|---|---:|---:|---:|---:|
| Módulos (CONTAB + EMPRESTIMO + EMPRESTIMOBPL) | 1.556 | 1.385 | 1.224.935 | 1.076.284 |
| Dependências | 783 | 612 | 443.496 | 349.043 |
| **Total da pasta** (sem este inventário e os `.bpg`) | **2.339** | **1.997** | **1.668.431** | **1.425.327** |

Fisicamente, 246 units de pacotes de dependência não alcançadas por nenhum dos dois programas não
foram copiadas. Uma unit alcançada entra inteira, porque cortar rotinas dentro de um `.pas` quebraria a compilação.

## 4. Units importadas implicitamente

Units usadas por fontes compilados que não estão no `contains` de nenhum pacote do fechamento nem no `SearchPath`
do `.dof` (no ambiente original o Delphi as acha pelo Library Path ou as importa implicitamente). Foram copiadas
para que nenhum `uses` compilado aponte para fora desta pasta.

| Unit | Arquivo | Dependência | Usada por |
|---|---|---|---|
| `dreports` | `CM/Forms/Source/dReports.pas` | `CMForms50` | `EMPRESTIMO/Fontes/emprestimo.dpr` |
| `udiasinuteis` | `CM/Regra/Source/UDiasInUteis.pas` | `CMRegra50` | `EMPRESTIMO/Fontes/_UFuncoesEmptmo.pas` |

### 4.1 Units mantidas por dúvida (PFC-85)

Units de dependência alcançadas **só** por fontes das pastas dos módulos que o `.dpr` não compila (sobras/versões
antigas, que também entram inteiras por fazerem parte do módulo). Não são necessárias para compilar `Contab.exe` e
`Emprestimo.exe`, mas foram mantidas porque esses fontes são parte do módulo e podem voltar a ser usados — questão
em aberto registrada em `REVISAO-PFC-85.md` (coluna `observacao` do CSV).

| Arquivo | Dependência |
|---|---|
| `CM/componentescm/source/CMSQLScript.pas` | `CMCompo50` |
| `CM/componentescm/source/Machklb.pas` | `CMCompo50` |
| `CM/componentescm/source/MSScriptControl_TLB.pas` | `CMCompo50` |
| `CM/Forms/CtrlObjects/uCtrlConfigRelatorio.pas` | `CMForms50` |
| `CM/Forms/DbObjects/uDbCartacobranca.pas` | `CMForms50` |
| `CM/Regra/Source/UDiasInUteis.pas` | `CMRegra50` |
| `CM/Relats/Source/FCMParamRel.pas` | `CmRelatsOld50` |
| `CM/Relats/Source/FCMPreview.pas` | `CmRelatsOld50` |
| `CM/Relats/Source/RPai.pas` | `CmRelatsOld50` |

## 5. Alterações em relação aos originais

Todos os arquivos são cópias byte a byte, exceto:

* `CM/ComponentesXT/CMAdd50/Package/CMAdd50.dpk` — `contains` reduzido a 13 de 32 units (comentário PFC-84 no arquivo; `requires` inalterado).
* `CMBACK/Package/CmBack50.dpk` — `contains` reduzido a 12 de 34 units (comentário PFC-84 no arquivo; `requires` inalterado).
* `CM/CmBussines/Package/CMBussines50.dpk` — cláusula `contains` retirada: nenhuma das 3 units é alcançada (comentário PFC-85 no arquivo; `requires` e `{$R}` inalterados, porque o pacote continua em `Packages=`/`requires`) (PFC-85).
* `CMCAPCAROBJ50/Package/CMCapCarObj50.dpk` — `contains` reduzido a 17 de 61 units (comentário PFC-84 no arquivo; `requires` inalterado).
* `CMCFINANOBJ50/Package/CMCfinanObj50.dpk` — `contains` reduzido a 9 de 11 units (comentário PFC-84 no arquivo; `requires` inalterado).
* `CM/componentescm/package/CMCompo50.dpk` — `contains` reduzido a 83 de 100 units (comentário PFC-84 no arquivo; `requires` inalterado).
* `CM/Forms/Package/CMForms50.dpk` — `contains` reduzido a 115 de 158 units (comentário PFC-84 no arquivo; `requires` inalterado).
* `CMGLOBALOBJ50/Package/CmGlobalObj50.dpk` — `contains` reduzido a 17 de 85 units (comentário PFC-84 no arquivo; `requires` inalterado).
* `CMINTBANCOMT50/Package/CMIntBancoMT50.dpk` — `contains` reduzido a 61 de 64 units (comentário PFC-84 no arquivo; `requires` inalterado).
* `CMIRRFOBJ50/Package/CMIRRFobj50.dpk` — `contains` reduzido a 1 de 6 units (comentário PFC-84 no arquivo; `requires` inalterado).
* `CM/ComponentesCMOld/Package/CMOld50.dpk` — `contains` reduzido a 7 de 12 units (comentário PFC-84 no arquivo; `requires` inalterado).
* `CM/Parser/Package/CmParser50.dpk` — cláusula `contains` retirada: nenhuma das 2 units é alcançada (comentário PFC-85 no arquivo; `requires` e `{$R}` inalterados, porque o pacote continua em `Packages=`/`requires`) (PFC-85).
* `CMPLANEORCOBJ50/Package/CMPlaneOrcObj50.dpk` — `contains` reduzido a 22 de 25 units (comentário PFC-84 no arquivo; `requires` inalterado).
* `CM/CMRad50/Package/CMRad50.dpk` — `contains` reduzido a 36 de 41 units (comentário PFC-84 no arquivo; `requires` inalterado).
* `CM/Relats/Package/CmRelatsOld50.dpk` — `contains` reduzido a 4 de 7 units (comentário PFC-84 no arquivo; `requires` inalterado).
* `CM/TotalPrev/Package/CMTotalPrev50.dpk` — `contains` reduzido a 12 de 14 units (comentário PFC-84 no arquivo; `requires` inalterado).
* `1-BPL.Padrao.bpg` — 11 projeto(s) mantido(s) (`CMResource50.bpl`, `CmSql50.bpl`, `CMAdd50.bpl`, `CMCompo50.bpl`, `CMOld50.bpl`, `CmParser50.bpl`, `CMBussines50.bpl`, `CMForms50.bpl`, `CMRad50.bpl`, `CMPrincipal50.bpl`, `CmRelatsOld50.bpl`); 2 retirado(s) por não ter(em) fonte na pasta.
* `2-BPL.Negocio.bpg` — 15 projeto(s) mantido(s) (`CmGlobalObj50.bpl`, `CmBack50.bpl`, `CMContabObj50.bpl`, `CMRegra50MT.bpl`, `CMRegra50.bpl`, `CMCfinanObj50.bpl`, `CMPlaneOrcObj50.bpl`, `CMCapCarObj50.bpl`, `CMIntBancoMT50.bpl`, `CMFBCOMUM50.bpl`, `CMTotalPrev50.bpl`, `CMIntegraEP50.bpl`, `CMObjetosEP50.bpl`, `CMExecEP50.bpl`, `CMIRRFobj50.bpl`); 16 retirado(s) por não ter(em) fonte na pasta.
* `3-Sistemas.bpg` — 2 projeto(s) mantido(s) (`Contab.exe`, `emprestimo.exe`); 34 retirado(s) por não ter(em) fonte na pasta.

Units removidas por pacote e todos os arquivos copiados (origem, dependência, papel, usado por, linhas): `inventario-arquivos.csv`.

## 6. Observações herdadas do original (não alteradas)

* Todos os itens `X in 'caminho'` dos dois `.dpr` apontam para arquivos existentes (e copiados).
* Fontes das pastas dos módulos que **não são compilados** pelo `.dpr` (sobras/versões antigas) e citam units de
  outros módulos. As units citadas não foram copiadas, porque não fazem parte da compilação:

  * `EMPRESTIMO/Fontes/FDesvioAutomatico.pas` → `ubiblioteca` (`REGRA/Fontes/UBiblioteca.pas`)
  * `EMPRESTIMO/Fontes/FExecTrataParcela.pas` → `ubiblioteca` (`REGRA/Fontes/UBiblioteca.pas`)
  * `EMPRESTIMO/Fontes/FExecTrataParcela_old.pas` → `ubiblioteca` (`REGRA/Fontes/UBiblioteca.pas`)
  * `EMPRESTIMO/Fontes/RCarta.pas` → `fprelcarta` (`ASSISTENCIAL/Fontes/FPRelCarta.pas`)

## 7. Fora da pasta

* Todos os demais módulos e pacotes do sistema (ex.: `FOLHA` (exceto os arquivos citados na seção 1.1), `CPAGAR`,
  `CRECEBER`, `ORCAMENTO`, `CFINAN`, `INVESTIMENTOS`, `BENEFICIOPREV`, `CONTRIBUICAOPREV` ...) e os demais grupos de
  build (`Contábeis.bpg`, `Previdenciario.bpg`, `CapCar.bpg` ...).
* A aplicação web `FUNCEF.WebEmprestimo` (.NET Framework 4.8, contada no PFC-20) e qualquer outro código .NET:
  "módulo EMPRESTIMO" são só as pastas Delphi `EMPRESTIMO/` e `EMPRESTIMOBPL/` (escopo confirmado no PFC-85).
* VCL/RTL da Borland e componentes de terceiros (Developer Express, InfoPower, ReportBuilder, QuickReport, TeeChart,
  Indy, Multilizer, Toolbar97, Halcyon, 1stClass ...): pré-requisitos do ambiente Delphi 5, não código a migrar
  (mesmo recorte do PFC-26/PFC-75). Continuam citados em `Packages=`/`requires`.
* A pasta "Migração NEXUS" (PFC-75) não foi alterada; pacotes comuns (ex.: `CMContabObj50`) foram copiados de novo
  a partir do repositório.

## 8. Limitações

* A alcançabilidade é estática (cláusulas `uses`). Uma unit removida de um pacote cujo `initialization` registrasse
  classes usadas só por nome (`FindClass`/`GetClass`) não seria vista.
* Dependências entram só com as units alcançadas pelos dois módulos; os módulos CONTAB e EMPRESTIMO entram
  inteiros. Diferente do PFC-75/PFC-84, um pacote requerido sem unit alcançada não é copiado inteiro (PFC-85).
* Não há ambiente Delphi 5 nesta validação: compilação e execução não foram testadas (só análise estática).

## 9. Como reproduzir

```bash
python3 -B docs/tools/modulos_contab_emprestimo.py --write   # recria esta pasta e valida
python3 -B docs/tools/modulos_contab_emprestimo.py --check   # valida integridade, dependências e este inventário
```
