# FUNCEF — Contagem WebEmprestimo — Prompts

> PFC-95 · atualizado no PFC-96 · Prompts prontos para uma execução de IA sobre o módulo FUNCEF.WebEmprestimo.
>
> - **Prompt 1** — contagem de pontos de função em **SFP (Simple Function Points, IFPUG)**.
> - **Prompt 2** — contagem de **linhas de código**, cada linha uma única vez.
>
> **Fonte de leitura (única fonte da verdade):** `Módulos Contab-Emprestimo\FUNCEF.WebEmprestimo`. Os prompts proíbem ler qualquer outra pasta de código; a única exceção é a pasta `docs1`.
>
> **Local de publicação:** `docs1/recontagem-emprestimo-contab/` — a página de Recontagem Emprestimo/Contab, cuja lista ganha 2 itens quando os prompts forem executados: **Web Empréstimo** (pontos de função) e **Quantidade de linhas — Web Emprestimo Contab**.
>
> Cada prompt é independente: copie todo o conteúdo do bloco correspondente e execute-o na raiz do repositório, sem ajustes. Este documento entrega apenas os prompts; a execução das contagens é uma etapa posterior.

## Sumário

1. [Tecnologias identificadas no módulo](#1-tecnologias-identificadas-no-módulo)
2. [Integrações e processos externos ao módulo](#2-integrações-e-processos-externos-ao-módulo)
3. [Prompt 1 — Contagem SFP](#prompt-1--contagem-sfp-do-funcefwebemprestimo)
4. [Prompt 2 — Contagem de linhas](#prompt-2--contagem-de-linhas-de-código-do-funcefwebemprestimo)
5. [Referências](#5-referências)

---

## 1. Tecnologias identificadas no módulo

Todas as tecnologias abaixo têm evidência dentro de `Módulos Contab-Emprestimo\FUNCEF.WebEmprestimo` (caminhos relativos a essa pasta). Os dois prompts repetem esta lista para orientar o que analisar e contar.

| # | Tecnologia | Evidência no módulo |
|---|---|---|
| T1 | **C# em .NET Framework 4.8** (1 projeto legado em 4.6) | 19 arquivos `.csproj`: 18 com `<TargetFrameworkVersion>v4.8`, 1 com `v4.6` (`FUNCEF.WebEmprestimo.Web/FUNCEF.Planus.WebEmprestimoOLD.Web.csproj`); 537 arquivos `.cs`; solução `FUNCEF.WebEmprestimo.sln` |
| T2 | **ASP.NET Web Forms** (páginas, master pages, controle de usuário, handler) | 76 `.aspx`, 5 `.master`/`.Master` (`FUNCEF.WebEmprestimo.Web/Paginas/Mestre/`), 1 `.ascx`, 1 `.ashx` (`Paginas/CicloNormal/Emprestimo/Progresso.ashx`), `Web.sitemap`, `Web.config` |
| T3 | **ASP.NET AJAX / AjaxControlToolkit** | `ScriptManager` e `UpdatePanel` nas páginas; `AjaxControlToolkit.dll` em `FUNCEF.WebEmprestimo.Bibliotecas/AjaxControlToolkit/` |
| T4 | **Serviços WCF** (`.svc`) | `FUNCEF.WebEmprestimo.ServicosWeb/ServicoConcessao.svc`, `ServicoContrato.svc`, `ServicoEstado.svc`, `ServicoMutuario.svc`; contratos (`[OperationContract]`) em `FUNCEF.WebEmprestimo.Servicos/IServico*.cs`; clientes em `FUNCEF.WebEmprestimo.Web.Proxies/` |
| T5 | **Serviço web ASMX** | `FUNCEF.WebEmprestimo.Conector/ConectorWeb.asmx` e `ConectorWeb.asmx.cs` (`[WebMethod]`) |
| T6 | **Banco de dados Oracle** (ODP.NET gerenciado) | `Oracle.ManagedDataAccess` referenciado nos `.csproj` e `providerName="Oracle.ManagedDataAccess.Client"` nos `.config`; `FUNCEF.WebEmprestimo.AcessoDados.Objetos/FabricaOracle.cs` |
| T7 | **Scripts SQL / PL/SQL** | 108 `.sql` em `FUNCEF.WebEmprestimo.AcessoDados.Objetos/Scripts/Procedures/` e `Scripts/Functions/` (`CREATE OR REPLACE PROCEDURE` / `FUNCTION`) |
| T8 | **Relatórios RDLC** (ReportViewer), incluindo boleto | 16 `.rdlc` (ex.: `FUNCEF.WebEmprestimo.Web/Boleto/BoletoEmprestimo.rdlc`, `Relatorio/Inadimplencia/RelatorioInadimplencia.rdlc`); DataSets `.xsd`; `Microsoft.ReportViewer.WebForms.dll` |
| T9 | **JavaScript e CSS** (com jQuery, jQuery UI e Popper.js de terceiros) | 25 `.js` e 21 `.css` em `FUNCEF.WebEmprestimo.Web/Scripts/` e `CssDinamico/` |
| T10 | **Microsoft Enterprise Library** (acesso a dados, exceções, log) | `FUNCEF.WebEmprestimo.Bibliotecas/EnterpriseLibrary/`; `Microsoft.Practices.EnterpriseLibrary.*.dll` nos `.csproj` |
| T11 | **Geração de documentos** (Aspose.Words, DocX, iTextSharp) | `Bibliotecas/Aspose.Words.dll`, `Bibliotecas/DocX.dll`; referências a `itextsharp.dll` nos `.csproj`; uso em páginas de impressão de contrato |
| T12 | **Projeto de testes** (Visual Studio) | `FUNCEF.WebEmprestimo.Testes/FUNCEF.Planus.WebEmprestimo.Testes.csproj` (contém apenas `Properties/AssemblyInfo.cs`; sem classes de teste) |
| T13 | **Scripts de instalação e diagnóstico** (Batch e PowerShell) | `InstallWeb.bat`, `InstallService.bat`, `InstallConector.bat`, `Variaveis*.bat`; `DiagnosticoIIS.ps1`, `DowngradeOracle.ps1`, `ValidarConfiguracao*.ps1` |

Composição da solução: `FUNCEF.WebEmprestimo.sln` referencia **14 projetos dentro** da pasta do módulo e **9 projetos fora** dela (`..\FUNCEF.GlobalWeb\*` e `..\FUNCEF.Planus\FUNCEF.Planus.Componentes`), cujo código-fonte **não está neste repositório**. Na pasta existem ainda 5 `.csproj` fora da solução: o projeto web "OLD" (v4.6), a cópia de `AcessoDados.Objetos` dentro de `FUNCEF.WebEmprestimo.Bibliotecas/` e três projetos avulsos de diagnóstico na raiz da pasta do módulo (`TesteOracle`, `TesteOracleComponentes`, `ExemploSolucaoOracle`).

## 2. Integrações e processos externos ao módulo

Candidatos ao mapeamento exigido pelo Prompt 1 (lista de partida — a execução deve confirmar e completar).

| # | Integração / processo externo | Sentido | Evidência no módulo | Observação para a contagem |
|---|---|---|---|---|
| E1 | **ServicosGlobalWeb — `ServicoAcesso.svc`** (controle de acesso) | consumida | Endpoints em `Web.config` (`…/ServicosGlobalWeb/ServicoAcesso.svc`); projetos `FUNCEF.Planus.GlobalWeb.*` referenciados pela `.sln` | Código-fonte do GlobalWeb ausente do repositório |
| E2 | **ServicosGlobalWeb — `ServicoSeguranca.svc`** (autenticação/segurança) | consumida | Endpoints em `Web.config` (`…/ServicosGlobalWeb/ServicoSeguranca.svc`) | Idem E1 |
| E3 | **GEDOC / Proton — `proton.asmx`** (assinatura de contrato) | consumida | `FUNCEF.WebEmprestimo.Web/Service References/ServicoAssinaturaContrato/`; endpoint `http://gedoc/proton.asmx`; uso em `Paginas/Tratamentos/Assinatura/Edicao.aspx.cs` | Contrato (WSDL/proxy) disponível; implementação não |
| E4 | **DataIntegration / ETL — `ServicoETLEnvio`** (envio de dados em lote) | consumida | `FUNCEF.WebEmprestimo.ServicosWeb/Service References/ServicoETLEnvio/`; endpoint `…/wsh/services/BatchServices/DataIntegration`; uso em `Paginas/CicloNormal/Envio/Visualizacao.aspx.cs` | Contrato disponível; workflows executados no servidor de ETL não |
| E5 | **CRM — `CRMService`** | consumida | `FUNCEF.WebEmprestimo.Web/CRMService/CRMService.cs` (HTTP/JSON, `appSettings["linkCRM"]`) | Arquivo presente em disco, mas **não incluído** em nenhum `.csproj` da solução — verificar se está ativo |
| E6 | **Banco Oracle compartilhado com o módulo EMPRESTIMO** (`CONTRATOEMPTMO`, `HISTMOVEMPTMO`, `INSCRICAOEMPTMO`, entre outras) | leitura e gravação | SQL em `FUNCEF.WebEmprestimo.AcessoDados.Objetos/*.cs` e `Scripts/` | EMPRESTIMO é o dono desses arquivos lógicos (`docs1/pontos-de-funcao/emprestimo.html`, AL-22, AL-23, AL-26); o Web Empréstimo deve **referenciá-los** |
| E7 | **Consumidores externos dos serviços do módulo** (`ServicoConcessao`, `ServicoContrato`, `ServicoEstado`, `ServicoMutuario`, `ConectorWeb.asmx`) | exposta | `.svc`/`.asmx` do módulo publicados em `…/ServicosWebEmprestimo/` | Consumidores ficam fora da pasta de leitura: identificar só pelo que a própria pasta e a `docs1` registram (ex.: `docs1/pontos-de-funcao/autoatendimento.html`); sem evidência, "não contado por falta de recursos/dados" |
| E8 | **Projetos externos referenciados pela solução** (`FUNCEF.GlobalWeb.*`, `FUNCEF.Planus.Componentes`) | dependência de código | Entradas `..\FUNCEF.GlobalWeb\…` e `..\FUNCEF.Planus\…` em `FUNCEF.WebEmprestimo.sln` | Fora da pasta do módulo e ausentes do repositório |
| E9 | **Serasa — remessa de arquivos** (negativação/inadimplência) | arquivo trocado | `FUNCEF.WebEmprestimo.Web/Paginas/Tratamentos/Serasa/` (`Listagem.aspx`, `DesfazerRemessa.aspx`, arquivos `ArquivosSerasa*.txt`) | Integração por arquivo, não citada no card; confirmar leiaute e sentido (remessa/retorno) no código |

---

## Prompt 1 — Contagem SFP do FUNCEF.WebEmprestimo

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo FUNCEF.WebEmprestimo (pasta
`Módulos Contab-Emprestimo\FUNCEF.WebEmprestimo`, a partir da raiz deste repositório) e
execute a contagem de pontos de função em SFP — Simple Function Points — usando como base
o padrão SFP do IFPUG mais atual. Trabalhe somente com evidência dessa pasta: não invente
funcionalidades, tabelas nem integrações. Responda em português do Brasil.

# FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
- ÚNICA FONTE DA VERDADE do código: a pasta
  `Módulos Contab-Emprestimo\FUNCEF.WebEmprestimo` e seus subdiretórios (em Linux/macOS o
  mesmo caminho se escreve `Módulos Contab-Emprestimo/FUNCEF.WebEmprestimo/`).
- É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
  repositório. Isso inclui a pasta `FUNCEF.WebEmprestimo/` que existe na raiz (cópia —
  não abra), as demais pastas de `Módulos Contab-Emprestimo\` (CONTAB, EMPRESTIMO, CM
  etc.), `AUTOATENDIMENTO` e qualquer outro módulo.
- ÚNICA EXCEÇÃO: a pasta `docs1`, usada para ler a metodologia, os modelos de página e as
  contagens já publicadas, e para gravar o resultado (seção 6).
- Se uma informação só existir fora dessas duas pastas, não a busque: registre o item
  como "não contado por falta de recursos/dados", com a justificativa.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 As fórmulas, os pesos e as regras de fronteira e de dupla contagem do projeto estão em
    `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo por inteiro. Na versão
    conhecida na redação deste prompt:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico; sem subtipos (EI/EO/EQ/ILF/EIF),
    sem complexidade (DET/FTR/RET) e sem fator de ajuste. Referências: IFPUG SFP e Roteiro
    de Métricas de Software do SISP v3.0.
1.2 REGRA DE ATUALIZAÇÃO: verifique se existe versão mais recente da metodologia do que a
    descrita em 1.1 — (a) no próprio `metodologia.html` (data de atualização, pesos,
    regras), (b) em outros arquivos de `docs1/pontos-de-funcao/` (por exemplo
    `auditoria-sfp.html` e páginas `recontagem-*.html`), (c) no manual de medição SFP
    vigente do IFPUG, se você tiver acesso a ele. HAVENDO VERSÃO MAIS RECENTE, ELA
    PREVALECE COMO PADRÃO: use as fórmulas, pesos e regras dela, e não os valores citados
    neste prompt.
1.3 Informe no resultado, de forma explícita: qual versão da metodologia foi usada (nome,
    versão/data e arquivo ou fonte), a fórmula e os pesos efetivamente aplicados, e se
    houve diferença em relação ao item 1.1. Se não foi possível consultar a fonte IFPUG
    externa, declare isso — não presuma.

# 2. ESCOPO E FRONTEIRA
2.1 Aplicação contada: FUNCEF.WebEmprestimo, canal web de empréstimo a participantes.
    Fronteira = pasta `Módulos Contab-Emprestimo\FUNCEF.WebEmprestimo`. Use
    `FUNCEF.WebEmprestimo.sln` (dentro dela) para decidir o que é código ativo
    (14 projetos dentro da pasta).
2.2 Fora da fronteira — e fora da leitura permitida: tudo o que está fora da pasta
    (núcleo Delphi 5, módulo EMPRESTIMO, AUTOATENDIMENTO etc.) e os 9 projetos
    `..\FUNCEF.GlobalWeb\*` e `..\FUNCEF.Planus\FUNCEF.Planus.Componentes` que a `.sln`
    referencia. Esses itens são conhecidos apenas pelo que a própria pasta registra sobre
    eles (`.sln`, `.config`, `Service References/`) e pelo que a `docs1` documenta.
2.3 Não conte como função: código morto ou fora da solução (projeto
    `FUNCEF.Planus.WebEmprestimoOLD.Web.csproj`, páginas `old-*`, arquivos avulsos de
    exemplo/diagnóstico na raiz da pasta do módulo como `TesteOracle*.cs`, `Exemplo*.cs`,
    `Regra269*.cs`,
    `Program.cs`, cópia de `AcessoDados.Objetos` dentro de
    `FUNCEF.WebEmprestimo.Bibliotecas/`), páginas de erro/mensagem/login sem regra de
    negócio própria, bibliotecas de terceiros, código gerado (`.designer.cs`,
    `Service References/*/Reference.cs`) e o projeto de testes. Liste o que foi excluído
    e o motivo.
2.4 SFP mede função, não tecnologia: página, classe, procedure, serviço ou relatório NÃO
    são unidades de contagem por si. Servem de evidência para localizar PE e AL.

# 3. TECNOLOGIAS DO MÓDULO — ONDE PROCURAR EVIDÊNCIA
Percorra todas as camadas abaixo; um mesmo processo costuma atravessar várias delas e deve
ser contado UMA vez.
- C# em .NET Framework 4.8 (1 projeto legado em 4.6): projetos `Negocio`, `ObjetosNegocio`,
  `Tipos`, `AcessoDados`, `AcessoDados.Objetos`, `Servicos`, `Servicos.Objetos`,
  `Web.Componentes`, `Web.Proxies`.
- ASP.NET Web Forms: páginas `.aspx` + code-behind `.aspx.cs`, master pages `.master`,
  controle `.ascx`, handler `.ashx`, menu em `Web.sitemap`
  (`FUNCEF.WebEmprestimo.Web/Paginas/`: CicloNormal [Emprestimo, Cancelamento, Envio],
  Consultas, Inadimplencia, Quitacao, Relatorios, Transacoes, Tratamentos, Popup).
  Com ASP.NET AJAX/AjaxControlToolkit (`UpdatePanel`): postbacks parciais e popups não são
  PE separados quando fazem parte do mesmo processo.
- Serviços WCF (`.svc`): `ServicoConcessao`, `ServicoContrato`, `ServicoEstado`,
  `ServicoMutuario` em `FUNCEF.WebEmprestimo.ServicosWeb/`, com contratos
  `[OperationContract]` em `FUNCEF.WebEmprestimo.Servicos/IServico*.cs`. Operação chamada
  apenas pelas páginas do próprio módulo é camada interna do mesmo PE; só é PE próprio se
  atender um consumidor fora da fronteira com função distinta.
- Serviço web ASMX: `FUNCEF.WebEmprestimo.Conector/ConectorWeb.asmx` (`[WebMethod]`).
- Banco Oracle (Oracle.ManagedDataAccess, Enterprise Library) e scripts SQL/PL-SQL
  (`FUNCEF.WebEmprestimo.AcessoDados.Objetos/Scripts/Procedures` e `/Functions`, e SQL
  embutido nas classes `Acesso*.cs`): fonte para identificar AL e comprovar
  INSERT/UPDATE/DELETE × SELECT.
- Relatórios RDLC/ReportViewer (boleto, inadimplência, demonstrativo de valor em aberto,
  renegociação, parcelas a quitar) e geração de documentos (Aspose.Words, DocX,
  iTextSharp — impressão de contrato): cada saída distinta para o usuário é candidata a
  PE; variantes "- Copia", "OLD", "teste" e duplicatas do mesmo relatório não.
- JavaScript e CSS: validação e apresentação em tela; não geram PE nem AL.
- Scripts Batch/PowerShell de instalação e diagnóstico e projeto de testes: não geram
  função.

# 4. REGRAS DE CONTAGEM
4.1 PE: menor atividade significativa para o usuário, completa em si, que leva dados ou
    controle para dentro ou para fora da fronteira. Conte cada PE uma única vez, ainda que
    apareça em várias páginas, serviços ou procedures. Incluir/alterar/excluir/consultar
    do mesmo objeto são PE distintos apenas quando forem funções distintas para o usuário,
    seguindo o mesmo critério usado em `docs1/pontos-de-funcao/emprestimo.html` e
    `autoatendimento.html`.
4.2 AL: grupo lógico de dados reconhecido pelo usuário, mantido ou apenas lido pela
    aplicação. Agrupe tabelas físicas em grupos lógicos; não conte tabela por tabela.
    Para cada AL informe "mantido" ou "referenciado" e a evidência.
4.3 DUPLA CONTAGEM COM O MÓDULO EMPRESTIMO: a metodologia define o EMPRESTIMO como dono dos
    dados de contrato de empréstimo (`CONTRATOEMPTMO`, `HISTMOVEMPTMO`, `INSCRICAOEMPTMO`
    — AL-22, AL-23 e AL-26 de `emprestimo.html`). O Web Empréstimo deve REFERENCIAR esses
    AL, e não criá-los de novo como AL próprios; a contratação feita pelo canal pode ser
    contada como PE do canal, sem novo AL. Aplique a regra de dupla contagem da versão da
    metodologia adotada no item 1 e quantifique o risco residual (a documentação estima
    até 3 AL / 21 SFP). Trate da mesma forma os dados de outros donos (por exemplo
    cadastro de pessoas/participantes).
4.4 Classifique cada elemento como COMPROVADO (evidência direta no código) ou INFERIDO
    (depende de validação com especialista de negócio) e cite arquivo(s) de evidência com
    caminho relativo a `Módulos Contab-Emprestimo\FUNCEF.WebEmprestimo`.

# 5. PROCESSOS E INTEGRAÇÕES EXTERNOS AO MÓDULO (obrigatório)
5.1 Mapeie TODOS os processos e integrações externos ao FUNCEF.WebEmprestimo: serviços e
    APIs de outros sistemas que o módulo consome, serviços que o módulo expõe a outros
    sistemas, bancos/tabelas de outros donos, arquivos trocados e dependências de código
    fora da pasta. Procure SOMENTE dentro da pasta do módulo: `Web.config`/`app.config`
    (endpoints `<client>`, `appSettings`, connection strings), pastas
    `Service References/`, `.wsdl`, `.svcmap`, entradas da `.sln` que apontam para fora da
    pasta, chamadas HTTP no código e SQL que acesse objetos de outros módulos. O outro
    lado de cada integração NÃO deve ser aberto no repositório; a `docs1` pode ser
    consultada para saber o que já está documentado sobre ele.
5.2 Lista de partida — confirme cada item e acrescente os que encontrar:
    a) ServicosGlobalWeb `ServicoAcesso.svc` (controle de acesso);
    b) ServicosGlobalWeb `ServicoSeguranca.svc` (autenticação/segurança);
    c) GEDOC/Proton `proton.asmx` — assinatura de contrato (Service Reference
       `ServicoAssinaturaContrato`);
    d) DataIntegration/ETL — Service Reference `ServicoETLEnvio`
       (`…/BatchServices/DataIntegration`), usada no envio;
    e) CRM — `FUNCEF.WebEmprestimo.Web/CRMService/CRMService.cs` (verifique se está
       incluído em algum `.csproj` ativo);
    f) banco Oracle compartilhado com o módulo EMPRESTIMO (tabelas de contrato de
       empréstimo) e com outros módulos donos de dados lidos pelo canal;
    g) consumidores externos de `ServicoConcessao`, `ServicoContrato`, `ServicoEstado`,
       `ServicoMutuario` e `ConectorWeb.asmx` — NÃO procure no código de outros módulos
       (leitura proibida); use só o que a pasta do módulo registra e o que a `docs1`
       documenta (por exemplo `docs1/pontos-de-funcao/autoatendimento.html`); sem
       evidência suficiente, marque "não contado por falta de recursos/dados";
    h) projetos `FUNCEF.GlobalWeb.*` e `FUNCEF.Planus.Componentes` referenciados pela
       solução;
    i) Serasa — remessa de arquivos gerada/desfeita em
       `FUNCEF.WebEmprestimo.Web/Paginas/Tratamentos/Serasa/` (troca de arquivos com
       entidade externa).
