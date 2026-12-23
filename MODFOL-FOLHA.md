# Qual a relação entre MODFOL e FOLHA?

**Issue:** [PFC-144](https://stefaninisophiedelivery.atlassian.net/browse/PFC-144) — Duvidas Folha  
**Público:** Analista de negócio / Product Owner da suíte CM  
**Base:** inventário e blueprints AS-IS já documentados (`analise_modulos_APF.md`, `docs1/pontos-de-funcao/modfol.html`, `docs1/pontos-de-funcao/folha.html`, `docs1/visao-geral/visao-geral.html`)

---

## Resposta direta

**MODFOL e FOLHA são módulos distintos.** Não são o mesmo programa, não há relação de substituição e um não é subconjunto ou variante do outro.

Ambos processam uma “folha” mensal de pagamentos e coexistem na mesma suíte CM (Delphi 5), mas atendem **públicos e domínios de negócio diferentes**:

| | **MODFOL** | **FOLHA** |
|---|---|---|
| **Nome de negócio** | Folha de Pagamento RH | Folha de Benefícios (previdenciária) |
| **Pasta** | `MODFOL/` | `FOLHA/` |
| **Entry point** | `MODFOL/Fontes/ModFol.dpr` | `FOLHA/Fontes/Folha.dpr` |
| **Público-alvo** | Empregados (RH / vínculo trabalhista) | Participantes e assistidos de planos previdenciários |
| **Bloco na suíte** | Recursos Humanos (`MOD*`) | Previdenciário (junto com CONTRIBUIÇÃO e BENEFICIOPREV) |
| **Relação com o outro** | Coexistência na suíte; conceito semelhante de “folha mensal” | Coexistência na suíte; conceito semelhante de “folha mensal” |

> **Nota de nomenclatura:** em `docs/system-overview.html` a pasta `FOLHA` aparece rotulada como “Folha de Pagamento”. Neste documento e na documentação AS-IS de `docs1`, **FOLHA** deve ser lida como **Folha de Benefícios previdenciários**, para não reforçar a ambiguidade com a folha de RH (`MODFOL`).

---

## Propósito de negócio de cada módulo

### MODFOL — Folha de Pagamento RH (empregados)

MODFOL é a folha de pagamento dos **empregados** da organização. Seu propósito, alinhado ao inventário SFP em `docs1/pontos-de-funcao/modfol.html`, cobre o ciclo trabalhista de RH:

- cadastro e uso de **rubricas** salariais (proventos e descontos);
- lançamentos e **cálculo da folha** (normal, férias, 13º, especial, retroativo);
- **férias**, antecipação de 13º e **rescisão** contratual;
- provisões, contabilização e contas a pagar;
- **obrigações trabalhistas** e meios magnéticos (FGTS, RAIS, CAGED, FPAS, DARF, GFIP, GRRF, vale-transporte, pagamento bancário).

A própria contagem SFP orienta explicitamente: *“Não confundir com FOLHA (folha de benefícios previdenciários).”*

### FOLHA — Folha de Benefícios (participantes / assistidos)

FOLHA é a folha de pagamento de **benefícios previdenciários**. Seu propósito, alinhado ao inventário SFP em `docs1/pontos-de-funcao/folha.html` e à visão geral em `docs1/visao-geral/visao-geral.html`, cobre o ciclo de pagamento do plano:

- **preparo** da folha (seleção de patrocinadoras, planos e benefícios);
- cálculo da **prévia** e **efetivação** da versão de pagamento;
- pagamento (remessa bancária, contra-cheque, mapa da folha);
- descontos legais (pensão, IRRF), convênios, retroativos, conciliação/reembolso INSS;
- apropriação contábil e tratamentos especiais (encerramento por falecimento, adiantamentos, abatimento de reservas).

No fluxo previdenciário documentado: **CONTRIBUIÇÃO** registra o que entra → **BENEFICIOPREV** define quem tem direito e a quanto → **FOLHA** paga o benefício mensal.

---

## O que a relação **não** é

Para evitar decisões erradas em análise, contagem SFP e modernização:

1. **Não são o mesmo módulo** — pastas, executáveis (`ModFol.dpr` × `Folha.dpr`) e fronteiras funcionais são separadas; o inventário em `analise_modulos_APF.md` lista ambos como linhas distintas.
2. **Não há substituição** — um não substitui o outro; os dois permanecem necessários enquanto existirem os dois públicos (empregados × beneficiários previdenciários).
3. **Não há inclusão** — FOLHA não é “a folha dentro do RH”, nem MODFOL é “a folha dentro do previdenciário”.
4. **Não compartilham o mesmo escopo de modernização** — dimensionar, priorizar ou migrar um não implica automaticamente o outro; cada um tem inventário e tamanho funcional próprios.

A semelhança fica só no **conceito de negócio** (processar e pagar uma folha mensal) e na **coexistência** na suíte CM.

---

## Referências

| Fonte | O que confirma |
|---|---|
| `docs1/pontos-de-funcao/modfol.html` | MODFOL = Folha de Pagamento RH; aviso explícito para não confundir com FOLHA |
| `docs1/pontos-de-funcao/folha.html` | FOLHA = Folha de Benefícios; preparo / prévia / efetivação / pagamento |
| `docs1/visao-geral/visao-geral.html` | Papel da FOLHA no fluxo contribuição → benefício → pagamento |
| `analise_modulos_APF.md` | Inventário com `FOLHA/` (previdenciário) e `MODFOL/` (RH) como módulos distintos |
| `docs/system-overview.html` | Visão geral da pasta `FOLHA` (rótulo genérico “Folha de Pagamento” — preferir a distinção deste documento) |
| `MODFOL/Fontes/ModFol.dpr` e `FOLHA/Fontes/Folha.dpr` | Entry points e fronteiras físicas no repositório |
