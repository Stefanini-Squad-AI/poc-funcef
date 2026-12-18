# FUNCEF — Contagem WebEmprestimo — Prompts

> PFC-95 · Prompts prontos para uma execução de IA sobre o módulo `FUNCEF.WebEmprestimo/`.
>
> - **Prompt 1** — contagem de pontos de função em **SFP (Simple Function Points, IFPUG)**.
> - **Prompt 2** — contagem de **linhas de código**, cada linha uma única vez.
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

Todas as tecnologias abaixo têm evidência dentro de `FUNCEF.WebEmprestimo/` (caminhos relativos a essa pasta). Os dois prompts repetem esta lista para orientar o que analisar e contar.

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

Composição da solução: `FUNCEF.WebEmprestimo.sln` referencia **14 projetos dentro** da pasta do módulo e **9 projetos fora** dela (`..\FUNCEF.GlobalWeb\*` e `..\FUNCEF.Planus\FUNCEF.Planus.Componentes`), cujo código-fonte **não está neste repositório**. Na pasta existem ainda 5 `.csproj` fora da solução: o projeto web "OLD" (v4.6), a cópia de `AcessoDados.Objetos` dentro de `FUNCEF.WebEmprestimo.Bibliotecas/` e três projetos avulsos de diagnóstico na raiz (`TesteOracle`, `TesteOracleComponentes`, `ExemploSolucaoOracle`).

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
| E7 | **Consumidores externos dos serviços do módulo** (`ServicoConcessao`, `ServicoContrato`, `ServicoEstado`, `ServicoMutuario`, `ConectorWeb.asmx`) | exposta | `.svc`/`.asmx` do módulo publicados em `…/ServicosWebEmprestimo/` | Identificar quem consome fora do módulo (ex.: `AUTOATENDIMENTO`, outros sistemas) |
| E8 | **Projetos externos referenciados pela solução** (`FUNCEF.GlobalWeb.*`, `FUNCEF.Planus.Componentes`) | dependência de código | Entradas `..\FUNCEF.GlobalWeb\…` e `..\FUNCEF.Planus\…` em `FUNCEF.WebEmprestimo.sln` | Fora da pasta do módulo e ausentes do repositório |
| E9 | **Serasa — remessa de arquivos** (negativação/inadimplência) | arquivo trocado | `FUNCEF.WebEmprestimo.Web/Paginas/Tratamentos/Serasa/` (`Listagem.aspx`, `DesfazerRemessa.aspx`, arquivos `ArquivosSerasa*.txt`) | Integração por arquivo, não citada no card; confirmar leiaute e sentido (remessa/retorno) no código |

---

## Prompt 1 — Contagem SFP do FUNCEF.WebEmprestimo

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo FUNCEF.WebEmprestimo (pasta `FUNCEF.WebEmprestimo/`, na raiz deste
repositório) e execute a contagem de pontos de função em SFP — Simple Function Points —
usando como base o padrão SFP do IFPUG mais atual. Trabalhe somente com evidência do
repositório: não invente funcionalidades, tabelas nem integrações. Responda em português
do Brasil.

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
    Fronteira = pasta `FUNCEF.WebEmprestimo/`. Use `FUNCEF.WebEmprestimo.sln` para decidir
    o que é código ativo (14 projetos dentro da pasta).
2.2 Fora da fronteira: tudo o que está fora da pasta (núcleo Delphi 5, módulo EMPRESTIMO,
    AUTOATENDIMENTO etc.) e os 9 projetos `..\FUNCEF.GlobalWeb\*` e
    `..\FUNCEF.Planus\FUNCEF.Planus.Componentes` que a `.sln` referencia.