5.3 CONTE cada integração externa sempre que houver recursos e dados suficientes para isso
    (contrato, operações usadas, dados trafegados e ponto de chamada identificáveis no
    repositório). Regra: a chamada que cruza a fronteira é contada como PE do Web
    Empréstimo quando for uma função distinta para o usuário, ou como parte do PE que a
    dispara quando for apenas um passo dele; os dados mantidos pelo sistema externo e
    lidos/usados pelo módulo são AL referenciado, uma vez por grupo lógico. NÃO conte as
    funções internas do sistema externo.
5.4 Quando NÃO houver recursos ou dados suficientes (código-fonte ausente, contrato
    incompleto, endpoint sem uso comprovado, função executada só no sistema externo), NÃO
    estime: registre o item como "não contado por falta de recursos/dados" e escreva a
    justificativa — o que faltou e o que seria necessário para contar.
5.5 TODO item da lista deve terminar com exatamente uma das marcações:
    "contado" ou "não contado por falta de recursos/dados". Nenhum item pode ficar sem
    marcação.

# 6. RESULTADO ESPERADO
6.1 LOCAL DE PUBLICAÇÃO: grave um relatório único em
    `docs1/recontagem-emprestimo-contab/recontagem-webemprestimo.html` — a pasta da página
    "Recontagem Emprestimo/Contab". Não grave o relatório em nenhuma outra pasta.
