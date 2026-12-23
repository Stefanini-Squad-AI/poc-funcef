# FUNCEF — Recontagem SFP de 10 módulos legados — Prompts de execução

> PFC-120 · Prompts prontos para execução paralela e isolada de IA sobre dez módulos do
> sistema legado (mais nove submódulos de RH), para recontar o tamanho funcional em
> SFP (Simple Function Points, IFPUG) aplicando o critério de granularidade descrito na
> seção 3 de cada prompt: operações de um mesmo CRUD (incluir, editar, visualizar,
> excluir, listar) e fluxos de negócio distintos de uma mesma funcionalidade (ex.:
> conceder vs. renovar) devem ser contados como Processos Elementares (PE) separados.
>
> **Por que esta recontagem existe:** contagens anteriores de parte dos 44 módulos do
> sistema podem ter agrupado em um único PE operações de CRUD ou fluxos de negócio que o
> método SFP exige contar em separado (ver o exemplo "Contractor Management" do manual
> SFP V2.2 e o exemplo "Conceder/Renovar empréstimo" já documentado neste repositório,
> ambos citados na seção 3 de cada prompt abaixo).
>
> **Fonte de leitura (regra comum a todos os prompts):** a pasta do módulo e as
> dependências diretas listadas na seção 2.2 de cada prompt, mais a pasta `docs1` (única
> exceção). É proibido ler as pastas `Módulos Contab-Emprestimo` e `Migração NEXUS`, e
> qualquer outro módulo do sistema não citado como dependência direta.
>
> **Local de publicação:** cada prompt grava o resultado exclusivamente em
> `docs1/pontos-de-funcao/<modulo>.html` — a página HTML do próprio módulo. Nenhum prompt
> altera a descrição textual do módulo na listagem de
> `docs1/pontos-de-funcao/index.html`, nem o arquivo
> `docs1/recontagem-emprestimo-contab/index.html` (frente de trabalho paralela — alterá-lo
> geraria conflito de merge entre as execuções em paralelo desta lista).
>
> Cada prompt é independente e autossuficiente: copie todo o conteúdo do bloco
> correspondente e execute-o na raiz do repositório, sem ajustes.

## Sumário