2.3 Não conte como função: código morto ou fora da solução (projeto
    `FUNCEF.Planus.WebEmprestimoOLD.Web.csproj`, páginas `old-*`, arquivos avulsos de
    exemplo/diagnóstico na raiz como `TesteOracle*.cs`, `Exemplo*.cs`, `Regra269*.cs`,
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
    caminho relativo a `FUNCEF.WebEmprestimo/`.

# 5. PROCESSOS E INTEGRAÇÕES EXTERNOS AO MÓDULO (obrigatório)
5.1 Mapeie TODOS os processos e integrações externos ao FUNCEF.WebEmprestimo: serviços e
    APIs de outros sistemas que o módulo consome, serviços que o módulo expõe a outros
    sistemas, bancos/tabelas de outros donos, arquivos trocados e dependências de código
    fora da pasta. Procure em: `Web.config`/`app.config` (endpoints `<client>`,
    `appSettings`, connection strings), pastas `Service References/`, `.wsdl`, `.svcmap`,
    projetos referenciados pela `.sln` fora da pasta, chamadas HTTP no código e SQL que
    acesse objetos de outros módulos.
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
       `ServicoMutuario` e `ConectorWeb.asmx` (procure no restante do repositório, por
       exemplo em `AUTOATENDIMENTO`);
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
Entregue um relatório único, no mesmo formato das páginas de `docs1/pontos-de-funcao/`
(use `emprestimo.html` e `autoatendimento.html` como modelo), gravado em
`docs1/pontos-de-funcao/webemprestimo.html`, sem alterar os totais das páginas dos outros
módulos. Seções obrigatórias:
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
- Todo elemento tem arquivo de evidência existente no repositório.
```

---

## Prompt 2 — Contagem de linhas de código do FUNCEF.WebEmprestimo

Copie todo o bloco abaixo.

```text
# TAREFA
Conte a quantidade de linhas de código do módulo FUNCEF.WebEmprestimo (pasta
`FUNCEF.WebEmprestimo/`, na raiz deste repositório). REGRA CENTRAL: cada linha é contada
UMA ÚNICA VEZ — sem duplicidade de arquivos e sem recontar linhas já contadas. Faça a
contagem com um script determinístico e reexecutável (não estime nem conte "de cabeça").
Responda em português do Brasil.

# 1. ESCOPO
1.1 Percorra somente `FUNCEF.WebEmprestimo/` e seus subdiretórios. Não leia nem some nada
    de fora da pasta (núcleo Delphi 5, outros módulos, `..\FUNCEF.GlobalWeb\*`,
    `..\FUNCEF.Planus\*` referenciados pela `.sln`).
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
3.7 Se existir contagem anterior, ela serve só de comparação: não some resultados antigos
    aos novos nem reaproveite totais parciais.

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
    (`TesteOracle*.cs`, `Exemplo*.cs`, `Regra269*.cs`, `Program.cs`,
    `Demonstrativo*.cs`), cópia de `AcessoDados.Objetos` em `Bibliotecas`.
 E. Testes e scripts de instalação/diagnóstico — projeto `FUNCEF.WebEmprestimo.Testes`,
    `.bat`, `.ps1`.
Regra de precedência quando o arquivo couber em mais de uma: D, depois C, depois B,
depois E, depois A.

# 5. RESULTADO ESPERADO
Grave o relatório em `docs/contagem-linhas-webemprestimo.md`, o detalhe por arquivo em
`docs/contagem-linhas-webemprestimo.csv` e o script em `docs/tools/`. O relatório deve
trazer:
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
 7. Comparação com a contagem anterior (PFC-20): `docs/contagem-linha-emprestimo.md`
    registrou 83.431 linhas efetivas em 604 arquivos (critérios em
    `docs/tools/contagem_dotnet48_emprestimo.py`). Explique as diferenças por critério
    (extensões, categorias, duplicados).
 8. Comando para reexecutar o script e data da execução.
CSV — uma linha por arquivo: caminho, projeto, extensão, categoria, linhas físicas, em
branco, comentário, código, hash, situação (contado / duplicado de <caminho> /
complementar / excluído) e motivo.

# 6. VERIFICAÇÕES FINAIS (faça antes de responder)
- Nenhum caminho e nenhum hash aparecem duas vezes entre os arquivos contados.
- Físicas = em branco + comentário + código, por arquivo e no total.
- Soma por categoria = soma por extensão = soma por projeto = total geral.
- Nenhum arquivo de fora de `FUNCEF.WebEmprestimo/` foi lido.
- Executar o script duas vezes produz o mesmo resultado.
```

---

## 5. Referências

| Documento | Uso |
|---|---|
| `docs1/pontos-de-funcao/metodologia.html` | Metodologia SFP vigente no projeto: Total SFP = (PE × 4,6) + (AL × 7); IFPUG SFP e Roteiro SISP v3.0; regras de fronteira e dupla contagem; registra o FUNCEF.WebEmprestimo como "gravação — ainda não contado" |
| `docs1/pontos-de-funcao/emprestimo.html` | Contagem do módulo EMPRESTIMO (176 PE, 68 AL, 1.285,6 SFP), dono dos dados de contrato de empréstimo |
| `docs1/pontos-de-funcao/autoatendimento.html` | Contagem de outro canal web de empréstimo; modelo de formato e de tratamento de fronteira |
| `docs/contagem-linha-emprestimo.md` / `.csv` | Contagem de linhas anterior do módulo (PFC-20): 83.431 linhas efetivas em 604 arquivos |
| `docs/tools/contagem_dotnet48_emprestimo.py` | Ferramenta e critérios da contagem anterior |
| `docs/system-overview.html`, `docs/dotnet-versions.html` | Visão geral do sistema e versões .NET |

**Observações**

- Local do documento: o card não define a pasta; foi adotada `docs/`, junto à documentação existente (a confirmar com o solicitante).
- Os números de arquivos citados na seção 1 foram levantados no repositório na data de criação deste documento (2026-12-18) e servem de evidência das tecnologias, não de resultado de contagem.