6.2 MODELO DA PÁGINA DE DETALHE: `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html`
    (detalhe do item "Contabilidade"). Siga a mesma estrutura visual: `<header>` com
    selo, título e resumo; `<nav>` com o primeiro link voltando para `index.html`;
    seções `<section>` com `section-title`; folha de estilo `../assets/css/style.css`;
    `<footer>`. No selo e no rodapé escreva ".NET Framework 4.8" (o Web Empréstimo é o
    primeiro item não Delphi da página) e o card desta execução. Para critério de
    contagem, use como referência `docs1/pontos-de-funcao/emprestimo.html` e
    `autoatendimento.html`.
6.3 ITEM NA LISTA DA PÁGINA: em `docs1/recontagem-emprestimo-contab/index.html`, inclua
    1 item `<li>` na lista `<ul class="uc-list">`, logo depois do item "Empréstimo" e
    antes dos itens "Quantidade de linhas", no mesmo padrão do item "Contabilidade":
      <li><a href="recontagem-webemprestimo.html"><strong>Web Empréstimo</strong></a>
      <span class="uc-meta"><code>FUNCEF.WebEmprestimo</code> · Contagem <card da execução> ·
      <qtd> PE + <qtd> AL · <strong><total> SFP</strong></span>
      <span class="uc-meta"><descrição curta do que a página traz: inventário de PE e AL
      comprovados e inferidos, integrações externas, itens não contados e limites do
      escopo></span></li>
    Ou seja: nome com link que abre o detalhe, identificação do módulo, quantidade de PE
    e de AL, total em SFP em negrito e descrição curta. Números no formato brasileiro
    (ex.: 787,2). Os valores do item devem ser iguais aos do sumário do relatório.
    Inclua também, no `<nav>` da mesma página, o link
    `<a href="recontagem-webemprestimo.html">🌐 WEB EMPRÉSTIMO</a>` depois do link
    "💰 EMPRÉSTIMO".