1. [CAF — Ativo Fixo](#prompt--caf-ativo-fixo)
2. [IRRF — Imposto de Renda Retido na Fonte](#prompt--irrf-imposto-de-renda-retido-na-fonte)
3. [CFINAN — Contabilidade Financeira](#prompt--cfinan-contabilidade-financeira)
4. [CAP — Contas a Pagar](#prompt--cap-contas-a-pagar)
5. [CAR — Contas a Receber](#prompt--car-contas-a-receber)
6. [ALIENAÇÃO — Alienação de Bens](#prompt--alienação-alienação-de-bens)
7. [INVESTIMOB — Investimentos Imobiliários](#prompt--investimob-investimentos-imobiliários)
8. [ADMINIMOB — Administração Imobiliária](#prompt--adminimob-administração-imobiliária)
9. [RH — Módulo Básico (MODBAS)](#prompt--rh-módulo-básico-modbas)
10. [CONTRATOS E PROJETOS — Contratos (CONTRATO)](#prompt--contratos-e-projetos-contratos-contrato)
11. [RH / MODACESSO — Controle de Acesso/Ponto](#prompt--rh--modacesso-controle-de-acessoponto)
12. [RH / MODBEN — Benefícios RH](#prompt--rh--modben-benefícios-rh)
13. [RH / MODCES — Cargos e Salários](#prompt--rh--modces-cargos-e-salários)
14. [RH / MODAVA — Avaliação de Desempenho](#prompt--rh--modava-avaliação-de-desempenho)
15. [RH / MODRES — Recrutamento e Seleção](#prompt--rh--modres-recrutamento-e-seleção)
16. [RH / MODTRN — Treinamento](#prompt--rh--modtrn-treinamento)
17. [RH / MODASM — Assiduidade/Movimentação](#prompt--rh--modasm-assiduidademovimentação)
18. [RH / MODAUTO — Gestão de Frota/Automóveis](#prompt--rh--modauto-gestão-de-frotaautomóveis)
19. [RH / MODCON — Contencioso RH](#prompt--rh--modcon-contencioso-rh)
20. [RH / MODFOL — Folha de Pagamento](#prompt--rh--modfol-folha-de-pagamento)

Observações de escopo registradas durante a elaboração destes prompts:

- **CONTRATOS E PROJETOS:** não existe um módulo "Projetos" separado na documentação
  funcional nem no código deste repositório. O prompt 10 trata "CONTRATOS E PROJETOS" como
  o módulo `CONTRATO` (`contrato.html`) já existente — se a execução encontrar, dentro da
  própria pasta `CONTRATO`, uma capacidade de "projetos" distinta de "contratos", ela deve
  ser contada ali mesmo, sem criar um módulo novo.
- **CAP e CAR:** interpretados como Contas a Pagar (`CPAGAR`) e Contas a Receber
  (`CRECEBER`), respectivamente, conforme a terminologia usada nas próprias páginas do
  sistema.
- **RH:** o prompt 9 ("RH") cobre o módulo básico de RH (`MODBAS`). Os demais submódulos de
  RH têm prompt individual nos itens 11 a 19; a Folha de Pagamento RH/`MODFOL` (não
  confundir com a pasta `FOLHA` de benefícios previdenciários) tem prompt dedicado no
  item 20, com listagem em `docs1/pontos-de-funcao/planus-delphi.html`.

---

## Prompt 1 — Ativo Fixo (CAF)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo Ativo Fixo (CAF) (pasta `CAF`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: Ativo Fixo (CAF). Fronteira = pasta `CAF` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `CAF` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5 — formulários, componentes e relatórios-base)
      - CMCAFOBJ50 (biblioteca de objetos de negócio e acesso a dados do próprio CAF)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta.
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/caf.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/index.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    CAF é referenciado por INVESTIMOB para bens do ativo fixo imobilizado (ex.: BEM, GRUPO, CONJUNTO, LOCALIZACAO), conforme docs1/pontos-de-funcao/metodologia.html (seção de dupla contagem). Ao recontar, mantenha CAF como dono desses AL e não resubtraia nem duplique o que já está documentado como referenciado em outros módulos.

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/caf.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/index.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/caf.html` registra hoje 66 PE + 59 AL = 716,6 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "Controle do ativo fixo: bens, grupos e classes, localizações, movimentações (transferência, baixa, saída temporária), depreciação multi-taxa, reavaliação, obras, inventário de bens, fechamento e contabilização."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. Cada operação de CRUD sobre bens, grupos/classes e localizações (incluir, editar, consultar, excluir, listar) deve ser avaliada como PE potencialmente separado — não presuma que 'Cadastro de Bens' é 1 único PE.
2. Movimentações (transferência, baixa, saída temporária) são fluxos de negócio distintos entre si: cada tipo de movimentação com efeito e regra própria é candidato a PE individual, mesmo quando compartilham a mesma tela de lançamento.
3. Depreciação multi-taxa, reavaliação e fechamento/contabilização costumam ser processos em lote (cálculo + geração de lançamento): confirme se há sub-fluxos com objetivo de negócio distinto (ex.: calcular vs. efetivar vs. estornar) antes de decidir se é 1 ou mais PE.

```

---

## Prompt 2 — IRRF (Imposto de Renda Retido na Fonte)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo IRRF (Imposto de Renda Retido na Fonte) (pasta `IRRF`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: IRRF (Imposto de Renda Retido na Fonte). Fronteira = pasta `IRRF` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `IRRF` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5 — formulários, componentes e relatórios-base)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta.
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/irrf.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/index.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    IRRF é referenciado por CPAGAR (lê UFuncoesUteisIR.pas do IRRF) e por outros módulos previdenciários (HISTRUBSAL de FOLHA). Não conte como mantidos no IRRF arquivos lógicos cuja manutenção pertence a outro módulo — apenas o que o IRRF efetivamente grava.

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/irrf.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/index.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/irrf.html` registra hoje 65 PE + 52 AL = 663,0 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "Cálculo, retenção e postagem de IRRF — tabelas de IR progressiva/regressiva, geração de DARF/GPS/DARM/DIRF/DCTF/GFIP/DPREV/DACON/DIPJ/SPED, informe de rendimentos."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. As gerações de arquivo/obrigação acessória (DARF, GPS, DARM, DIRF, DCTF, GFIP, DPREV, DACON, DIPJ, SPED) costumam ser tratadas como um único menu, mas cada geração atende a uma obrigação legal distinta com layout, periodicidade e regra de cálculo próprios: avalie cada uma como PE candidato a contagem individual, em vez de agrupar todas como 'gerar arquivos fiscais'.
2. CRUD de tabelas de IR (progressiva/regressiva) e de parâmetros de cálculo deve ser decomposto por operação (incluir, editar, consultar, excluir, listar), não tratado como 1 PE por tabela.
3. Cálculo, retenção e postagem (lançamento contábil) do IRRF podem ser 3 fluxos de negócio distintos dentro da mesma jornada — confirme se há decisão/ação separada do usuário para cada etapa antes de contar como 1 único PE.

```

---

## Prompt 3 — Contabilidade Financeira (CFINAN)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo Contabilidade Financeira (CFINAN) (pasta `CFINAN`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: Contabilidade Financeira (CFINAN). Fronteira = pasta `CFINAN` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `CFINAN` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5 — formulários, componentes e relatórios-base)
      - CMIMOBILIARIOOBJ50 (biblioteca de objetos do domínio imobiliário — CFINAN usa uCtrlImobLancamento.pas, uCtrlImobSegregacao.pas e uDbImobSegregacao.pas desta biblioteca)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta.
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/cfinan.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/index.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    PORTADORCONTA e MOVIMFINANC são de propriedade de CFINAN, mas CPAGAR e CRECEBER também abrem/gravam essas telas via biblioteca compartilhada (CMCAPCAROBJ50) — ver docs1/pontos-de-funcao/metodologia.html, seção de dupla contagem. Conte esses AL apenas em CFINAN (dono); não os recrie em CPAGAR/CRECEBER.

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/cfinan.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/index.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/cfinan.html` registra hoje 65 PE + 46 AL = 621,0 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "Movimento financeiro, transferências, conciliação bancária e de tarifas, bloqueios judiciais, disponibilidade, fluxo de caixa orçado/real e contabilização via CONTAB."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. CRUD de bancos/agências/contas bancárias (PORTADORCONTA) e de movimento financeiro deve ser decomposto por operação — incluir, editar, consultar, excluir, listar — mesmo quando a tela é compartilhada com CPAGAR.
2. Conciliação bancária, conciliação de tarifas e disponibilidade são três capacidades de negócio distintas que costumam aparecer juntas no menu 'Conciliação' — avalie cada uma como PE candidato separado.
3. Fluxo de caixa orçado vs. fluxo de caixa real são dois processos com fonte de dado e objetivo de negócio diferentes (um lê ORCAMENTO, outro lê o movimento realizado): não agrupe como um único PE 'fluxo de caixa'.

```

---

## Prompt 4 — Contas a Pagar (CAP / CPAGAR)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo Contas a Pagar (CAP / CPAGAR) (pasta `CPAGAR`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: Contas a Pagar (CAP / CPAGAR). Fronteira = pasta `CPAGAR` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `CPAGAR` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5 — formulários, componentes e relatórios-base)
      - CMINTBANCOMT50 (biblioteca de integração bancária — CPAGAR usa uCtrlINTBANCOXPORTFORM.pas desta biblioteca para remessas eletrônicas)
      - IRRF (CPAGAR lê IRRF/Fontes/UFuncoesUteisIR.pas para cálculo de impostos retidos)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta.
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/cpagar.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/index.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    Cadastros de CMCAPCAROBJ50 sem separação receber/pagar (até 3 PE citados em docs1/pontos-de-funcao/creceber.html) podem estar contados tanto em CPAGAR quanto em CRECEBER — valide o dono funcional (campo RECPAG) antes de contar novamente. DOCUMENTO/LANCTODOCUM são de propriedade de CPAGAR; CRECEBER e CONTRATO apenas referenciam.

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/cpagar.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/index.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/cpagar.html` registra hoje 119 PE + 45 AL = 862,4 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "Documentos de fornecedores, contratos e adiantamentos, lotes de pagamento, cheques, borderôs e remessas eletrônicas, baixas e estornos, CPMF, impostos retidos e autorizações de pagamento."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. Documentos a pagar têm múltiplas operações de CRUD (incluir, editar, consultar, excluir, listar, baixar, estornar) — cada operação com efeito contábil/financeiro próprio (ex.: 'baixar' e 'estornar' não são o mesmo PE que 'editar').
2. Lotes de pagamento, cheques, borderôs e remessas eletrônicas são formatos/canais de pagamento diferentes: gerar lote, emitir cheque, gerar borderô e gerar remessa eletrônica são candidatos a PE individuais, mesmo que compartilhem a mesma tela de 'Pagamento'.
3. Baixa automática vs. baixa manual (acerto de baixa) e conciliação de CPMF são fluxos de negócio distintos — confirme antes de agrupar como um único PE.

```

---

## Prompt 5 — Contas a Receber (CAR / CRECEBER)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo Contas a Receber (CAR / CRECEBER) (pasta `CRECEBER`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: Contas a Receber (CAR / CRECEBER). Fronteira = pasta `CRECEBER` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `CRECEBER` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5 — formulários, componentes e relatórios-base)
      - CMCAPCARUTILOBJ50 (biblioteca de utilitários compartilhada com CPAGAR — CRECEBER usa dRelatGerencial_AR.pas desta biblioteca)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta.
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/creceber.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/index.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    Cadastros de CMCAPCAROBJ50 sem separação receber/pagar (até 3 PE) podem estar contados tanto em CPAGAR quanto em CRECEBER — valide o dono funcional antes de contar novamente (ver docs1/pontos-de-funcao/creceber.html, seção 8). DOCUMENTO/LANCTODOCUM/RECBTOPAGTO são de propriedade de CPAGAR; CRECEBER referencia.

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/creceber.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/index.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/creceber.html` registra hoje 91 PE + 40 AL = 698,6 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "Documentos a receber de clientes, cobrança bancária (boletos, ficha de compensação, remessas CNAB/SIACC), recebimentos por retorno, manuais e encontro de contas, correção de documentos e cadastro de clientes."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. Cadastro de clientes (CLIENTEPESS) e de tipos de cliente deve ser decomposto por operação de CRUD (incluir, editar, consultar, excluir, listar), não tratado como 1 PE.
2. Boleto, ficha de compensação e remessas CNAB/SIACC são 3 formatos/canais de cobrança distintos — gerar boleto, gerar ficha e gerar remessa CNAB/SIACC são candidatos a PE individuais.
3. Recebimento por retorno automático, recebimento manual e encontro de contas são fluxos de negócio com gatilho e regra diferentes (um lê arquivo de retorno do banco, outro é lançamento manual do usuário, outro compensa documentos entre si) — avalie cada um como PE separado antes de agrupar como 'receber documento'.

```

---

## Prompt 6 — Alienação de Bens (ALIENACAO)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo Alienação de Bens (ALIENACAO) (pasta `ALIENACAO`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: Alienação de Bens (ALIENACAO). Fronteira = pasta `ALIENACAO` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `ALIENACAO` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5 — formulários, componentes e relatórios-base)
      - CMIMOBILIARIOOBJ50 (biblioteca de objetos do domínio imobiliário, usada via pacote CMImobiliarioObj50.bpl)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta.
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/alienacao.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/index.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    Imóvel/bens são referenciados do INVESTIMOB (dono), contrato/parcelas de venda financiada são referenciados do FINANCIAMENTO, e o razão operacional é referenciado do ADMINIMOB — segundo docs1/pontos-de-funcao/index.html. ALIENACAO mantém apenas 3 AL próprios: confirme essa fronteira antes de contar arquivos lógicos como mantidos.

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/alienacao.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/index.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/alienacao.html` registra hoje 38 PE + 49 AL = 517,8 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "Venda de imóveis do fundo e gestão dos contratos de venda até a quitação: propostas, geração/desfazimento do contrato, parcelas (geração, baixa, antecipação, amortização, resíduo, repactuação), integração CAR/contábil, conciliação, encerramento, distrato, devolução de sinal, cartas de reajuste e relatórios de inadimplência."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. Parcelas têm pelo menos 6 operações de negócio citadas na própria descrição do módulo — geração, baixa, antecipação, amortização, resíduo e repactuação — cada uma com regra de cálculo e efeito contratual próprio: avalie cada uma como PE candidato individual, não como variações de um único PE 'manter parcela'.
2. Geração de contrato e desfazimento de contrato são fluxos opostos com efeito de negócio distinto (criar vínculo vs. desfazer vínculo) — não conte como 1 PE só.
3. Encerramento, distrato e devolução de sinal são desfechos de negócio diferentes para a venda (quitação normal vs. rescisão contratual vs. devolução de valores) — avalie cada um separadamente antes de agrupar.

```

---

## Prompt 7 — Investimentos Imobiliários (INVESTIMOB)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo Investimentos Imobiliários (INVESTIMOB) (pasta `INVESTIMOB`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: Investimentos Imobiliários (INVESTIMOB). Fronteira = pasta `INVESTIMOB` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `INVESTIMOB` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5 — formulários, componentes e relatórios-base)
      - CMIMOBILIARIOOBJ50 (biblioteca de objetos do domínio imobiliário, usada via pacote CMImobiliarioObj50.bpl)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta.
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/investimob.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/index.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    INVESTIMOB é o dono de imóveis, eventos e LANCAMENTOSIMOVEL; ADMINIMOB e ALIENACAO também gravam esses dados e devem referenciá-los (ver docs1/pontos-de-funcao/metodologia.html, seção de dupla contagem). Bens do ativo fixo imobilizado (BEM, GRUPO, CONJUNTO, LOCALIZACAO) são de propriedade de CAF — conte-os como referenciados, não mantidos, em INVESTIMOB.

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/investimob.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/index.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/investimob.html` registra hoje 77 PE + 82 AL = 928,2 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "Gestão dos imóveis investidos: cadastro de imóveis, aquisição, reavaliação, depreciação, desmembramento/remembramento, baixa, obras, lançamentos e rateios, integração CAP/CAR e contábil, mapas de rentabilidade, TIR e cotas."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. Cadastro de imóveis deve ser decomposto por operação de CRUD (incluir, editar, consultar, excluir, listar) — não tratado como 1 PE.
2. Aquisição, reavaliação, depreciação, desmembramento/remembramento e baixa são 5 fluxos de negócio distintos citados na própria descrição do módulo, cada um alterando o patrimônio de forma diferente: avalie cada um como PE candidato individual.
3. Mapas de rentabilidade, cálculo de TIR e apuração de cotas são 3 relatórios/cálculos com regra e finalidade distintas — confirme se cada um é um PE próprio (consulta/cálculo com objetivo de negócio completo) antes de agrupar como 'relatórios gerenciais'.

```

---

## Prompt 8 — Administração Imobiliária (ADMINIMOB)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo Administração Imobiliária (ADMINIMOB) (pasta `ADMINIMOB`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: Administração Imobiliária (ADMINIMOB). Fronteira = pasta `ADMINIMOB` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `ADMINIMOB` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5 — formulários, componentes e relatórios-base)
      - CMIMOBILIARIOOBJ50 (biblioteca de objetos do domínio imobiliário)
      - CMCAPCARUTILOBJ50 (biblioteca de utilitários compartilhada com CPAGAR/CRECEBER — ADMINIMOB usa FSelAltTributacao.pas, uCtrlListaServicos.pas, uDbListaServicos.pas e uDbTributacaoListaServico.pas desta biblioteca)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta.
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/adminimob.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/index.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    Imóveis e LANCAMENTOSIMOVEL são de propriedade de INVESTIMOB (22 PE compartilhados já identificados como não contados em ADMINIMOB, conforme docs1/pontos-de-funcao/index.html) — conte-os como referenciados, não mantidos. Contratos de locação referenciam dados do FINANCIAMENTO quando aplicável.

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/adminimob.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/index.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/adminimob.html` registra hoje 96 PE + 82 AL = 1.015,6 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "Administração dos imóveis locados: contratos de locação (valores, reajuste, fiadores, multas, seguros), folha de aluguéis e lançamentos, cobrança e conciliação, inadimplência, confissão de dívidas, rescisão/suspensão, bloqueio judicial, provisão diária, integração financeira/contábil e relatórios de conta corrente e inadimplência."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. Contratos de locação envolvem pelo menos 5 sub-regras citadas na própria descrição — valores, reajuste, fiadores, multas e seguros — cada uma mantendo dados próprios; avalie se cada uma é um PE de manutenção distinto (ex.: 'cadastrar seguro do imóvel' já tem tela e tabela própria — uDbSeguroImovel.pas) em vez de contar tudo como 'manter contrato'.
2. Confissão de dívida, rescisão/suspensão de contrato e bloqueio judicial são 3 desfechos de negócio distintos para um contrato inadimplente — não agrupe como 1 PE 'tratar inadimplência'.
3. Cobrança e conciliação são processos com objetivo diferente (gerar cobrança vs. conciliar o recebido) — avalie como PE separados.

```

---

## Prompt 9 — RH — Módulo Básico (MODBAS)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo RH — Módulo Básico (MODBAS) (pasta `MODBAS`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: RH — Módulo Básico (MODBAS). Fronteira = pasta `MODBAS` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `MODBAS` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5 — formulários, componentes e relatórios-base)
      - SHARED/ModComp (biblioteca compartilhada de componentes de RH — MODBAS usa fSelPessoalMT.pas, fCadFunc.pas, fRegistraOcorr.pas, fProcuraPessoaDoc.pas, FObservacaoCTemp.pas e os relatórios de carta/ficha funcional desta biblioteca)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta.
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/modbas.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/index.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    PESSOA é mantido por MODBAS e por CADASTROPREV (dupla contagem já sinalizada em docs1/pontos-de-funcao/metodologia.html); PARAMRH é mantido por MODBAS e por MODACESSO; CARGO/EVOLFUNC/PARAMRH também são mantidos por MODCES. Ao recontar, não assuma automaticamente que MODBAS é o dono — registre o achado e sinalize a pendência de validação do dono funcional, sem remover nem duplicar o que já está documentado nos módulos citados.

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/modbas.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/index.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/modbas.html` registra hoje 29 PE + 26 AL = 315,4 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "Cadastro de pessoas e empregados, estabelecimentos, sindicatos, cargos, profissões e dados base de RH; cartas, crachás, etiquetas e ficha funcional."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. Pessoas, empregados, estabelecimentos, sindicatos, cargos e profissões são 6 grupos de cadastro distintos citados na própria descrição — decomponha o CRUD de cada um separadamente (incluir, editar, consultar, excluir, listar), em vez de contar 'cadastros de RH' como um bloco único.
2. Emissão de cartas, crachás, etiquetas e ficha funcional são 4 saídas com layout e finalidade diferentes — avalie cada uma como PE individual (consulta/saída com objetivo de negócio completo), não como uma única 'impressão de documentos'.
3. Histórico de alteração cadastral (fCadHstAlterCad.pas) é um processo de consulta/auditoria distinto do cadastro em si — confirme se já está contado como PE próprio.

```

---

## Prompt 10 — Contratos e Projetos (módulo CONTRATO)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo Contratos e Projetos (módulo CONTRATO) (pasta `CONTRATO`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: Contratos e Projetos (módulo CONTRATO). Fronteira = pasta `CONTRATO` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `CONTRATO` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5 — formulários, componentes e relatórios-base)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta.
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/contrato.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/index.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    CONTRATOCONTR (e tabelas subordinadas) é de propriedade do CONTRATO; uma tela copiada em MODAUTO também grava CONTRATOCONTR e deve referenciá-lo, não mantê-lo (docs1/pontos-de-funcao/metodologia.html). Contratos imobiliários (CONTRATOIMOVEL, de ADMINIMOB/FINANCIAMENTO) são um grupo de dados diferente — não os confunda com CONTRATOCONTR.

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/contrato.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/index.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/contrato.html` registra hoje 38 PE + 40 AL = 454,8 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "Gestão de contratos com fornecedores e clientes: contratos, itens e parcelas, aditamentos, reajustes, medições, geração de obrigações em CPAGAR/CRECEBER, notas fiscais e apuração orçamentária."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. Não existe módulo 'Projetos' separado neste repositório nem em docs1/pontos-de-funcao/index.html — trate 'CONTRATOS E PROJETOS' como o módulo CONTRATO. Se a pasta CONTRATO contiver uma capacidade de negócio distinta de 'projeto' (ex.: acompanhamento de projeto associado a um contrato), conte-a aqui mesmo, sem criar um módulo novo; se não houver evidência de 'projetos' como capacidade distinta, registre essa constatação na seção de pendências, sem inventar funcionalidade.
2. Aditamentos, reajustes e medições são 3 fluxos de negócio com gatilho e efeito contratual diferentes (alterar cláusula vs. corrigir valor vs. medir execução) — avalie cada um como PE candidato individual, não como variações de 'alterar contrato'.
3. CRUD de itens contratuais e de parcelas deve ser decomposto por operação (incluir, editar, consultar, excluir, listar) — ver uDbItemContratual.pas e uDbParcelaRealContr.pas/uDbParcelaMedicao.pas como evidência de que item e parcela já são entidades distintas no código.
4. Geração de obrigações em CPAGAR/CRECEBER e emissão/cancelamento de nota fiscal são fluxos de integração com efeito de negócio próprio — confirme se cada um é PE distinto antes de agrupar como 'processar contrato'.

```

---

## Prompt 11 — RH — Controle de Acesso/Ponto (MODACESSO)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo RH — Controle de Acesso/Ponto (MODACESSO) (pasta `MODACESSO`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: RH — Controle de Acesso/Ponto (MODACESSO). Fronteira = pasta `MODACESSO` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `MODACESSO` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5)
      - SHARED/ModComp (biblioteca compartilhada de componentes de RH)
      - CMRHOBJUTIL50 (biblioteca de utilitários de objetos de RH)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta.
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/modacesso.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/index.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    PARAMRH é mantido também por MODBAS; TIPOCMED e LOCALIZACAO são mantidos também por MODASM (docs1/pontos-de-funcao/metodologia.html). Registre essas duplicidades como pendência de validação do dono funcional, sem remover o que já está contado nos módulos citados.

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/modacesso.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/index.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/modacesso.html` registra hoje 26 PE + 21 AL = 266,6 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "Estações de acesso, gravação de cartões, registro de acesso (cartão, matrícula, biometria), apuração do ponto, banco de horas e lançamento na folha."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. Registro de acesso por cartão, por matrícula e por biometria são 3 canais de captura distintos — avalie se cada um é um PE próprio (ex.: 'registrar acesso por biometria' pode ter validação e efeito diferente de 'registrar por cartão'), em vez de contar 'registro de acesso' como 1 PE.
2. Apuração do ponto, cálculo de banco de horas e lançamento na folha (integração com MODFOL) são 3 fluxos de negócio com objetivo e saída diferentes — não agrupe como um único PE 'apurar ponto'.
3. Gravação de cartões e cadastro de estações de acesso têm CRUD próprio (incluir, editar, consultar, excluir, listar) — decomponha por operação.

```

---

## Prompt 12 — RH — Benefícios RH (MODBEN)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo RH — Benefícios RH (MODBEN) (pasta `MODBEN`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: RH — Benefícios RH (MODBEN). Fronteira = pasta `MODBEN` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `MODBEN` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5)
      - SHARED/ModComp (biblioteca compartilhada de componentes de RH)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta.
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/modben.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/index.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    Rubricas (PROVDESC) e lançamentos (RUBRICAINDIV) são de propriedade do MODFOL — MODBEN apenas referencia. Não conte esses AL como mantidos em MODBEN; confirme que a associação de rubricas por empresa continua contada só no MODFOL, conforme já registrado em docs1/pontos-de-funcao/index.html.

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/modben.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/index.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/modben.html` registra hoje 7 PE + 12 AL = 116,2 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "Benefícios sociais dos empregados (plano de saúde, odontológico, auxílios): tipos de benefício, rubricas de benefício, registro dos benefícios por empregado com regra de cálculo, histórico, estatística e relatórios por pessoa e por tipo. Só TIPOBENSAL é mantido; rubricas e lançamentos são do MODFOL (referenciados)."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. Plano de saúde, odontológico e auxílios são tipos de benefício com regra de cálculo própria — confirme se o registro de cada tipo é tratado no código como fluxo distinto antes de contar 'registrar benefício' como 1 PE único.
2. Relatório por pessoa e relatório por tipo são 2 saídas com critério de seleção e finalidade diferentes — avalie cada um como PE individual.
3. CRUD de tipos de benefício (TIPOBENSAL) deve ser decomposto por operação (incluir, editar, consultar, excluir, listar).

```

---

## Prompt 13 — RH — Cargos e Salários (MODCES)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo RH — Cargos e Salários (MODCES) (pasta `MODCES`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: RH — Cargos e Salários (MODCES). Fronteira = pasta `MODCES` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `MODCES` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5)
      - SHARED/ModComp (biblioteca compartilhada de componentes de RH)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta.
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/modces.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/index.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    CARGO, EVOLFUNC e PARAMRH também são mantidos por MODBAS, e PARAMRH ainda por MODACESSO; FATORAVAL/GRUPOFATORAVAL também são mantidos por MODAVA; TERCEIRO também é mantido por MODTRN (docs1/pontos-de-funcao/metodologia.html). Registre essas duplicidades como pendência, sem remover o que já está contado nos módulos citados.

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/modces.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/index.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/modces.html` registra hoje 39 PE + 31 AL = 396,4 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "Estrutura e avaliação de cargos (grupos funcionais, fatores, pesos, graus, classes), faixas salariais e tabela Hay, registro e solicitação de alterações funcionais, simulação e implementação de aumentos, pesquisas salariais e orçamento do custo e da quantidade de pessoal."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. Solicitação de alteração funcional, simulação de aumento e implementação de aumento são 3 estágios de um mesmo processo com decisão e efeito diferentes (solicitar ≠ simular ≠ efetivar) — avalie cada um como PE candidato separado, não como 1 único PE 'alterar funcionário'.
2. Faixas salariais, tabela Hay e pesquisas salariais são 3 estruturas de dado com manutenção própria — decomponha o CRUD de cada uma.
3. Orçamento do custo de pessoal e orçamento da quantidade de pessoal são 2 cálculos com entrada e saída diferentes — confirme se já estão contados como PE distintos.

```

---

## Prompt 14 — RH — Avaliação de Desempenho (MODAVA)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo RH — Avaliação de Desempenho (MODAVA) (pasta `MODAVA`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: RH — Avaliação de Desempenho (MODAVA). Fronteira = pasta `MODAVA` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `MODAVA` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5)
      - SHARED/ModComp (biblioteca compartilhada de componentes de RH)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta.
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/modava.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/index.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    Os 4 cadastros compartilhados com MODCES, já marcados como PENDENTE em docs1/pontos-de-funcao/modava.html (cadastros de cargos, grupos funcionais, fatores e pesos), e FATORAVAL/GRUPOFATORAVAL mantidos também em MODCES, TIPOAVAL/HSTAVAL também gravados pelo MODRES — não duplique esses AL; apenas confirme ou ajuste a pendência já registrada.

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/modava.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/index.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/modava.html` registra hoje 17 PE + 16 AL = 190,2 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "Avaliação de desempenho dos empregados: tipos de avaliação, fatores e grupos de fatores com pesos por grupo funcional, registro das avaliações (grau por fator e nota ponderada) e de outras avaliações, histórico, evolução e potencial, exportação e relatórios. Quatro cadastros compartilhados com MODCES marcados como pendentes."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. Registro de avaliação regular e registro de 'outras avaliações' são, pela própria descrição, dois fluxos distintos — não conte como 1 único PE 'registrar avaliação'.
2. Histórico, evolução e potencial são 3 consultas/relatórios com critério e objetivo diferentes — avalie cada um como PE individual.
3. CRUD de tipos de avaliação e de fatores/grupos de fatores deve ser decomposto por operação (incluir, editar, consultar, excluir, listar).

```

---

## Prompt 15 — RH — Recrutamento e Seleção (MODRES)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo RH — Recrutamento e Seleção (MODRES) (pasta `MODRES`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: RH — Recrutamento e Seleção (MODRES). Fronteira = pasta `MODRES` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `MODRES` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5)
      - SHARED/ModComp (biblioteca compartilhada de componentes de RH)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta.
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/modres.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/index.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    Candidato grava PESSOA, de propriedade do MODBAS; TIPOAVAL/HSTAVAL são mantidos também em MODAVA (docs1/pontos-de-funcao/metodologia.html). Não conte PESSOA como mantido em MODRES; registre a duplicidade de TIPOAVAL/HSTAVAL como pendência de validação.

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/modres.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/index.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/modres.html` registra hoje 27 PE + 31 AL = 341,2 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "Candidatos (com importação TXT), requisições de pessoal com integração RAD, fontes de recrutamento, requisitos por cargo, experiências e cursos de candidatos, pré-seleção de potenciais candidatos, instituições de ensino e agentes de integração, com estatísticas e relatórios de requisições, rotatividade, contratações e dossiê do candidato."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. Cadastro manual de candidato e importação de candidatos via TXT são 2 canais de entrada distintos com validação própria — avalie cada um como PE separado, não como variações de 'cadastrar candidato'.
2. Requisição de pessoal com integração RAD é um fluxo de aprovação (RAD = Reunião de Análise de Demanda ou workflow equivalente do sistema) com etapas próprias — confirme se abrir, aprovar e concluir a requisição são PEs distintos antes de contar como 1 só.
3. Relatórios de requisições, rotatividade, contratações e dossiê do candidato são 4 saídas com critério e finalidade diferentes — avalie cada uma como PE individual.

```

---

## Prompt 16 — RH — Treinamento (MODTRN)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo RH — Treinamento (MODTRN) (pasta `MODTRN`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: RH — Treinamento (MODTRN). Fronteira = pasta `MODTRN` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `MODTRN` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5)
      - SHARED/ModComp (biblioteca compartilhada de componentes de RH)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta.
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/modtrn.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/index.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    MODTRN é referenciado por MODAUTO (que depende diretamente da pasta MODTRN no código) — ao recontar, verifique se MODAUTO duplica algum PE/AL de treinamento antes de ajustar os totais de MODTRN. TERCEIRO também é mantido por MODCES (docs1/pontos-de-funcao/metodologia.html).

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/modtrn.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/index.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/modtrn.html` registra hoje 35 PE + 32 AL = 385,0 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "Catálogo de cursos, turmas e instrutores, siglas e regras de incentivo, orçamento anual de treinamento, fatores e escalas de avaliação de cursos, certificados e assinaturas; registro de treinamentos, presença e avaliações dos alunos, com relatórios de necessidades, atividades, mapas, listas de presença e certificados."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. Registro de treinamento, registro de presença e registro de avaliação do aluno são 3 fluxos com objetivo e dado próprios — não agrupe como 1 único PE 'lançar treinamento'.
2. Emissão de certificado e emissão de lista de presença são 2 saídas com layout e gatilho diferentes — avalie cada uma como PE individual, assim como os relatórios de necessidades, atividades e mapas citados na descrição.
3. CRUD de cursos, turmas e instrutores deve ser decomposto por operação (incluir, editar, consultar, excluir, listar) para cada um dos 3 cadastros.

```

---

## Prompt 17 — RH — Assiduidade/Movimentação (MODASM)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo RH — Assiduidade/Movimentação (MODASM) (pasta `MODASM`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: RH — Assiduidade/Movimentação (MODASM). Fronteira = pasta `MODASM` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `MODASM` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5)
      - SHARED/ModComp (biblioteca compartilhada de componentes de RH)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta.
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/modasm.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/index.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    TIPOCMED e LOCALIZACAO também são mantidos por MODACESSO — a fronteira entre ausências (MODASM) e marcações de ponto (MODACESSO) já está sinalizada como pendente de validação em docs1/pontos-de-funcao/modasm.html; não remova essa pendência sem evidência conclusiva.

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/modasm.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/index.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/modasm.html` registra hoje 30 PE + 38 AL = 404,0 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "Medicina e segurança do trabalho: ocorrências, testes e exames médicos com licenças e lançamento de faltas, CID e periodicidade de exames, CAT, PPRA, CIPA e condições diferenciadas, com relatórios PCMSO, CAT e PPP. Fronteira ausências × marcações de ponto (MODACESSO) a validar."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. Registro de ocorrência, registro de exame médico com licença e lançamento de falta são 3 fluxos distintos citados na própria descrição — não conte como 1 único PE 'registrar afastamento'.
2. CAT (Comunicação de Acidente de Trabalho), PPRA e CIPA são 3 obrigações/controles de segurança do trabalho com cadastro e regra próprios — decomponha o CRUD de cada um separadamente.
3. Relatórios PCMSO, CAT e PPP são 3 saídas legais com layout e finalidade diferentes — avalie cada uma como PE individual.

```

---

## Prompt 18 — RH — Gestão de Frota/Automóveis (MODAUTO, "RH Auto Atendimento" no código)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo RH — Gestão de Frota/Automóveis (MODAUTO, "RH Auto Atendimento" no código) (pasta `MODAUTO`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: RH — Gestão de Frota/Automóveis (MODAUTO, "RH Auto Atendimento" no código). Fronteira = pasta `MODAUTO` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `MODAUTO` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5)
      - SHARED/ModComp (biblioteca compartilhada de componentes de RH)
      - CMCAPCARUTILOBJ50 (biblioteca de utilitários compartilhada com CPAGAR/CRECEBER)
      - MODTRN (MODAUTO referencia diretamente a pasta MODTRN no código-fonte)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta.
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/modauto.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/index.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    17 PE de formulários compartilhados com MODRES/MODBAS/MODCES/MODFOL/MODTRN já não são recontados em MODAUTO (conforme docs1/pontos-de-funcao/index.html) — mantenha esse tratamento. A tela de contratos copiada do CONTRATO grava CONTRATOCONTR (referenciado, não mantido) e tem 4 PE marcados como PENDENTE — não resolva a pendência sem evidência nova; apenas confirme ou documente o achado.

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/modauto.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/index.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/modauto.html` registra hoje 44 PE + 38 AL = 468,4 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "No código, o "RH - Auto Atendimento": destacamento (viagens a trabalho) com tarifas, aeroportos e itens de despesa, acerto de contas e integração com o financeiro e a folha, ordens de serviço de manutenção, solicitações via RAD (férias, saúde, ticket, material) e consultas."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. Destacamento (viagem a trabalho) e acerto de contas são 2 fluxos com gatilho e efeito diferentes (planejar/autorizar viagem vs. prestar contas do valor gasto) — não agrupe como 1 PE 'gerenciar viagem'.
2. Solicitações via RAD citam 4 tipos na própria descrição — férias, saúde, ticket e material — cada tipo de solicitação tem regra de aprovação própria: avalie cada tipo como PE candidato individual, não como 1 único PE 'solicitar via RAD'.
3. Ordem de serviço de manutenção é um fluxo de negócio distinto de destacamento/acerto de contas (frota de veículos, não viagem de pessoas) — confirme se já é contado como PE próprio.

```

---

## Prompt 19 — RH — Contencioso RH (MODCON)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo RH — Contencioso RH (MODCON) (pasta `MODCON`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: RH — Contencioso RH (MODCON). Fronteira = pasta `MODCON` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `MODCON` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5)
      - SHARED/ModComp (biblioteca compartilhada de componentes de RH)
      - SISTJURCONS (MODCON referencia diretamente a pasta SISTJURCONS — processos trabalhistas de RH usam os mesmos formulários e tabelas do SISTJUR/PROCJUD)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta.
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/modcon.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/index.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    PROCESSOTRAB e demais tabelas de processo são de propriedade do SISTJUR, também gravadas por PROCJUD e PROCPREV — MODCON deve continuar registrando-as como referenciadas, conforme docs1/pontos-de-funcao/metodologia.html.

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/modcon.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/index.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/modcon.html` registra hoje 3 PE + 28 AL = 209,8 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "Contencioso trabalhista de RH: ficha, relação e análise sintética de processos trabalhistas. Processos, etapas, advogados, varas e honorários usam os mesmos formulários e tabelas (PROCESSOTRAB, INDMATERIA = 1) do SISTJUR/PROCJUD e ficam contados lá — todos os AL referenciados."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. Ficha de processo, relação de processos e análise sintética são 3 saídas com nível de detalhe e finalidade diferentes — avalie cada uma como PE individual, não como 1 único PE 'consultar processo'.
2. Confirme se os 31 PE de formulário compartilhado com SISTJUR/PROCJUD (mesma PROCESSOTRAB, INDMATERIA = 1) realmente não devem ser recontados em MODCON — isso já está documentado como decisão de fronteira; não duplique.
3. Mesmo com apenas 3 PE próprios atuais, avalie se cada uma das 3 saídas (ficha/relação/análise) tem variações de fluxo (ex.: gerar por processo vs. gerar por período) que configurem PE adicionais.

```

---

## Prompt 20 — RH — Folha de Pagamento (MODFOL)

Copie todo o bloco abaixo.

```text
# TAREFA
Analise o módulo RH — Folha de Pagamento (MODFOL) (pasta `MODFOL`, a partir da raiz
deste repositório) e execute a recontagem de pontos de função em SFP — Simple Function
Points (IFPUG) — reavaliando se operações de CRUD e fluxos de negócio distintos foram
indevidamente agrupados em um único Processo Elementar na contagem anterior.

# 1. METODOLOGIA E VERSÃO (obrigatório, antes de contar)
1.1 Fonte oficial do projeto: `docs1/pontos-de-funcao/metodologia.html`. Leia esse arquivo
    por inteiro antes de iniciar. A fórmula e os pesos em vigor são:
      Total SFP = (qtd_PE × 4,6) + (qtd_AL × 7)
    onde PE = Processo Elementar e AL = Arquivo Lógico. O SFP (Simple Function Points,
    IFPUG) NÃO classifica PE em Entrada/Saída/Consulta (EI/EO/EQ) nem AL em
    Interno/Externo (ILF/EIF), e NÃO aplica complexidade (DET/FTR/RET) nem fator de
    ajuste — cada PE vale sempre 4,6 SFP e cada AL vale sempre 7 SFP.
1.2 Fonte complementar obrigatória: o manual "Simple Function Point (SFP) V2.2" —
    IFPUG Counting Practices Manual, Release 2.2 — arquivo
    `Simple Function Point (SFP) V2.2.pdf` na raiz do repositório. Deste manual, aplique
    em especial:
      a) Definição de Processo Elementar (EP): "uma agregação lógica de passos de
         processamento que é significativa do ponto de vista do usuário e cumpre um
         requisito funcional". A propriedade de completude exige que o EP inclua todos os
         passos obrigatórios e opcionais indispensáveis para atingir um objetivo unitário do
         usuário, deixando os dados em estado consistente ao final. Um EP é "autocontido":
         nenhum passo anterior ou posterior é necessário para iniciar ou completar o
         requisito funcional associado a ele.
      b) Regra de unicidade do EP: depois de identificado, cada EP deve ser comparado com
         os EPs já identificados para garantir que não é uma duplicata segundo os mesmos
         critérios — mas duas capacidades com objetivo de negócio diferente nunca são a
         mesma, ainda que usem a mesma tela ou o mesmo formulário.
      c) Definição de Arquivo Lógico (LF/AL): "um grupo de dados logicamente relacionado,
         reconhecível pelo usuário, mantido e/ou referenciado dentro da fronteira da
         aplicação medida". Arquivo aqui não significa arquivo físico ou tabela — é um
         grupo lógico de dados.
      d) Regra de unicidade do AL: cada AL aparece uma única vez no diretório organizado
         da aplicação; dois grupos de dados são o mesmo AL quando se referem ao mesmo
         objeto de interesse do usuário.
      e) Exemplo de referência do próprio manual (cadastro de contratados, "Contractor
         Management"): as operações Enter Contractor, Edit Contractor, Display Contractor,
         Delete Contractor e List for choice of Contractor são contadas como 5 (cinco) EP
         separados, cada um valendo 4,6 SFP — mesmo mantendo o mesmo Arquivo Lógico
         "Contractor". Use este exemplo como referência direta para a regra da seção 3.
1.3 REGRA DE ATUALIZAÇÃO: se você tiver acesso a uma versão do manual SFP do IFPUG mais
    recente que a Release 2.2, ou identificar que `docs1/pontos-de-funcao/metodologia.html`
    foi atualizado com pesos/regras diferentes dos descritos acima, a versão mais recente
    prevalece — use-a e declare explicitamente no resultado qual versão foi aplicada e por
    quê.
1.4 Informe no resultado: qual versão da metodologia foi usada, a fórmula e os pesos
    efetivamente aplicados, e se houve diferença em relação a 1.1–1.2.

# 2. ESCOPO, FRONTEIRA E FONTE DE LEITURA (regra obrigatória, vale para todo o prompt)
2.1 Aplicação contada: RH — Folha de Pagamento (MODFOL). Fronteira = pasta `MODFOL` (a partir da raiz deste
    repositório), com entry point Delphi 5 dentro dela.
2.2 ÚNICA FONTE DA VERDADE do código para este prompt: a pasta `MODFOL` e, como
    dependências diretas já confirmadas no código-fonte (arquivo `.dpr`/`.cfg` do módulo):
      - CM (núcleo/framework Delphi 5 — Forms e RegraMT usados pelo módulo)
      - SHARED/ModComp (biblioteca compartilhada de componentes de RH)
      - CMRHOBJ50 (objetos de controle e de dados de RH)
      - CMGLOBALOBJ50 (objetos globais compartilhados)
2.3 É PROIBIDO ler, pesquisar ou usar como evidência qualquer outra pasta de código do
    repositório além das listadas em 2.2 — isso inclui, em especial, as pastas
    `Módulos Contab-Emprestimo` e `Migração NEXUS`, que estão fora do escopo desta
    recontagem, e qualquer outro módulo do sistema (ex.: FOLHA, EMPRESTIMO, CONTAB) não
    listado acima como dependência direta. Não confundir `MODFOL` (folha de pagamento dos
    empregados / RH) com a pasta `FOLHA` (folha de benefícios previdenciários).
2.4 ÚNICA EXCEÇÃO à regra 2.3: a pasta `docs1`, usada para (a) ler a metodologia
    (`docs1/pontos-de-funcao/metodologia.html`), (b) ler a contagem e o inventário já
    publicados do módulo (`docs1/pontos-de-funcao/modfol.html`), (c) ler a listagem geral
    (`docs1/pontos-de-funcao/planus-delphi.html`) apenas para conferir a descrição já publicada do
    módulo (não a altere — ver seção 6), e (d) gravar o resultado da recontagem (seção 6).
2.5 Se uma informação necessária só existir fora das pastas autorizadas em 2.2 e 2.4, não a
    busque: registre o item como "não contado por falta de recursos/dados", com
    justificativa, na seção de pendências do resultado.
2.6 SFP mede função, não tecnologia: tela, formulário `.dfm`, unit `.pas`, procedure,
    relatório ou tabela física NÃO são unidades de contagem por si — servem de evidência
    para localizar PE e AL. Não conte linhas de código, componentes, classes nem eventos
    Delphi.

# 3. REGRA CENTRAL DESTA RECONTAGEM: granularidade de CRUD e de fluxos de negócio
Contagens anteriores deste módulo podem ter agrupado em um único Processo Elementar
operações ou fluxos de negócio que, pela definição do SFP (seção 1), são distintos e
devem ser contados separadamente. Ao recontar, aplique obrigatoriamente:
3.1 CRUD separado por operação: quando o módulo oferece Incluir, Editar, Visualizar/
    Consultar, Excluir e Listar sobre a MESMA entidade de negócio, cada uma dessas
    operações é, em princípio, um PE distinto — nunca um único PE "manter X". Siga o
    exemplo do manual SFP V2.2 citado em 1.2(e): Enter/Edit/Display/Delete/List Contractor
    = 5 PE, 4,6 SFP cada, mesmo mantendo o mesmo AL. Só agrupe duas operações no mesmo PE
    se uma delas for um passo indispensável e inseparável da outra para atingir o mesmo
    objetivo unitário do usuário (critério de completude do item 1.2.a) — e documente essa
    decisão.
3.2 Fluxos de negócio distintos dentro da "mesma funcionalidade" contam como PEs
    individuais: duas ações que usam a mesma tela/formulário mas têm gatilho, decisão de
    negócio ou efeito diferente são processos elementares diferentes, mesmo compartilhando
    código, tabela ou botão de acesso. Referência concreta já documentada neste repositório:
    a tela de inscrição do módulo EMPRESTIMO foi originalmente contada como 1 único PE
    "Inscrever, conceder e renovar empréstimo" (`docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html`,
    `E-PE-015`); a análise de migração para o canal web
    (`docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html`, linha `PE-001`)
    já reconhece que essa mesma capacidade cobre, na verdade, 2 PE distintos do Delphi:
    "Registrar inscrição de empréstimo" e "Conceder / renovar empréstimo (efetivar
    contrato)" — porque conceder e renovar são decisões de negócio diferentes (uma cria um
    contrato novo, outra prorroga um contrato existente), ainda que a tela seja a mesma.
    Use este precedente como critério: ao encontrar uma tela ou menu único que combina
    verbos de negócio diferentes (ex.: "conceder/renovar", "incluir/alterar",
    "aprovar/reprovar" quando os efeitos são distintos), avalie se cada verbo é um PE
    separado antes de contar como 1.
3.3 Não é motivo para separar em mais PEs: variações de layout de tela, abas, popups,
    mensagens de validação, ou o mesmo PE acessado a partir de mais de um menu — isso
    continua sendo 1 único PE (regra de unicidade do item 1.2.b).
3.4 Para cada PE (novo, mantido ou removido por fusão/split), registre na memória de
    cálculo o motivo da decisão de granularidade — isso é o que torna a recontagem
    auditável e revisável por outro analista.

# 4. ARQUIVOS LÓGICOS (AL) — critério e fronteira
4.1 Conte como AL cada grupo de dados logicamente relacionado, reconhecível pelo usuário,
    mantido (INSERT/UPDATE/DELETE comprovado no código) ou apenas referenciado (lido)
    dentro da fronteira definida em 2.1 — nunca uma tabela física isolada sem significado
    de negócio próprio.
4.2 Dados compartilhados com outros módulos: aplique a regra de propriedade de
    `docs1/pontos-de-funcao/metodologia.html` (seção "Integrações e dupla contagem") — o
    módulo "dono" conta o AL como mantido; os demais módulos o referenciam. Não duplique
    AL já atribuídos a outro módulo "dono" sem evidência nova e justificada.
4.3 Pontos de atenção específicos deste módulo (achados prévios a confirmar ou ajustar,
    não a presumir corretos nem incorretos sem nova evidência):
    PROVDESC e HISTRUBSAL também são contados como mantidos em FOLHA (folha.html) e PROVDESC é gravado por MODBEN — confirme a propriedade e o risco de dupla contagem antes de ajustar totais. Telas de pessoal (MODBAS) e de cargos/evolução/faixas (MODCES) aparecem no menu do MODFOL mas já são contadas nos donos — não as reconte. REGRA/TIPOREGRA têm controladores equivalentes na pasta REGRA — dono funcional pendente (docs1/pontos-de-funcao/metodologia.html).

# 5. NÃO CONTAR
Mensagens, logs, dados derivados, telas/formulários/botões como artefato técnico,
relatórios como artefato físico (o processo de gerar o relatório pode ser PE; o arquivo
gerado não é), APIs internas, units, procedures, métodos, eventos Delphi, componentes,
linhas de código, bibliotecas de terceiros, código morto ou fora da solução, e a mesma
capacidade de negócio contada mais de uma vez por aparecer em mais de um menu ou tela.

# 6. RESULTADO — onde e como gravar (regra obrigatória)
6.1 Grave o resultado da recontagem EXCLUSIVAMENTE em
    `docs1/pontos-de-funcao/modfol.html`, atualizando as seções já existentes dessa página:
    "2. Sumário executivo", "3. Inventário de Processos Elementares (PE)",
    "4. Inventário de Arquivos Lógicos (AL)", "5. Memória de cálculo",
    "6. Rastreabilidade", "7. Integrações e dupla contagem" e "8. Pendências" — mantendo o
    mesmo padrão visual e estrutural (tabelas, classes CSS, âncoras) já usado nessa página
    e nas páginas dos demais módulos de `docs1/pontos-de-funcao/`.
6.2 Para cada PE novo criado por separação de CRUD ou de fluxo de negócio (seção 3), ou
    para cada PE removido por fusão, registre na "Memória de cálculo" (ou em nota
    equivalente) o PE/contagem anterior correspondente e o motivo da mudança — a
    recontagem deve ser auditável e comparável com a anterior, não apenas um novo número.
6.3 NÃO altere a descrição textual do item deste módulo na listagem de
    `docs1/pontos-de-funcao/planus-delphi.html` (o texto resumo, PE/AL/SFP exibidos ali devem ser
    atualizados para refletir o novo total, mas a frase descritiva do que o módulo faz
    permanece a mesma).
6.4 É TERMINANTEMENTE PROIBIDO alterar, sob qualquer forma, o arquivo
    `docs1/recontagem-emprestimo-contab/index.html` — esse arquivo pertence a uma frente de
    trabalho paralela (recontagem do Web Empréstimo/Contab) e qualquer edição nele, mesmo
    incidental, pode gerar conflito de merge com prompts executados em paralelo para os
    demais módulos desta lista.
6.5 Responda em português do Brasil. Trabalhe somente com evidência das pastas autorizadas
    em 2.2 e 2.4 — não invente funcionalidades, tabelas nem integrações.
6.6 A página deve exibir um painel de indicadores no mesmo padrão visual e de marcação
    (`.stats`/`.stat`/`.n`/`.l`) já usado em
    `docs1/recontagem-emprestimo-contab/recontagem-contab-pfc87.html` (seção "1. Resumo do
    CONTAB"), com exatamente estes cinco indicadores, nesta ordem e com estes rótulos:
    "Processos Elementares (PE) — comprovados", "Arquivos Lógicos (AL) — comprovados", "SFP
    da recontagem (comprovado)", "SFP anterior oficial" e "Diferença". Preencha "SFP anterior
    oficial" com o total oficial anterior do módulo, já referenciado na seção 7 ("CONTAGEM
    ATUAL") deste prompt, e "Diferença" com o resultado de SFP comprovado menos SFP anterior
    oficial — reproduzindo o mesmo padrão de comparação do exemplo do CONTAB (218 PE/31
    AL/1.219,8 SFP vs. 901,2 SFP anterior = +318,6).

# 7. CONTAGEM ATUAL (referência, não é o alvo — é o ponto de partida a revisar)
`docs1/pontos-de-funcao/modfol.html` registra hoje 129 PE + 63 AL = 1.034,4 SFP. Este número NÃO
deve ser reproduzido automaticamente: é o resultado a ser auditado e corrigido pela regra
de granularidade da seção 3. O resultado pode ficar maior, menor ou igual ao atual — o que
importa é a correção da decomposição, não preservar o total anterior.

Descrição textual publicada hoje no item da listagem (NÃO ALTERAR esta frase, por força da
regra 6.3): "Folha de pagamento dos empregados: rubricas salariais, lançamentos, cálculo da folha (prévia/final, férias, 13º, retroativo), rescisão, provisões, contabilização e contas a pagar, vale-transporte, tabelas legais e meios magnéticos (GFIP, GRRF, RAIS, CAGED, VT, pagamento bancário). Telas compartilhadas de MODBAS e MODCES no menu não foram contadas como PE."

# 8. PONTOS DE ATENÇÃO ESPECÍFICOS DESTE MÓDULO (hipóteses a verificar no código, não
conclusões prontas — confirme cada uma com evidência antes de aplicar)
1. Não confundir MODFOL (folha de pagamento dos empregados / RH) com a pasta FOLHA (folha de benefícios previdenciários) — são fronteiras e contagens distintas; não leia FOLHA como evidência deste prompt.
2. Cálculo da folha (prévia/final), rescisão, férias/13º e contabilização/contas a pagar são fluxos com objetivo e saída diferentes — não agrupe como um único PE 'processar folha'.
3. CRUD de rubricas e lançamentos (por pessoa vs. por rubrica), bem como cada meio magnético (GFIP, GRRF, RAIS, CAGED, VT, pagamento bancário), devem ser avaliados como PE separados quando tiverem gatilho ou efeito distintos. Telas compartilhadas de MODBAS/MODCES no menu do MODFOL não são PE deste módulo.

```

---

## Referências

- `docs1/pontos-de-funcao/metodologia.html` — metodologia, pesos e fórmula SFP adotados no
  projeto, regras de fronteira e tabela de dupla contagem entre os 44 módulos.
- `docs1/pontos-de-funcao/index.html` — listagem dos 44 módulos com PE/AL/SFP atuais e
  descrição publicada de cada um.
- `docs1/pontos-de-funcao/planus-delphi.html` — listagem PLANUS Delphi usada pelo prompt da
  Folha de Pagamento RH (`MODFOL`).
- `Simple Function Point (SFP) V2.2.pdf` — IFPUG SFP Counting Practices Manual, Release
  2.2, na raiz do repositório — fonte metodológica primária citada pelo solicitante.
- `docs1/pontos-de-funcao/recontagem-emprestimo-pfc86.html` e
  `docs1/recontagem-emprestimo-contab/migracao-webemprestimo.html` — precedente de
  decomposição de fluxo de negócio (conceder/renovar empréstimo) usado como referência na
  seção 3.2 de cada prompt.
