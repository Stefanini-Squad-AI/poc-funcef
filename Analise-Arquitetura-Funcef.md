# Análise de Arquitetura FUNCEF — Contabilidade (CONTAB e CAF), módulos PLANUS Delphi e bloco "Comuns" (PFC-91)

> PFC-91 · Análise documental feita sobre o repositório, tendo como referência o diagrama
> [`Fluxograma FUNCEF.png`](Fluxograma%20FUNCEF.png) ("Arquitetura de Sistemas").
> Complementa [`docs/system-overview.html`](docs/system-overview.html) (visão geral dos módulos),
> [`docs/module-file-map.html`](docs/module-file-map.html) e [`Analise_linhas_dependencias.md`](Analise_linhas_dependencias.md).

## Sumário

1. [Resposta direta: CONTAB e CAF](#1-resposta-direta-contab-e-caf)
2. [Como ler as evidências (método)](#2-como-ler-as-evidências-método)
3. [Mapeamento dos itens PLANUS Delphi (vermelhos) × repositório](#3-mapeamento-dos-itens-planus-delphi-vermelhos--repositório)
4. [Bloco "Comuns"](#4-bloco-comuns)
5. [Relacionamento da Contabilidade com os demais módulos](#5-relacionamento-da-contabilidade-com-os-demais-módulos)
6. [Itens de outras cores do fluxograma](#6-itens-de-outras-cores-do-fluxograma)
7. [Conclusões e implicações para a migração](#7-conclusões-e-implicações-para-a-migração)
8. [Apêndice — dependências de pacotes (runtime packages)](#8-apêndice--dependências-de-pacotes-runtime-packages)

---

## 1. Resposta direta: CONTAB e CAF

**Pergunta do card:** *"Qual a relação em contabilidade dos módulos CONTAB e CAF? São 2 submódulos de CONTAB?"*

**Resposta:** **Não são submódulos do CONTAB.** CONTAB (Contabilidade) e CAF (Controle de Ativo Fixo) são
**dois sistemas (executáveis) separados** da suíte PLANUS. Cada um tem pasta, programa, menu e regras de negócio
próprios. Os dois **se integram em um sentido só: CAF → CONTAB**. O CAF usa a biblioteca de objetos da
Contabilidade para gerar lançamentos contábeis dos eventos patrimoniais (entrada, depreciação, correção, baixa,
transferência, reavaliação, obras etc.). O CONTAB não depende do CAF. No fluxograma os dois ficam no mesmo
agrupamento ("Contabilidade") porque essa é a **área de negócio**, não porque um seja parte do outro.

### 1.1 Evidências de que são sistemas separados

| # | Evidência | CONTAB | CAF |
|---|---|---|---|
| E1 | Pasta própria | [`CONTAB/`](CONTAB) (608 arquivos: `Fontes`, `FontesMT`, `CtrlObjects`, `DbObjects`, `Reports`) | [`CAF/`](CAF) (266 arquivos: `Fontes`, `Reports`) e a variante [`CAFMT/`](CAFMT) (363 arquivos) |
| E2 | Programa (`.dpr`) e título da aplicação | [`CONTAB/Fontes/Contab.dpr`](CONTAB/Fontes/Contab.dpr): `Application.Title := 'Contabilidade'` | [`CAF/Fontes/Caf.dpr`](CAF/Fontes/Caf.dpr): `Application.Title := 'Ativo Fixo'` |
| E3 | Executável próprio no grupo de build dos sistemas | [`3-Sistemas.bpg`](3-Sistemas.bpg): `Contab.exe: Contab\Fontes\Contab.dpr` | [`3-Sistemas.bpg`](3-Sistemas.bpg): `Caf.exe: CAF\Fontes\Caf.dpr` |
| E4 | Biblioteca de negócio (BPL) própria | [`CMCONTABOBJ50/Package/CMContabObj50.dpk`](CMCONTABOBJ50/Package/CMContabObj50.dpk) — plano de contas, períodos, lançamentos, planilhas, lotes de exportação | [`CMCAFOBJ50/Package/CMCAFObj50.dpk`](CMCAFOBJ50/Package/CMCAFObj50.dpk) — bens, grupos, depreciação, movimentação, obras, fechamento |
| E5 | Ambos na lista de BPLs de negócio | [`2-BPL.Negocio.bpg`](2-BPL.Negocio.bpg): `CMContabObj50.bpl` | [`2-BPL.Negocio.bpg`](2-BPL.Negocio.bpg): `CMCAFObj50.bpl` |

Observação sobre `CAFMT/`: a pasta também gera um `Caf.dpr` com título "Ativo Fixo", mas **não está no
`3-Sistemas.bpg`**. É uma variante "MT" (multicamadas) do mesmo sistema. O build oficial usa `CAF/Fontes/Caf.dpr`.
Há ainda cópias de telas do CAF em `CMIMOBILIARIOOBJ50/CAF/FontesMT/` (por exemplo
`fMTCadParamCAFxContab.pas` e `fMTConsSaldoContabBem.pas`), reaproveitadas pelo Imobiliário (ver 5.2).

### 1.2 Evidências da integração CAF → CONTAB

| # | Ponto de integração | Evidência no repositório |
|---|---|---|
| I1 | **Dependência de pacote declarada**: a BPL do CAF exige a BPL da Contabilidade | [`CMCAFOBJ50/Package/CMCAFObj50.dpk`](CMCAFOBJ50/Package/CMCAFObj50.dpk): `requires vcl50, CMContabObj50;` |
| I2 | **Pacotes de runtime do executável CAF** incluem a BPL contábil | [`CAF/Fontes/Caf.dof`](CAF/Fontes/Caf.dof): `Packages=…CmContabObj50;…CMCAFObj50` |
| I3 | **Motor de contabilização do CAF**, que usa as classes contábeis `uCtrlLancamento`, `uCtrlPeriodo` e `uCtrlContaContabil` | [`CMCAFOBJ50/CtrlObjetos/uCtrlCafxContab.pas`](CMCAFOBJ50/CtrlObjetos/uCtrlCafxContab.pas) (linha 70, `uses`), classe `TCtrlCAFxContab` com `IntegraContab`, `VerificaPeriodoContabil`, `MontaPlanilhaContabil`, `RegistraPlanilhaContabil`, `ContabilizaEntrada`, `ContabilizaDepreciacao`, `ContabilizaCorrecaoMonetaria`, `ContabilizaBaixa`, `ContabilizaTransferencia`, `ContabilizaReavaliacao`, `ContabilizaLancObra`, `ContabilizaEncerraObra`, `ContabilizaDesmembramento` … |
| I4 | **Tela de parâmetros "CAF x Contab"** (caption "Parametrização Contábil"): liga grupo de bem e tipo de movimento à conta contábil e ao plano | [`CAF/Fontes/fMTCadParamCAFxContab.pas`](CAF/Fontes/fMTCadParamCAFxContab.pas) + controlador [`CMCAFOBJ50/CtrlObjetos/uCtrlParamCAFxContab.pas`](CMCAFOBJ50/CtrlObjetos/uCtrlParamCAFxContab.pas) (lê `PLANOCONTA`, `PARAMCONTAB`, `CONTASTIPOSMOVIMENTOGRUPOS`) |
| I5 | **Exportação contábil do CAF** (caption "Exportação de Dados Contábeis"): lê a tabela `LANCAMENTO` da Contabilidade e gera arquivo | [`CAF/Fontes/fMTUtilExpContab.pas`](CAF/Fontes/fMTUtilExpContab.pas) / `.dfm` (`FROM LANCAMENTO`) |
| I6 | **Consultas e conciliação de saldo contábil** | [`CAF/Fontes/fMTConsSaldoContabBem.pas`](CAF/Fontes/fMTConsSaldoContabBem.pas) ("Consulta ao Saldo Contábil dos Bens"), `fMTConsSaldoContabGrupo.pas`, [`CAF/Reports/rCAFConcCafContab.pas`](CAF/Reports/rCAFConcCafContab.pas) ("Conciliação entre Ativo Fixo e Contabilidade") |
| I7 | **Respeita o período contábil fechado pela Contabilidade** | `TCtrlCAFxContab.VerificaPeriodoContabil` (I3); histórico em [`CAF/Fontes/CAF.alt`](CAF/Fontes/CAF.alt) / [`CAFMT/Fontes/Caf.dpr`](CAFMT/Fontes/Caf.dpr) ("A Contabilidade fechou (bloqueou) o período…"; "contabilização … de acordo com o parâmetro estabelecido no sistema Contabilidade") |

**A integração tem um sentido só.** Uma busca em `CONTAB/` e `CMCONTABOBJ50/` pelas units do CAF (`uCtrlBem`,
`uCtrlCafxContab`, `uCtrlParamCAF*`, `uDBBem`, `uCtrlGrupoContab`) não retorna nada. O
[`Contab.dof`](CONTAB/Fontes/Contab.dof) também não traz `CMCAFObj50`. Portanto **a Contabilidade não conhece o
CAF**: ela recebe os lançamentos do CAF como recebe os de qualquer outro módulo de origem (ver seção 5).

```mermaid
flowchart LR
  subgraph AreaContabilidade["Área de negócio: Contabilidade (fluxograma)"]
    CAFexe["Caf.exe<br/>CAF/Fontes/Caf.dpr"] --> CAFbpl["CMCAFObj50.bpl<br/>CMCAFOBJ50"]
    CONTABexe["Contab.exe<br/>CONTAB/Fontes/Contab.dpr"] --> CTBbpl["CMContabObj50.bpl<br/>CMCONTABOBJ50"]
    CAFbpl -- "requires (I1)<br/>TCtrlCAFxContab (I3)" --> CTBbpl
  end
  CTBbpl --> GLOBAL["CmGlobalObj50.bpl (Global CM)"]
  CTBbpl --> BACK["CmBack50.bpl"]
```

---

## 2. Como ler as evidências (método)

A suíte PLANUS é Delphi 5. As relações entre módulos aparecem em quatro tipos de artefato. Todos são citados
ao longo do documento:

| Tipo de evidência | Onde | O que prova |
|---|---|---|
| **`requires` de pacote** | `*.dpk` (ex.: `CMCAFObj50.dpk`) | Uma BPL de negócio depende de outra em tempo de compilação |
| **Runtime packages do executável** | `Packages=` do `*.dof` de cada sistema | As BPLs carregadas pelo `.exe` |
| **`uses` de units** | `*.pas` | Uma tela ou controlador chama a classe de outro módulo (ex.: `uCtrlLancamento` da Contabilidade) |
| **Tabelas compartilhadas** | SQL em `*.pas` / `*.dfm` e `__SCRIPTS__/` | Integração por banco (Oracle, esquema `CM`) |

Os grupos de build mostram as camadas: [`1-BPL.Padrao.bpg`](1-BPL.Padrao.bpg) (framework/componentes CM),
[`2-BPL.Negocio.bpg`](2-BPL.Negocio.bpg) (BPLs de negócio compartilhadas) e [`3-Sistemas.bpg`](3-Sistemas.bpg)
(executáveis). As pastas `Migração NEXUS/` e `Módulos Contab-Emprestimo/` são **cópias** de código para escopos
de migração (PFC-75 e PFC-84/85). As evidências deste documento citam sempre a pasta original da raiz.

---

## 3. Mapeamento dos itens PLANUS Delphi (vermelhos) × repositório

Os 11 quadros vermelhos dos módulos de negócio listados no card. "Contratos e Projetos" é **um único quadro** no
fluxograma e um único sistema no repositório (título "Contratos e Projetos"). Por isso o card cita 12 nomes, mas
são 11 itens. Os 11 foram localizados; nenhum ficou como "não localizado".

| # | Item do fluxograma | Módulo de negócio (agrupamento) | Pasta(s) do repositório (programa + BPL) | Finalidade (uma frase) | Situação |
|---|---|---|---|---|---|
| 1 | **Contab** | Contabilidade | [`CONTAB/`](CONTAB) (`Contab.dpr`, "Contabilidade") + [`CMCONTABOBJ50/`](CMCONTABOBJ50) | Escrituração contábil: plano de contas, períodos/exercícios, lançamentos, integração das planilhas vindas dos módulos de origem, balancetes e exportação contábil. | Localizado |
| 2 | **CAF** | Contabilidade | [`CAF/`](CAF) (`Caf.dpr`, "Ativo Fixo"; variante [`CAFMT/`](CAFMT)) + [`CMCAFOBJ50/`](CMCAFOBJ50) | Controle do ativo imobilizado (bens, grupos, depreciação, correção, baixa, obras) com contabilização automática no CONTAB. | Localizado |
| 3 | **Impostos** | Tributário | [`IRRF/`](IRRF) (`Impostos.dpr`, "Impostos e Tributos") + [`CMIRRFOBJ50/`](CMIRRFOBJ50) | Retenção e recolhimento de tributos (IRRF, DARF, DCTF, informe de rendimentos, SPED) sobre pagamentos, folha e títulos. | Localizado |
| 4 | **CFINAN** | Financeiro | [`CFINAN/`](CFINAN) (`CFINAN.dpr`, "Controle Financeiro") + [`CMCFINANOBJ50/`](CMCFINANOBJ50) | Fluxo de caixa previsto/realizado/orçado e movimentação financeira (bancos, rateios), com reflexo contábil. | Localizado |
| 5 | **CAP** | Financeiro | [`CPAGAR/`](CPAGAR) (`FontesMT/ContasaPagar.dpr`, "Contas a Pagar") + [`CMCAPCAROBJ50/`](CMCAPCAROBJ50), [`CMCAPCARUTILOBJ50/`](CMCAPCARUTILOBJ50) | Títulos a pagar (documentos, baixas, impostos retidos) e sua contabilização. | Localizado |
| 6 | **CAR** | Financeiro | [`CRECEBER/`](CRECEBER) (`FontesMT/ContasaReceber.dpr`, "Contas a Receber") + `CMCAPCAROBJ50/`, `CMCAPCARUTILOBJ50/` | Títulos a receber, recebimentos e exportação dos lançamentos para a Contabilidade. | Localizado |
| 7 | **Alienação** | Investimento | [`ALIENACAO/`](ALIENACAO) (`Alienacao.dpr`, "Alienação") + [`CMIMOBILIARIOOBJ50/`](CMIMOBILIARIOOBJ50) | Venda financiada de imóveis (contratos, amortização, repactuação, baixa) com integração contábil e financeira. | Localizado |
| 8 | **Investimob** | Investimento | [`INVESTIMOB/`](INVESTIMOB) (`InvestImob.dpr`, "Investimentos Imobiliários") + `CMIMOBILIARIOOBJ50/` | Carteira de imóveis como investimento (aquisição, reavaliação, desmembramento, saldos contábeis por imóvel). | Localizado |
| 9 | **Adminmob** | Investimento | [`ADMINIMOB/`](ADMINIMOB) (`AdminImob.dpr`, "Administração Imobiliária") + `CMIMOBILIARIOOBJ50/` | Administração de imóveis locados (contratos de aluguel, folha de aluguel, recebimentos, rescisões). | Localizado |
| 10 | **RH (Planus)** | RH | Família `MOD*` + BPLs de RH: [`MODBAS/`](MODBAS) ("RH - Módulo Básico"), [`MODFOL/`](MODFOL) ("Folha de Pagamento"), [`MODCES/`](MODCES), [`MODBEN/`](MODBEN), [`MODTRN/`](MODTRN), [`MODAVA/`](MODAVA), [`MODRES/`](MODRES), [`MODASM/`](MODASM), [`MODCON/`](MODCON), [`MODACESSO/`](MODACESSO), [`MODAUTO/`](MODAUTO), [`MODATN/`](MODATN); BPLs [`CMRHOBJ50/`](CMRHOBJ50), [`CMRHOBJUTIL50/`](CMRHOBJUTIL50), [`CMCOMPORH/`](CMCOMPORH), [`CMMTSOBJRH/`](CMMTSOBJRH); casca [`SRHCS/`](SRHCS) (`SrhCs.dpr`, "Recursos Humanos") | Gestão de pessoal da FUNCEF como empregadora (cadastro, folha de pagamento, cargos e salários, benefícios, treinamento, medicina do trabalho, contencioso trabalhista, ponto). | Localizado |
| 11 | **Contratos e Projetos** | Compras | [`CONTRATO/`](CONTRATO) (`contrato.dpr`, "Contratos e Projetos") | Contratos com fornecedores e projetos: geração de contrato, medições, rateio por contas orçamentárias, com geração de títulos a pagar e lançamentos. | Localizado |

**Item vermelho fora dos módulos de negócio:** o bloco **Empréstimo** (lado direito do fluxograma) também é PLANUS
Delphi: [`EMPRESTIMO/`](EMPRESTIMO) (`emprestimo.dpr`) + [`EMPRESTIMOBPL/`](EMPRESTIMOBPL) (BPLs `CMObjetosEP50`,
`CMIntegraEP50`, `CMExecEP50`). Ele se integra à Contabilidade pelo mesmo mecanismo
(`EMPRESTIMOBPL/Integra/Source/UIntegraEmptmo.pas` usa `uCtrlLancamento`/`PLANILHA`, linhas 278–470).

**Módulos de negócio do fluxograma sem item vermelho:** Atuarial, Jurídico, GED/Infra e Orçamento. O repositório,
porém, tem programas Delphi ligados a algumas dessas áreas, que não aparecem como quadro no fluxograma:
[`PROJETOATUARIAL/`](PROJETOATUARIAL) (Atuarial), [`PROCJUD/`](PROCJUD) e [`SISTJURCONS/`](SISTJURCONS)
(Jurídico) e [`ORCAMENTO/`](ORCAMENTO) + [`CMPLANEORCOBJ50/`](CMPLANEORCOBJ50) (Orçamento). Ver seção 6.

---

## 4. Bloco "Comuns"

**Confirmação da hipótese do solicitante:** os quatro itens vermelhos do bloco "Comuns" são **dependências
compartilhadas**, mas de dois tipos diferentes:

* **Global CM** e **Regra de Negócio** são compartilhados **em código**: cada um tem uma BPL que os outros módulos
  carregam em tempo de execução, além de um executável de manutenção.
* **Param Prev** e **RelatóriosCM** são compartilhados **por dados/cadastro**: são executáveis de configuração
  cujas tabelas os outros módulos leem. Ainda assim, cada um tem pontos de código reaproveitados por outros módulos.

| Item | Pasta(s) | Finalidade | Dependência compartilhada? | Exemplos de módulos que o utilizam (evidência) |
|---|---|---|---|---|
| **Param Prev** | [`PARAMPREV/`](PARAMPREV) (`ParamPrev.dpr`, "Parametrização Previdenciária"); objetos em [`CM/CMADMPREV/`](CM/CMADMPREV) (BPL `CMAdmPrev`) e `CM/CMPrevMT50` | Cadastro dos parâmetros previdenciários: planos (`PLANPREV`), patrocinadoras, contribuições e benefícios por plano/patrocinadora (`CONTPLANPATRO`, `BENEFPLANPATRO`), reservas, calendário, reajustes. Inclui a **parametrização contábil e financeira** da previdência (tela `FCadIntegracaoPREV`, contas contábeis de contribuição/benefício/provisão de perdas). | **Sim, por dados.** Os módulos previdenciários leem as tabelas que o ParamPrev mantém e carregam a mesma BPL `CMAdmPrev`. O ParamPrev, por sua vez, depende de `CMContabObj50` e `CMCapCarObj50` para escolher contas contábeis e tipos de desembolso. | `CONTPLANPATRO` é lido em [`FOLHA/`](FOLHA) (9 arquivos), [`CONTRIBUICAOPREV/`](CONTRIBUICAOPREV) (7) e `CM/CMADMPREV` (8). `PLANPREV` é lido também por [`EMPRESTIMO/`](EMPRESTIMO) (77 arquivos) e [`BENEFICIOPREV/`](BENEFICIOPREV) (48). BPL `CMAdmPrev` nos `.dof` de `FOLHA`, `CONTRIBUICAOPREV`, `BENEFICIOPREV`, `CADASTROPREV`, `IRRF`. [`PARAMPREV/Fontes/ParamPrev.dof`](PARAMPREV/Fontes/ParamPrev.dof): `CMContabObj50`, `CMCapCarObj50`. |
| **Global CM** | [`GLOBALCM/`](GLOBALCM) (`FONTES/GlobalCM.dpr`, "GlobalCM") + BPL [`CMGLOBALOBJ50/`](CMGLOBALOBJ50) (`CmGlobalObj50.dpk`) | Cadastros corporativos usados por toda a suíte: moedas e cotações, centros de custo e de responsabilidade, país/estado/cidade, feriados, tipos de operação, atividades/projetos, fornecedores/clientes, bancos/agências, patrocinadora, plano previdenciário × contábil (`uCtrlPlanPrevContabil`), módulos/programas/segurança, log de tabelas. | **Sim, em código (BPL base).** `CmGlobalObj50` é exigido pelas BPLs de negócio mais importantes: `CMContabObj50` (`requires CmCompo50, CmGlobalObj50, CmBack50`), `CMCfinanObj50`, `CMIRRFobj50` e `CMImobiliarioObj50`. Assim, todo sistema que carrega a BPL contábil carrega também o Global CM. | Direto nos `.dof` de `IRRF`, `CFINAN`, `CPAGAR`, `CRECEBER`, `ALIENACAO`, `INVESTIMOB`, `FOLHA`, `RELATORIOSCM`, `MODBAS`. Units `uCtrlCentroCusto`/`uCtrlMoeda`/`uCtrlCotacaoMoeda`/`uCtrlParamGlobal` usadas em `CONTAB` (5 arquivos), `CAF` (9), `CMCAFOBJ50` (6), `ADMINIMOB` (9), `CMIMOBILIARIOOBJ50` (14), `ORCAMENTO` (11), `ALMOXARIFADO` (14). |
| **RelatóriosCM** | [`RELATORIOSCM/`](RELATORIOSCM) (`RelatoriosCm.dpr`, "Gerador de Relatórios, Consultas e Gráficos") + BPL [`CMRELATORIOOBJ50/`](CMRELATORIOOBJ50) (`CmRelatorioObj50.dpk`: `uCtrlDdTable`, `uCtrlDdField`, `uCtrlDataview`, `uCtrlGrupoRelatorio`) | Gerador de relatórios, consultas, gráficos e etiquetas do usuário final sobre um dicionário de dados (tabelas/campos) e *dataviews*; permite transferir, exportar e importar relatórios. | **Sim, de uso mais restrito.** É uma ferramenta transversal (o usuário monta relatórios sobre as tabelas de qualquer módulo). Os *dataviews* e o dicionário também são lidos em código por alguns módulos. | BPL `CmRelatorioObj50` no [`Impostos.dof`](IRRF/Fontes/Impostos.dof). Units `uDbDataView`/`uCtrlCadTipoCriterioRat` em [`CONTRATO/DbObjects/uDbDataView.pas`](CONTRATO/DbObjects/uDbDataView.pas), [`CMCAPCAROBJ50/DbObjects/uDbDataView.pas`](CMCAPCAROBJ50/DbObjects/uDbDataView.pas) e [`ORCAMENTO/CtrlObjects/uCtrlVinculaOrcadoContabil.pas`](ORCAMENTO/CtrlObjects/uCtrlVinculaOrcadoContabil.pas). |
| **Regra de Negócio** | [`REGRA/`](REGRA) (`Regra.dpr`, "Regras de Negócio": editor de fórmulas, grupos/tipos de regra, dicionário de dados, tabelas genéricas) + [`EXECUTAREGRA/`](EXECUTAREGRA) (`ExecutaRegra.dpr`, executor) + motor em [`CM/Regra/`](CM/Regra) (BPL `CMRegra50`: `URegra`, `uFormulas`, `UCalcIrrf`, `uFuncoesRegra`) e [`CM/RegraMT/`](CM/RegraMT) (BPL `CMRegra50MT`: `uCtrlRegra`, `uFormulasAtuariaisMT`) | Motor de regras parametrizáveis: fórmulas de cálculo (contribuição, benefício, IR, dias úteis, atuariais) cadastradas no banco e avaliadas em tempo de execução pelos módulos. | **Sim, em código (a dependência mais espalhada).** `CMRegra50` aparece nos runtime packages de quase todos os executáveis de negócio. | `CMRegra50` nos `.dof` de `CONTAB`, `CPAGAR`, `CRECEBER`, `ALIENACAO`, `INVESTIMOB`, `ADMINIMOB`, `CONTRATO`, `PARAMPREV`, `FOLHA`, `EMPRESTIMO` e de todos os `MOD*` de RH. `CMRegra50MT` em `CMImobiliarioObj50.dpk` e `CmRHObj50.dpk` (`requires`). Unit `URegra` usada em `INVESTIMENTOS` (29 arquivos), `ASSISTENCIAL` (23), `CADASTROPREV` (13), `EMPRESTIMO` (10), `FOLHA` (6). **Na Contabilidade**, `CONTAB` publica o objeto COM [`CONTAB/Fontes/CMContabRegra.pas`](CONTAB/Fontes/CMContabRegra.pas) (`TCMContabRegra`: `SaldoConta`, `ProvaCredor`, `ProvaDevedor`, `ProvaZero`), que as regras usam para conferir saldos contábeis (tela [`CONTAB/FontesMT/fConfereRegraMT.pas`](CONTAB/FontesMT/fConfereRegraMT.pas), "Consistência de Regras"). |

Os itens cinza e rosa do bloco "Comuns" (Central de Notificações, Autenticador, Autorizador, Carimbo do Tempo)
estão classificados na seção 6.

---

## 5. Relacionamento da Contabilidade com os demais módulos

### 5.1 Padrão de integração: "planilha contábil"

Não existe uma interface de integração específica para cada módulo. Todos os módulos de origem usam a
**mesma API da BPL contábil `CMContabObj50`**:

1. o módulo de origem chama `TCtrlLancamento.InsereLancaContab(cTipoLanc, IdEmpresa, iModuloOrigem, …)`
   ([`CMCONTABOBJ50/CtrlObjects/uCtrlLancamento.pas`](CMCONTABOBJ50/CtrlObjects/uCtrlLancamento.pas)). O
   lançamento fica gravado na tabela `PLANILHA` (planilha contábil) com o **módulo de origem**;
2. antes disso, o módulo confere se o período está aberto (`uCtrlPeriodo`) e busca a conta contábil
   parametrizada (`uCtrlContaContabil` / `uCtrlPlanoConta`);
3. a Contabilidade efetiva as planilhas nas telas
   [`CONTAB/FontesMT/FIntegraPlanilhasMT.pas`](CONTAB/FontesMT/FIntegraPlanilhasMT.pas) ("Integração por
   Planilhas", filtro **"Sistema de Origem"**) e
   [`CONTAB/FontesMT/FIntegraDiasMT.pas`](CONTAB/FontesMT/FIntegraDiasMT.pas) ("Integração por Data");
4. o estorno e a exclusão também passam pela API (`EstornaLancaContab`, `ExcluiLancaContab`), sempre com o
   `iModuloOrigem`.

Na prática, a **BPL `CMContabObj50` é ela própria uma dependência compartilhada**, embora não esteja no bloco
"Comuns" do fluxograma. A unit `uCtrlLancamento` é referenciada por mais de 30 pastas do repositório (por exemplo
`CFINAN`, `CPAGAR`, `IRRF`, `ALIENACAO`, `ADMINIMOB`, `CMIMOBILIARIOOBJ50`, `CMRHOBJ50`, `FOLHA`,
`CONTRIBUICAOPREV`, `BENEFICIOPREV`, `EMPRESTIMOBPL`, `CONTRATO`, `COMPRAS2000`, `ALMOX&COMPRAS`).

### 5.2 Matriz de relacionamento (Contabilidade × módulos de negócio × "Comuns")

Sentido da seta: **A → B** = A depende de B / A envia dados para B.

| Módulo de negócio (fluxograma) | Sistema / pasta | Relação com a Contabilidade | Evidência no repositório |
|---|---|---|---|
| **Contabilidade** | CAF → CONTAB | Contabiliza eventos patrimoniais; usa parâmetros "CAF x Contab"; concilia saldos | `CMCAFObj50.dpk` `requires CMContabObj50`; `CMCAFOBJ50/CtrlObjetos/uCtrlCafxContab.pas` l.70 (`uCtrlLancamento, uCtrlPeriodo, uCtrlContaContabil`) e l.446 (`planilha`) — ver 1.2 |
| **Tributário** | Impostos (`IRRF`) → CONTAB, CAP | Contabiliza retenções/DARF e lança documentos no CAP | [`CMIRRFOBJ50/Package/CMIRRFobj50.dpk`](CMIRRFOBJ50/Package/CMIRRFobj50.dpk): `requires CmGlobalObj50, CMCapCarObj50, CMContabObj50, CmBack50`; [`IRRF/CtrlObjects/uCtrlLancDocCapCarIR.pas`](IRRF/CtrlObjects/uCtrlLancDocCapCarIR.pas) l.13–14 (`uCtrlDocumento`, `uCtrlLancamento`), l.509 (`planilha`) |
| **Financeiro** | CFINAN → CONTAB | Movimentação financeira gera lançamentos | [`CMCFINANOBJ50/Package/CMCfinanObj50.dpk`](CMCFINANOBJ50/Package/CMCfinanObj50.dpk): `requires CMContabObj50, CmGlobalObj50`; [`CFINAN/CtrlObjects/uCtrlMovimFinanc.pas`](CFINAN/CtrlObjects/uCtrlMovimFinanc.pas) l.68 (`uCtrlLancamento`) |
| **Financeiro** | CAP (`CPAGAR`) → CONTAB, CFINAN, Impostos | Processa a contabilização de títulos e baixas | [`CMCAPCAROBJ50/Package/CMCapCarObj50.dpk`](CMCAPCAROBJ50/Package/CMCapCarObj50.dpk): `requires CMContabObj50, …, CMPlaneOrcObj50, CMCfinanObj50`; [`CPAGAR/CtrlObjects/uCtrlProcessaContab.pas`](CPAGAR/CtrlObjects/uCtrlProcessaContab.pas) (`planilha`, l.18–95; `uCtrlPeriodo`, l.203); `ContasaPagar.dpr` usa unit de `..\..\IRRF\Fontes` |
| **Financeiro** | CAR (`CRECEBER`) → CONTAB | Exporta lançamentos por lote contábil | [`CRECEBER/FontesMT/FExportaLancMT.pas`](CRECEBER/FontesMT/FExportaLancMT.pas) l.17 (`uCtrlLoteexportactb`, a classe de lote de exportação de `CMCONTABOBJ50`); `ContasaReceber.dof`: `CMContabOBJ50` |
| **Investimento** | Alienação / Investimob / Adminmob → CONTAB, CAP, CAF | Todos via `CMImobiliarioObj50`, que gera lançamentos e títulos e reutiliza o cadastro de bens do CAF | [`CMIMOBILIARIOOBJ50/Packages/CMImobiliarioObj50.dpk`](CMIMOBILIARIOOBJ50/Packages/CMImobiliarioObj50.dpk): `requires CmGlobalObj50, CMContabObj50, CMCapCarObj50, CMRegra50MT, CMCAFObj50`; [`CMIMOBILIARIOOBJ50/CtrlObjects/uCtrlImobLancamento.pas`](CMIMOBILIARIOOBJ50/CtrlObjects/uCtrlImobLancamento.pas) l.27–29; [`ALIENACAO/Fontes/fExecIntegra.pas`](ALIENACAO/Fontes/fExecIntegra.pas) l.85 (`uCtrlLancamento`), l.743 (`planilha`); `InvestImob.dof`: `CMCAFObj50`; comentário em `uCtrlCafxContab.pas`: "fazer com que implementações do caf não influenciem no imobiliário" |
| **RH** | RH (Planus) → CONTAB, CAP | Integra a folha de pagamento à Contabilidade; o contencioso e a folha geram títulos no CAP | [`CMRHOBJUTIL50/CtrlObjetos/uCtrlIntegraContabRH.pas`](CMRHOBJUTIL50/CtrlObjetos/uCtrlIntegraContabRH.pas) (`VerificaPeriodoContabil`, `InserirLancamento`; l.6 `uCtrlLancamento, uCtrlPeriodo`; l.235 `Planilha`) e `uCtrlParamContabFolha.pas`; [`CMRHOBJ50/Package/CmRHObj50.dpk`](CMRHOBJ50/Package/CmRHObj50.dpk): `requires CmBack50, CMRegra50MT, CMCapCarObj50, …`; `.dof` de `MODFOL`/`MODCON`: `CMCapCarObj50`; [`MODBAS/FontesMT/fLancDocCapCar.pas`](MODBAS/FontesMT/fLancDocCapCar.pas). No CONTAB há ainda a importação de sistemas de RH externos: [`CONTAB/FontesMT/FImportaSRHMT.pas`](CONTAB/FontesMT/FImportaSRHMT.pas) ("Importação dos dados da SRH Plus") e [`FImportaRMMT.pas`](CONTAB/FontesMT/FImportaRMMT.pas) ("Importação dos dados da RM") |
| **Compras** | Contratos e Projetos (`CONTRATO`) → CONTAB, CAP, Orçamento | Medições geram documentos no CAP e lançamentos; rateio por contas orçamentárias | [`CONTRATO/CtrlObjects/uCtrlMedicao.pas`](CONTRATO/CtrlObjects/uCtrlMedicao.pas) l.332 (`uCtrlDocumento, uCtrlLancamento`); `contrato.dof`: `CMCapCarObj50`, `CMPlaneOrcObj50`, `CmCapCarUtilObj50` |
| Compras (fora do fluxograma) | `COMPRAS2000`, `ALMOX&COMPRAS` → CONTAB | Caixa pequeno e movimentação de almoxarifado | [`COMPRAS2000/fontesMT/FMTLancCaixaPeq.pas`](COMPRAS2000/fontesMT/FMTLancCaixaPeq.pas) l.62–63 (`uCtrlContaContabil`, `uCtrlLancamento`); [`ALMOX&COMPRAS/CtrlObjetos/uCtrlAtualizaMovimento.pas`](ALMOX%26COMPRAS/CtrlObjetos/uCtrlAtualizaMovimento.pas) l.6 (`uCtrlPeriodo`) |
| Empréstimo (bloco à direita) | `EMPRESTIMO`/`EMPRESTIMOBPL` → CONTAB | Contabiliza concessões e amortizações | [`EMPRESTIMOBPL/Integra/Source/UIntegraEmptmo.pas`](EMPRESTIMOBPL/Integra/Source/UIntegraEmptmo.pas) l.278, 379 (`planilha`), l.467–470 (`uCtrlDocumento`, `uCtrlLancamento`) |
| Previdenciário (Nexus) | `FOLHA`, `CONTRIBUICAOPREV`, `BENEFICIOPREV` → CONTAB, CAP | Contabilização da folha de benefícios e das contribuições, segundo o ParamPrev | [`FOLHA/Fontes/FLancContasPagar.pas`](FOLHA/Fontes/FLancContasPagar.pas) l.27 (`uCtrlDocumento, uCtrlLancamento`); `uCtrlLancamento` em `CONTRIBUICAOPREV` (11 arquivos) e `BENEFICIOPREV` (3) |
| **Comuns — Global CM** | CONTAB, CAF → Global CM | Moeda, centro de custo, módulo de origem, segurança e plano previdenciário × contábil | `CMContabObj50.dpk`: `requires CmCompo50, CmGlobalObj50, CmBack50` (todo usuário de `CMContabObj50` carrega `CmGlobalObj50`); `uCtrlCentroCusto`/`uCtrlMoeda` em `CAF` (9 arquivos) e `CONTAB` (5) |
| **Comuns — Param Prev** | Param Prev → CONTAB | Parametriza as contas contábeis da previdência usadas pela Folha/Contribuição na contabilização | [`PARAMPREV/Fontes/FCadIntegracaoPREV.pas`](PARAMPREV/Fontes/FCadIntegracaoPREV.pas) ("Parametrização contábil e financeira", abas `tbsContribContabil`, `tbsContabilProvisao`; lê `PLANOCONTA`); `ParamPrev.dof`: `CMContabObj50` |
| **Comuns — Regra de Negócio** | CONTAB ↔ Regra | CONTAB carrega o motor de regras e expõe saldos contábeis às regras de consistência | `Contab.dof`: `CMRegra50`; [`CONTAB/Fontes/CMContabRegra.pas`](CONTAB/Fontes/CMContabRegra.pas); [`CONTAB/FontesMT/fConfereRegraMT.pas`](CONTAB/FontesMT/fConfereRegraMT.pas) |
| **Comuns — RelatóriosCM** | RelatóriosCM ⇢ CONTAB (indireto) | Sem dependência de código direta com `CONTAB`/`CAF`. Atua sobre o dicionário de dados (relatórios ad hoc sobre as tabelas contábeis). O Orçamento usa dataviews para vincular orçado × contábil | `Contab.dof`/`Caf.dof` não têm `CmRelatorioObj50`; [`ORCAMENTO/CtrlObjects/uCtrlVinculaOrcadoContabil.pas`](ORCAMENTO/CtrlObjects/uCtrlVinculaOrcadoContabil.pas) usa units do RelatóriosCM |

### 5.3 Diagrama

```mermaid
flowchart TB
  classDef red fill:#c8102e,color:#fff,stroke:#7a0a1c;
  classDef bpl fill:#fde8ec,color:#000,stroke:#c8102e;
  classDef comum fill:#fff3cd,color:#000,stroke:#b38600;

  subgraph Contabilidade
    CONTAB[Contab]:::red
    CAF[CAF]:::red
  end
  CTB[(CMContabObj50<br/>API de lançamentos / PLANILHA)]:::bpl
  CONTAB --> CTB
  CAF -->|CMCAFObj50 requires| CTB

  IRRF[Impostos]:::red -->|CMIRRFobj50| CTB
  CFINAN[CFINAN]:::red -->|CMCfinanObj50| CTB
  CAP[CAP]:::red -->|CMCapCarObj50| CTB
  CAR[CAR]:::red -->|CMCapCarObj50 / lote export.| CTB
  CAP -->|requires| CFINAN
  IRRF -->|requires CMCapCarObj50| CAP

  subgraph Investimento
    ALI[Alienação]:::red
    INV[Investimob]:::red
    ADM[Adminmob]:::red
  end
  IMOB[(CMImobiliarioObj50)]:::bpl
  ALI --> IMOB
  INV --> IMOB
  ADM --> IMOB
  IMOB --> CTB
  IMOB --> CAP
  IMOB -->|requires CMCAFObj50| CAF

  RH[RH Planus<br/>MOD* + CmRHObj50]:::red -->|uCtrlIntegraContabRH| CTB
  RH -->|requires CMCapCarObj50| CAP
  CONTR[Contratos e Projetos]:::red -->|uCtrlMedicao| CTB
  CONTR --> CAP
  EMP[Empréstimo]:::red -->|UIntegraEmptmo| CTB

  subgraph Comuns
    GLOBAL[Global CM<br/>CmGlobalObj50]:::comum
    REGRA[Regra de Negócio<br/>CMRegra50 / CMRegra50MT]:::comum
    PARAM[Param Prev<br/>tabelas PLANPREV, CONTPLANPATRO…]:::comum
    RELAT[RelatóriosCM<br/>CmRelatorioObj50]:::comum
  end
  CTB -->|requires| GLOBAL
  CFINAN --> GLOBAL
  IRRF --> GLOBAL
  CONTAB -->|CMRegra50 + CMContabRegra| REGRA
  IMOB --> REGRA
  RH --> REGRA
  PARAM -->|parametriza contas| CTB
  IRRF -.->|CmRelatorioObj50| RELAT
```

---

## 6. Itens de outras cores do fluxograma

Critério: **"presente no repositório"** quando existe código-fonte do próprio sistema no repositório;
**"externo ao PLANUS Delphi / não localizado"** quando não há código do sistema. Neste caso, a coluna de
observação registra se o PLANUS apenas *integra-se* a ele (URL, view, campo).

### 6.1 Outros Legados (cinza)

| Item | Área | Classificação | Observação / evidência |
|---|---|---|---|
| Web Impostos | Tributário | Externo / não localizado | Nenhuma ocorrência no código. |
| Sped FUNCEF | Tributário | Externo / não localizado | Não há sistema "Sped FUNCEF" separado. Existe a funcionalidade SPED **dentro** do Impostos (`IRRF/`, 14 arquivos com "SPED"). |
| Portal Financeiro | Financeiro | Externo / não localizado | Só há integração por banco: [`__SCRIPTS__/2024/08/WO10944/WO10944_Script_DDL_01_VW_RelConciliaPlanusXPortalFinanceiro.sql`](__SCRIPTS__/2024/08/WO10944/WO10944_Script_DDL_01_VW_RelConciliaPlanusXPortalFinanceiro.sql) (view de conciliação Contas a Pagar "Planus X Portal Financeiro"). |
| SGCA | Atuarial | Externo / não localizado | As ocorrências encontradas são textos genéricos ou componentes de terceiros, não um sistema SGCA. |
| RH - Web | RH | Externo / não localizado | Existe o Delphi [`MODAUTO/`](MODAUTO) ("RH - Auto Atendimento"), que é PLANUS e não um sistema web. |
| Ponto Virtual | RH | Externo / não localizado | Existe o Delphi [`MODACESSO/`](MODACESSO) ("Controle de Ponto e Acesso"), que é PLANUS. |
| Votações FUNCEF | RH | Externo / não localizado | Nenhuma ocorrência. |
| Portal Fornecedores | Compras | Externo / não localizado | Nenhuma ocorrência. |
| FDO - Orçamento | Orçamento | Externo / não localizado | Não há sistema FDO. O orçamento do PLANUS está em [`ORCAMENTO/`](ORCAMENTO) + `CMPLANEORCOBJ50/` (Delphi, fora do fluxograma). |
| Central de Notificações | Comuns | Externo / não localizado | O PLANUS só chama a API: [`CM/Forms/Source/UAutorizacao.pas`](CM/Forms/Source/UAutorizacao.pas) (`PreparaNotificacao`, URL `…/api/centralnotificacao/EnviarNotificacao/Enviar`). |
| Autenticador | Comuns | Externo / não localizado | O serviço não está no repositório. A nova plataforma usa a biblioteca cliente `FUNCEF.Autenticacao` (Entra ID) em [`Funcef-kit/feeds/nuget-local/`](Funcef-kit/feeds/nuget-local), que é só o cliente. |
| Autorizador | Comuns | Externo / não localizado | Não há sistema "Autorizador" separado. A autorização do PLANUS é interna ao framework CM (`CM/Forms/Source/UAutorizacao.pas`, `FTelaAut`). |
| Web Empréstimo | Empréstimo | **Presente no repositório** (não Delphi) | [`FUNCEF.WebEmprestimo/`](FUNCEF.WebEmprestimo): solução .NET/C# (`FUNCEF.WebEmprestimo.sln`, projetos `Negocio`, `AcessoDados`, `Web`, `ServicosWeb`, `FUNCEF.Planus.WebEmprestimo.ObjetosNegocio`) sobre o mesmo Oracle; reimplementa regras do PLANUS (`Regra26919.cs`, `Regra26921.cs`). |
| APP FUNCEF | Suporte (topo) | Externo / não localizado | Nenhuma ocorrência relevante. |

### 6.2 Nova Plataforma (preto)

| Item | Classificação | Observação / evidência |
|---|---|---|
| Nexus — APIs Cadastro, Produto de Previdência, Arrecadação e Reserva, Benefício, Pagamento; Gerenciador de API; Sincronizador | Externo / não localizado | Não há código das APIs Nexus. A pasta [`Migração NEXUS/`](Migração%20NEXUS) é uma **cópia do código Delphi** (BENEFICIOPREV, FOLHA, CONTRIBUICAOPREV e dependências), usada para delimitar o escopo da migração (ver [`Migração NEXUS/INVENTARIO.md`](Migração%20NEXUS/INVENTARIO.md)), e não o sistema Nexus. O ferramental base da nova plataforma está em [`Funcef-kit/`](Funcef-kit) (templates .NET 10 / React e pacotes `FUNCEF.*`), e há uma POC de migração contábil em [`poc-contabil/`](poc-contabil) (cadastro de contas contábeis `FCadContasContabMT` → .NET 10 + React 19). |
| Portal de Auto Atendimento | Externo / não localizado (versão nova) | O portal da nova plataforma não está no repositório. Existe o auto-atendimento **legado Delphi** [`AUTOATENDIMENTO/`](AUTOATENDIMENTO) (`CMAutoAtendimentoObj50`, `CMWebComum50`, `GerenciaAA`, `AutoEmprestimo`), que faz parte do PLANUS. |

### 6.3 Pacotes / Terceiros (rosa)

| Item | Área | Classificação | Observação / evidência |
|---|---|---|---|
| Big Data Corp | Suporte | Externo / não localizado | Nenhuma ocorrência. |
| CRM VTIGER | Suporte | Externo / não localizado | Nenhuma ocorrência. |
| Carimbo do Tempo | Comuns | Externo / não localizado | Nenhuma ocorrência. |
| Elógica FH | Investimento | Externo / não localizado | Só ocorrências casuais em componentes de terceiros (`CM/ComponentesXT`). |
| SAS | Atuarial | Externo / não localizado | Só uma menção em comentário de `INVESTIMENTOS/FontesProducao/Investimentos.dpr`. |
| PROJURID / PROJURID PRIME / PROJURID WEB | Jurídico | Externo / não localizado | O PLANUS lê a view do PROJURID: [`IRRF/CtrlObjects/uCtrlGeraDCTF_Novo.pas`](IRRF/CtrlObjects/uCtrlGeraDCTF_Novo.pas) ("view VW_RELPROCJUDTOTAL do sistema PROJURID"). |
| Argo | Compras | Externo / não localizado | Ocorrências casuais em textos/DFMs, sem integração. |
| FUNCEF SUITE | GED/Infra | Externo / não localizado | Só um rótulo de relatório ("NUP / Funcef Suite") em `EMPRESTIMOBPL/Interface/Source/RContrato.pas`. |
| RFID | GED/Infra | Externo / não localizado | O CAF guarda o número da etiqueta RFID do bem (`CMCAFOBJ50/Source/fMTCadBem.pas`, `CAF/Fontes/fMTConsCadBens.pas`). Isso é um **ponto de contato com a Contabilidade/CAF**, mas o sistema de RFID não está no repositório. |
| Plano - SG Orçamentária | Orçamento | Externo / não localizado | Nenhuma ocorrência relevante. |

### 6.4 Elementos de infraestrutura

| Item | Classificação | Observação |
|---|---|---|
| ORACLE ("Compartilhamento de dados") | Presente (como banco compartilhado) | Todos os módulos PLANUS usam o mesmo Oracle (esquema `CM`, scripts em [`__SCRIPTS__/`](__SCRIPTS__)). A integração entre módulos é, na maior parte, **por tabela compartilhada** (`PLANILHA`, `LANCAMENTO`, `PLANPREV` …). |
| Data Lake / Analytics / Relatório / Evento / Fila | Externo / não localizado | Nenhum código no repositório. |

---

## 7. Conclusões e implicações para a migração

1. **CONTAB e CAF são sistemas distintos.** O CAF depende do CONTAB, e o contrário não acontece. O CAF não pode ser
   migrado sem a API de lançamentos/períodos/plano de contas do CONTAB (ou um substituto equivalente). O CONTAB
   pode ser migrado antes do CAF, desde que mantenha o contrato `PLANILHA`/`InsereLancaContab` para os módulos de
   origem.
2. **A Contabilidade é o destino comum.** Tributário, Financeiro (CFINAN/CAP/CAR), Investimento (via
   `CMImobiliarioObj50`), RH, Compras (Contratos), Empréstimo e Previdenciário geram lançamentos por meio de
   `CMContabObj50`. Ao migrar a Contabilidade é preciso manter (ou expor como serviço) essa API e a tabela
   `PLANILHA` com o campo de módulo de origem.
3. **O bloco "Comuns" é mesmo um conjunto de dependências compartilhadas.** Global CM (`CmGlobalObj50`) e Regra
   de Negócio (`CMRegra50`/`CMRegra50MT`) entram em quase todos os executáveis e precisam vir antes, ou junto, de
   qualquer módulo. Param Prev é dependência **de dados** dos módulos previdenciários (e parametriza contas
   contábeis). RelatóriosCM é uma ferramenta transversal de baixo acoplamento.
4. **Há dependências "escondidas" fora do bloco Comuns**: `CMContabObj50` (contábil), `CMCapCarObj50` (CAP/CAR,
   exigido por Impostos, RH, Imobiliário e Contratos), `CmBack50` e o framework CM (`1-BPL.Padrao.bpg`). Elas
   devem entrar no planejamento como itens compartilhados.
5. **As outras cores do fluxograma ficam, em geral, fora do PLANUS Delphi.** A única exceção com código no
   repositório é o **Web Empréstimo** (.NET). Os demais itens aparecem no máximo como pontos de integração (URL da
   Central de Notificações, views do Portal Financeiro e do PROJURID, campo RFID no CAF).

---

## 8. Apêndice — dependências de pacotes (runtime packages)

Extraído dos `requires` dos `.dpk` e da linha `Packages=` dos `.dof` (só pacotes `CM*`; os pacotes do framework
`CMAdd50`, `CmCompo50`, `CmOld50`, `CmBussines50`, `CmForms50` e `CMPrincipal50` foram omitidos quando não
acrescentam informação).

### 8.1 BPLs de negócio (`requires`)

| BPL | Pasta | `requires` (negócio) |
|---|---|---|
| CmGlobalObj50 | `CMGLOBALOBJ50/Package` | — (só framework: `vcl50`, `CmCompo50`, `CmForms50`) |
| CMContabObj50 | `CMCONTABOBJ50/Package` | `CmGlobalObj50`, `CmBack50` |
| CMCAFObj50 | `CMCAFOBJ50/Package` | `CMContabObj50` |
| CMCfinanObj50 | `CMCFINANOBJ50/Package` | `CMContabObj50`, `CmGlobalObj50` |
| CMCapCarObj50 | `CMCAPCAROBJ50/Package` | `CMContabObj50`, `CmBack50`, `CMPlaneOrcObj50`, `CMCfinanObj50` |
| CMIRRFobj50 | `CMIRRFOBJ50/Package` | `CmGlobalObj50`, `CMCapCarObj50`, `CMContabObj50`, `CmBack50` |
| CMImobiliarioObj50 | `CMIMOBILIARIOOBJ50/Packages` | `CmGlobalObj50`, `CMContabObj50`, `CMCapCarObj50`, `CMRegra50MT`, `CMCAFObj50` |
| CmRHObj50 | `CMRHOBJ50/Package` | `CmBack50`, `CMRegra50MT`, `CMCapCarObj50`, `CmIntBancoMT50`, `CMCompoRH` |
| CmRelatorioObj50 | `CMRELATORIOOBJ50/Package` | — (só framework) |

### 8.2 Executáveis (`.dof` → `Packages=`, pacotes de negócio)

| Executável | Pacotes de negócio carregados |
|---|---|
| Contab.exe | `CMRegra50`, `CMTotalPrev50`, `CMContabObj50`, `CMPlaneOrcObj50` |
| Caf.exe | `CmContabObj50`, `CMCAFObj50` |
| Impostos.exe | `CmGlobalObj50`, `CMFBCOMUM50`, `CMIntBancoMT50`, `CMCapCarObj50`, `CMPlaneOrcObj50`, `CMCfinanObj50`, `cmLivroObj50`, `CmRelatorioObj50`, `CMWebComum50`, `CMFBOBJ50`, `CMIRRFobj50`, `CMTotalPrev50`, `CMFolhaObjMT`, `CMAutoAtendimentoObj50`, `CMPrevMT50`, `CMCapCarUtilObj50` |
| CFINAN.exe | `CmBack50`, `CMGlobalObj50`, `CMCfinanObj50`, `CMCapCarObj50`, `CmIntBancoMT50` |
| ContasaPagar.exe | `CMRegra50`, `CMTotalPrev50`, `CmBack50`, `CmSql50`, `CMINTBANCOMT50`, `CmGlobalObj50`, `CMContabOBJ50`, `CMCapCarObj50`, `CMCapCarUtilObj50` |
| ContasaReceber.exe | `CMRegra50`, `CMTotalPrev50`, `CmBack50`, `CmSql50`, `CMINTBANCOMT50`, `CmGlobalObj50`, `CMContabOBJ50`, `CMCapCarObj50`, `CMCapCarUtilObj50` |
| Alienacao.exe | `CMRegra50`, `CmBack50`, `CmGlobalObj50`, `CmCapCarObj50`, `CMRegra50MT`, `CMImobiliarioObj50` |
| InvestImob.exe | `CMRegra50`, `CMTotalPrev50`, `CmBack50`, `CmGlobalObj50`, `CmCapCarObj50`, `CMImobiliarioObj50`, `CMCAFObj50` |
| AdminImob.exe | `CMRegra50`, `CMTotalPrev50`, `CmBack50`, `CMContabObj50`, `CmCapCarObj50`, `CMImobiliarioObj50`, `CMRegra50MT` |
| contrato.exe | `CMRegra50`, `CMTotalPrev50`, `CMCapCarObj50`, `CMPlaneOrcObj50`, `CmCapCarUtilObj50` |
| ModFol.exe / ModCon.exe (RH) | `CMRegra50`, `CmRHObj50`, `CMCapCarObj50` |
| ModBas.exe (RH) | `CMRegra50`, `CmGlobalObj50`, `CmRHObj50` |
| ModAtn.exe (RH) | `CMContabObj50`, `CMRegra50`, `CmCapCarObj50`, `CmRHObj50` |
| ParamPrev.exe | `CMRegra50`, `CmRegra50MT`, `CMTotalPrev50`, `CmBack50`, `CMAdmprev`, `CMCrypto`, `CMWebComum50`, `CMIntegraEP50`, `CMCapCarObj50`, `CMContabObj50`, `CMPrevMT50` |
| GlobalCM.exe | `CMRegra50`, `CMTotalPrev50`, `CmBack50`, `CmIntBancoMT50`, `CMGlobalObj50`, `CMFBCOMUM50`, `CMIRRFobj50` |
| RelatoriosCm.exe | `CMRegra50`, `CMTotalPrev50`, `CmBack50`, `CmIntBancoMT50`, `CMRegra50MT`, `CMFBCOMUM50`, `CmGlobalObj50`, `CmRelatorioObj50` |
| Regra.exe / ExecutaRegra.exe | `CMCrypto`, `CMResource50`, `CMFBCOMUM50`, `CmRad50` (motor compilado a partir de `CM\Regra` / `CM\RegraMT`) |
| emprestimo.exe | `CMRegra50`, `CMTotalPrev50`, `CmBack50`, `CMObjetosEP50`, `CmRegra50MT`, `CMIntegraEP50`, `CMExecEP50`, `CMIntBancoMT50`, `CMFBCOMUM50`, `CMIRRFobj50` |
| Folha.exe | `CMRegra50`, `CMRegra50MT`, `CMFBCOMUM50`, `CMFBOBJ50`, `CMIRRFobj50`, `CmGlobalObj50`, `CMTotalPrev50`, `CMIntBancoMT50`, `CMPrevMT50`, `CMFolhaObjMT`, `CmAdmPrev` |

Pastas e arquivos citados conferidos no repositório em 2026-12-16 (branch `incident/pfc-91`).