6.4 NÃO ALTERE: os outros itens da lista e seus totais (inclusive o "Consolidado", que
    continua somando apenas CONTAB + EMPRÉSTIMO), os demais textos de `index.html`, as
    outras páginas da pasta e os totais das páginas dos outros módulos em
    `docs1/pontos-de-funcao/`. Se o item "Web Empréstimo" já existir na lista, atualize-o
    em vez de criar outro.
6.5 Seções obrigatórias do relatório:
 1. Metodologia utilizada — versão, fonte, fórmula e pesos aplicados; resultado da
    verificação do item 1.2.
 2. Escopo e fronteira — o que entrou, o que ficou fora e por quê; tecnologias analisadas.
 3. Sumário executivo — qtd. de PE, qtd. de AL, Total SFP e memória de cálculo.
 4. Inventário de PE — ID (PE-001…), descrição, evidência (arquivos), AL usados,
    COMPROVADO/INFERIDO.
 5. Inventário de AL — ID (AL-01…), grupo lógico, tabelas, mantido/referenciado, dono,
    evidência, COMPROVADO/INFERIDO.
 6. Processos e integrações externos ao FUNCEF.WebEmprestimo — tabela com as colunas:
    Item | Sistema externo | Sentido (consumida/exposta/dados) | Evidência |
    Situação ("contado" ou "não contado por falta de recursos/dados") |
    PE/AL correspondentes (se contado) | Justificativa (obrigatória se não contado).
 7. Fronteiras e dupla contagem — tratamento dado aos AL do EMPRESTIMO e risco residual
    em SFP.
 8. Pendências — itens INFERIDOS e dúvidas a validar com especialista de negócio.
 9. Itens excluídos da contagem e motivo.

