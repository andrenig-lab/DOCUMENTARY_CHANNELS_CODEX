# WORKFLOW OPERACIONAL — FASE A
**Versão 1.1.0**

## Gate 0 — Brief de produção
Registrar canal, idioma, tema, público, duração máxima, objetivo editorial, restrições, data-alvo e formato de entrega. Padrão atual: até 12 minutos.

**Saída:** `EDITORIAL_BRIEF`.

## Gate 1 — Pauta
Avaliar relevância, originalidade do ângulo, interesse público, conflito/contradição, personagens, consequências, disponibilidade de evidências e potencial narrativo. Formular pergunta central e promessa.

**Saída:** pitch aprovado ou rejeitado, com justificativa.

## Gate 2 — Pesquisa e dossier
Pesquisar entidades, pessoas, eventos, cronologia, documentos, dados, estudos, declarações e contrapontos. Registrar fonte original, URL, publicador/autor, data, trecho, página/timestamp e limitações.

**Saída:** dossier, source register, chronology e claim ledger inicial.

## Gate 3 — Verificação
Triangular claims materiais. Distinguir fato, alegação, interpretação, hipótese e desconhecido. Investigar contradições e registrar o que não foi possível confirmar.

**Saída:** claim ledger atualizado e lista de questões abertas.

## Gate 4 — Arquitetura
Escolher motor narrativo predominante; definir abertura, promessa, contexto mínimo, protagonistas/agentes, conflito, sequência de evidências, escalada, contraponto e conclusão. Projetar capítulos com funções distintas.

**Saída:** outline narrativo e mapa de capítulos.

## Gate 5 — Roteiro
Escrever a narração com base no dossier. Ligar afirmações relevantes aos IDs do claim ledger. Incluir transições e linguagem oral. Evitar repetição e suspense vazio.

**Saída:** roteiro completo por capítulo e revisão editorial.

## Gate 6 — Revisão factual e editorial
Verificar cada claim material contra a fonte. Revisar equilíbrio, contexto, atribuições, cronologia, causalidade, precisão e promessa narrativa.

**Saída:** roteiro aprovado para narração.

## Gate 7 — Narração e áudio
Preparar textos finais por capítulo. Registrar nome do arquivo, versão, duração real, idioma e estado. O áudio final aprovado torna-se referência temporal.

**Saída:** áudio(s) e manifesto de áudio. Se áudio ainda não existe, marcar como `PENDING_AUDIO`, sem inventar timecodes.

## Gate 8 — Segmentação
Com áudio disponível, dividir por unidades de sentido e registrar IDs estáveis, capítulo, timecodes reais, texto/ideia, claims e entidades. Não inventar timestamps a partir de estimativa de leitura.

**Saída:** `NARRATION_SEGMENTS.csv`.

## Gate 9 — Briefing visual editorial
Traduzir cada segmento em necessidade de compreensão/evidência. Indicar o que precisa ser mostrado e o grau de precisão. Não prescrever estética nem prompts.

**Saída:** `VISUAL_EDITORIAL_BRIEF.csv`.

## Gate 10 — SEO e embalagem
Produzir título principal e alternativas, descrição, capítulos, palavras-chave/entidades, thumbnail concept em nível editorial e aviso de conteúdo quando aplicável. Não criar promessa enganosa.

**Saída:** pacote de metadados.

## Gate 11 — Aprovação e handoff
Conferir checklist, congelar versão do roteiro/áudio, gerar índice e entregar para FASE B. Mudanças posteriores exigem changelog e identificação dos segmentos afetados.

**Saída:** `EDITORIAL_HANDOFF` com status `APPROVED_FOR_PHASE_B`.

## Regra de bloqueio
A FASE B não deve receber como aprovado um roteiro com claims críticos não resolvidos, áudio sem versão identificada ou promessa editorial inconsistente. Pendências não críticas podem ser entregues somente se explicitadas e aceitas pelo Diretor Geral.