# 7. VERIFICAÇÕES FINAIS (faça antes de responder)
- A soma do inventário bate com o sumário e com a fórmula da versão adotada.
- Nenhum PE ou AL repetido; nenhum AL do EMPRESTIMO contado como mantido sem justificativa.
- Todas as integrações do item 5.2, e as demais encontradas, constam na seção 6 com
  marcação e, quando não contadas, com justificativa.
- A versão da metodologia usada está declarada.
- Todo elemento tem arquivo de evidência existente em
  `Módulos Contab-Emprestimo\FUNCEF.WebEmprestimo`.
- Nenhum arquivo de fora de `Módulos Contab-Emprestimo\FUNCEF.WebEmprestimo` e de `docs1`
  foi lido — em especial, a pasta `FUNCEF.WebEmprestimo/` da raiz não foi aberta.
- O relatório está em `docs1/recontagem-emprestimo-contab/recontagem-webemprestimo.html`,
  a lista de `index.html` tem 1 item "Web Empréstimo" cujo link abre o relatório, com os
  mesmos PE, AL e SFP do sumário, e os demais itens da lista continuam iguais.
```

---

## Prompt 2 — Contagem de linhas de código do FUNCEF.WebEmprestimo

Copie todo o bloco abaixo.

```text
# TAREFA
Conte a quantidade de linhas de código do módulo FUNCEF.WebEmprestimo (pasta
`Módulos Contab-Emprestimo\FUNCEF.WebEmprestimo`, a partir da raiz deste repositório).
REGRA CENTRAL: cada linha é contada UMA ÚNICA VEZ — sem duplicidade de arquivos e sem
recontar linhas já contadas. Faça a contagem com um script determinístico e reexecutável
(não estime nem conte "de cabeça"). Responda em português do Brasil.

# FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
- ÚNICA FONTE DA VERDADE do código: a pasta
  `Módulos Contab-Emprestimo\FUNCEF.WebEmprestimo` e seus subdiretórios (em Linux/macOS o
  mesmo caminho se escreve `Módulos Contab-Emprestimo/FUNCEF.WebEmprestimo/`).
- É PROIBIDO ler, pesquisar, contar ou usar como referência qualquer outra pasta de
  código do repositório. Isso inclui a pasta `FUNCEF.WebEmprestimo/` que existe na raiz
  (cópia — não abra e não some), as demais pastas de `Módulos Contab-Emprestimo\`
  (CONTAB, EMPRESTIMO, CM etc.), os scripts de `docs/tools/` e qualquer outro módulo.
- ÚNICA EXCEÇÃO: a pasta `docs1`, usada para ler os modelos de página e as contagens já
  publicadas, e para gravar o resultado (seção 5).

# 1. ESCOPO
1.1 Percorra somente `Módulos Contab-Emprestimo\FUNCEF.WebEmprestimo` e seus
    subdiretórios. Não leia nem some nada de fora da pasta (cópia da raiz, núcleo
    Delphi 5, outros módulos, `..\FUNCEF.GlobalWeb\*`, `..\FUNCEF.Planus\*` referenciados
    pela `.sln`).
1.2 Não siga links simbólicos. Ignore `.git/`, `bin/`, `obj/`, `packages/`,
    `node_modules/`.

# 2. TECNOLOGIAS DO MÓDULO — O QUE É CÓDIGO
Conte como código os arquivos das tecnologias realmente usadas no módulo:
- C# (.NET Framework 4.8; 1 projeto legado em 4.6): `.cs`
- ASP.NET Web Forms: `.aspx`, `.master`, `.ascx`, `.ashx`, `.asax`
- Serviços WCF e serviço web ASMX: `.svc`, `.asmx` (e seus `.cs`)
- Oracle — scripts SQL/PL-SQL: `.sql`
- JavaScript e CSS: `.js`, `.css` (e `.ts`/`.htm`/`.html`, se houver)
- Scripts de instalação/diagnóstico: `.bat`, `.ps1`
Quadro complementar, FORA do total de código (artefatos declarativos): relatórios RDLC
(`.rdlc`), DataSets (`.xsd`), configuração (`.config`, `.pubxml`, `.json`, `.sitemap`),
projetos/solução (`.csproj`, `.sln`), contratos de serviço (`.wsdl`, `.disco`, `.svcmap`,
`.svcinfo`, `.datasource`). Informe arquivos e linhas, sem somar ao total geral.
Não conte: binários (`.dll`), imagens, `.map`, `.md`, `.txt`, `.backup`, `.gitignore`.
Toda extensão encontrada na pasta deve aparecer no resultado como incluída, complementar
ou excluída, com o motivo.

# 3. COMO EVITAR DUPLICIDADE (obrigatório)
3.1 Unidade de contagem = ARQUIVO FÍSICO em disco, e não projeto. Um arquivo referenciado
    por mais de um `.csproj` é contado uma vez. Casos conhecidos: `AssemblyInfoComum.cs`
    (vinculado por vários projetos) e os dois projetos da aplicação web
    (`FUNCEF.Planus.WebEmprestimo.Web.csproj` e `FUNCEF.Planus.WebEmprestimoOLD.Web.csproj`),
    que apontam para os mesmos arquivos.
3.2 Identifique cada arquivo pelo caminho real normalizado (sem diferença de
    maiúsculas/minúsculas, sem `..`). O mesmo caminho nunca entra duas vezes.
3.3 Arquivos com CONTEÚDO IDÊNTICO: calcule um hash (SHA-256) do conteúdo normalizado
    (quebras de linha CRLF/LF unificadas, BOM removido). Arquivos com o mesmo hash são
    contados uma única vez — mantenha o que pertence a um projeto ativo da solução (ou, em
    empate, o primeiro em ordem alfabética de caminho) e liste os demais como
    "duplicado de <caminho>", com zero linhas no total. Candidatos conhecidos: a cópia de
    `AcessoDados.Objetos` dentro de `FUNCEF.WebEmprestimo.Bibliotecas/`, cópias de
    bibliotecas JavaScript em `Scripts/`, `Scripts/esm/` e `Scripts/umd/`, arquivos
    "- Copia" e "OLD".
3.4 Cópias QUASE idênticas (conteúdo diferente, hash diferente) não são removidas
    automaticamente: são contadas, mas devem ser listadas à parte como "cópia divergente"
    com o arquivo de origem provável, para decisão do analista.
3.5 Cada linha física pertence a exatamente UMA classe: em branco, só comentário ou linha
    de código. Linha com código e comentário é linha de código. Em `.aspx`/`.master`/
    `.ascx`, a marcação e os blocos de script embutidos são contados no próprio arquivo,
    uma vez; nada é somado de novo em outra linguagem.
3.6 Cada arquivo pertence a exatamente UMA categoria da seção 4 e a exatamente UM projeto
    (o primeiro projeto da solução que o inclui; se nenhum, a pasta em que está).
3.7 Contagem anterior serve só de comparação de totais (seção 5.4, item 7): não some
    resultados antigos aos novos, não reaproveite totais parciais e não abra arquivos de
    fora da leitura permitida para consultá-la.

# 4. CATEGORIAS (mutuamente exclusivas)
Use `FUNCEF.WebEmprestimo.sln` e os `.csproj` para classificar:
 A. Código próprio ativo — incluído em projeto da solução, escrito pela equipe.
 B. Código gerado por ferramenta — `*.designer.cs`, `Service References/*/Reference.cs`,
    DataSets tipados, arquivos com cabeçalho `<auto-generated>`.
 C. Bibliotecas de terceiros em código-fonte — jQuery, jQuery UI, Popper.js,
    jquery.blockUI, color picker etc.; minificados (`*.min.js`, `*.min.css`) entram aqui,
    informados em linha separada.
 D. Fora da solução / legado — arquivos não incluídos em nenhum `.csproj` da solução,
    projeto web "OLD", páginas `old-*`, arquivos avulsos de exemplo/diagnóstico na raiz
    da pasta do módulo (`TesteOracle*.cs`, `Exemplo*.cs`, `Regra269*.cs`, `Program.cs`,
    `Demonstrativo*.cs`), cópia de `AcessoDados.Objetos` em `Bibliotecas`.
 E. Testes e scripts de instalação/diagnóstico — projeto `FUNCEF.WebEmprestimo.Testes`,
    `.bat`, `.ps1`.
Regra de precedência quando o arquivo couber em mais de uma: D, depois C, depois B,
depois E, depois A.

# 5. RESULTADO ESPERADO
5.1 LOCAL DE PUBLICAÇÃO — pasta `docs1/recontagem-emprestimo-contab/` (página
    "Recontagem Emprestimo/Contab"):
    - relatório: `docs1/recontagem-emprestimo-contab/quantidade-linhas-webemprestimo.html`
    - detalhe por arquivo:
      `docs1/recontagem-emprestimo-contab/quantidade-linhas-webemprestimo-arquivos.csv`
    Não grave relatório nem detalhe em nenhuma outra pasta. O script de contagem é
    ferramenta, não resultado: grave-o em `docs/tools/contagem_linhas_webemprestimo.py`
    (somente gravação — é proibido abrir os outros scripts dessa pasta); ele deve receber
    a pasta de origem e a pasta de saída e ler apenas a pasta de origem.
5.2 MODELO DA PÁGINA DE DETALHE: `docs1/recontagem-emprestimo-contab/quantidade-linhas-contab.html`
    (detalhe do item "Quantidade de linhas — Contab") e, para o CSV,
    `quantidade-linhas-contab-arquivos.csv` (separador `;`, uma linha de cabeçalho).
    Siga a mesma estrutura visual: `<header>` com selo, título
    "🧮 Quantidade de linhas — Web Emprestimo Contab" e resumo; `<nav>` com o primeiro
    link voltando para `index.html`; seções `<section>` com `section-title`; folha de
    estilo `../assets/css/style.css`; `<footer>`; e um link para baixar o CSV. No selo e
    no rodapé escreva ".NET Framework 4.8" (primeiro item não Delphi da página) e o card
    desta execução.
5.3 ITEM NA LISTA DA PÁGINA: em `docs1/recontagem-emprestimo-contab/index.html`, inclua
    1 item `<li>` no fim da lista `<ul class="uc-list">` (depois de "Quantidade de
    linhas — Emprestimo"), no mesmo padrão do item "Quantidade de linhas — Contab", com
    o nome exato "Quantidade de linhas — Web Emprestimo Contab":
      <li><a href="quantidade-linhas-webemprestimo.html"><strong>Quantidade de linhas —
      Web Emprestimo Contab</strong></a>
      <span class="uc-meta"><code>FUNCEF.WebEmprestimo</code> · <strong><total> linhas</strong>
      (<código> de código)</span>
      <span class="uc-meta">Linhas totais, brancos, comentários e código do módulo
      FUNCEF.WebEmprestimo (.NET Framework 4.8) na pasta Módulos Contab-Emprestimo, cada
      arquivo contado uma única vez (<card da execução>).</span></li>
    Onde <total> = linhas físicas dos arquivos contados nas categorias A a E e
    <código> = linhas de código dessas mesmas categorias (o TOTAL GERAL do item 1 de
    5.4). Números no formato brasileiro (ex.: 703.137) e iguais aos do relatório.
    Inclua também, no `<nav>` da mesma página, o link
    `<a href="quantidade-linhas-webemprestimo.html">🧮 Quantidade de linhas — Web Emprestimo Contab</a>`
    depois do link "🧮 Quantidade de linhas — Emprestimo".
    NÃO ALTERE os outros itens da lista e seus totais, os demais textos de `index.html`
    nem as outras páginas e CSVs da pasta. Se o item já existir, atualize-o em vez de
    criar outro.
5.4 O relatório deve trazer:
 1. TOTAL GERAL de linhas de código (soma das categorias A a E, cada linha uma única
    vez), com arquivos contados, linhas físicas, linhas em branco e linhas só de
    comentário.
 2. Subtotal por categoria (A–E), destacando o subtotal de "código próprio ativo" (A).
 3. Tabela por extensão/tecnologia e tabela por projeto.
 4. COMO A DUPLICIDADE FOI EVITADA: descrição das regras aplicadas (seção 3) e os números
    — arquivos em disco examinados, caminhos repetidos descartados, arquivos idênticos
    por hash descartados (lista com "duplicado de"), arquivos compartilhados entre
    projetos contados uma vez, cópias divergentes sinalizadas. Declare a verificação:
    "nº de caminhos únicos contados = nº de linhas do CSV" e "soma das categorias =
    total geral".
 5. Quadro complementar dos artefatos declarativos (fora do total).
 6. Extensões encontradas × tratamento dado (incluída, complementar, excluída) e motivo.
 7. Comparação com a contagem anterior (PFC-20), apenas pelos totais informados aqui:
    83.431 linhas efetivas em 604 arquivos, medidos na pasta `FUNCEF.WebEmprestimo/` da
    raiz. NÃO abra os arquivos daquela contagem (ficam fora da leitura permitida).
    Mostre a diferença em arquivos e em linhas e explique-a pelos critérios DESTA
    contagem (extensões incluídas, categorias, duplicados descartados); declare que os
    critérios da contagem anterior não foram consultados.
 8. Comando para reexecutar o script e data da execução.
CSV — uma linha por arquivo: caminho, projeto, extensão, categoria, linhas físicas, em
branco, comentário, código, hash, situação (contado / duplicado de <caminho> /
complementar / excluído) e motivo.

# 6. VERIFICAÇÕES FINAIS (faça antes de responder)
- Nenhum caminho e nenhum hash aparecem duas vezes entre os arquivos contados.
- Físicas = em branco + comentário + código, por arquivo e no total.
- Soma por categoria = soma por extensão = soma por projeto = total geral.
- Nenhum arquivo de código de fora de `Módulos Contab-Emprestimo\FUNCEF.WebEmprestimo`
  foi lido ou contado — em especial, a pasta `FUNCEF.WebEmprestimo/` da raiz não foi
  aberta; fora dela, só a pasta `docs1` foi consultada.
- Executar o script duas vezes produz o mesmo resultado.
- O relatório e o CSV estão em `docs1/recontagem-emprestimo-contab/`, a lista de
  `index.html` tem 1 item "Quantidade de linhas — Web Emprestimo Contab" cujo link abre
  o relatório, com os mesmos totais do relatório, e os demais itens continuam iguais.
```

---

## 5. Referências

| Documento | Uso |
|---|---|
| `docs1/pontos-de-funcao/metodologia.html` | Metodologia SFP vigente no projeto: Total SFP = (PE × 4,6) + (AL × 7); IFPUG SFP e Roteiro SISP v3.0; regras de fronteira e dupla contagem; registra o FUNCEF.WebEmprestimo como "gravação — ainda não contado" |
| `docs1/pontos-de-funcao/emprestimo.html` | Contagem do módulo EMPRESTIMO (176 PE, 68 AL, 1.285,6 SFP), dono dos dados de contrato de empréstimo |
| `docs1/pontos-de-funcao/autoatendimento.html` | Contagem de outro canal web de empréstimo; modelo de formato e de tratamento de fronteira |
| `Módulos Contab-Emprestimo\FUNCEF.WebEmprestimo` | Pasta de código segregada — única fonte de leitura dos dois prompts |
| `docs1/recontagem-emprestimo-contab/index.html` | Página de destino (Recontagem Emprestimo/Contab); a lista recebe os 2 itens do Web Empréstimo na execução dos prompts |
| `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` | Modelo da página de detalhe de pontos de função (item "Contabilidade") |
| `docs1/recontagem-emprestimo-contab/quantidade-linhas-contab.html` e `quantidade-linhas-contab-arquivos.csv` | Modelo da página de detalhe e do CSV da quantidade de linhas (item "Quantidade de linhas — Contab") |
| `docs/contagem-linha-emprestimo.md` / `.csv`, `docs/tools/contagem_dotnet48_emprestimo.py` | Contagem de linhas anterior (PFC-20): 83.431 linhas efetivas em 604 arquivos, medidos na pasta da raiz. **Não são lidos pelos prompts** — o Prompt 2 usa apenas esses dois totais para comparação |
| `docs/system-overview.html`, `docs/dotnet-versions.html` | Visão geral do sistema e versões .NET (contexto deste documento; não são lidos pelos prompts) |

**Observações**

- Local do documento: o card não define a pasta; foi adotada `docs/`, junto à documentação existente (a confirmar com o solicitante).
- Os números de arquivos citados na seção 1 foram levantados no repositório na data de criação deste documento (2026-12-18) e servem de evidência das tecnologias, não de resultado de contagem.
- PFC-96 — fonte de leitura: o repositório tem duas cópias do Web Empréstimo (`FUNCEF.WebEmprestimo/` na raiz e `Módulos Contab-Emprestimo\FUNCEF.WebEmprestimo`). Em 2026-12-18 as duas foram comparadas arquivo a arquivo e estavam idênticas, por isso as tabelas das seções 1 e 2 valem para a pasta segregada sem alteração de números. Os prompts leem somente a pasta segregada.
- PFC-96 — publicação: os prompts gravam em `docs1/recontagem-emprestimo-contab/` (`recontagem-webemprestimo.html`, `quantidade-linhas-webemprestimo.html` e `quantidade-linhas-webemprestimo-arquivos.csv`). Esta história não altera nenhum arquivo dessa pasta; os 2 itens da lista passam a existir quando os prompts forem executados. O item "Consolidado" continua somando apenas CONTAB + EMPRÉSTIMO.
- PFC-96 — decisões adotadas, a confirmar com o solicitante: (a) nome do item de pontos de função: "Web Empréstimo"; (b) nome do item de linhas mantido literal como no card: "Quantidade de linhas — Web Emprestimo Contab"; (c) a busca de consumidores dos serviços em outros módulos (ex.: `AUTOATENDIMENTO`) foi limitada ao que a pasta segregada e a `docs1` registram; (d) a comparação com o PFC-20 usa só os totais citados no prompt, sem abrir os arquivos daquela contagem; (e) o script de contagem de linhas continua sendo gravado em `docs/tools/` (somente gravação), como os scripts das contagens de Contab e Empréstimo.
