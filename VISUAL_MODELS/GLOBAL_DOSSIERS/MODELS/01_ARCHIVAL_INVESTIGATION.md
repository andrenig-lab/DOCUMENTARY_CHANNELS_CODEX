# MODELO 01 — ARCHIVAL INVESTIGATION

**Identidade:** colagem investigativa de arquivo  
**Versão:** 1.0.0 — modelo canônico Global Dossiers

> **Identidade canônica:** ARCHIVAL_INVESTIGATION. Este documento é a especificação normativa do modelo dentro do Laboratório Vox.
> O modelo é escolhido uma vez por episódio e permanece bloqueado até o encerramento. Elementos de outros meios podem aparecer como assets subordinados, sem alterar a identidade dominante.
> **Governança:** prevalecem as regras globais de VISUAL_MODELS/GLOBAL_DOSSIERS/GOVERNANCE_v1.1.0.md, o catálogo de cinco modelos e o contrato B–C vigente.

## 1. Definição

A cena funciona como uma mesa de evidências, mural de investigação ou dossiê visual. Documentos, fotografias, objetos, locais e conexões são organizados para revelar uma sequência, relação ou contradição. O princípio dominante é a **lógica investigativa**, não simplesmente o uso de papel antigo.

## 2. Materiais e acabamento

- Fotografias históricas P&B em halftone, recortadas ou reproduzidas como arquivo.
- Jornais, relatórios, cartas, fichas, formulários, registros e mapas de arquivo.
- Etiquetas, tarjas, carimbos, clipes, alfinetes e fitas.
- Fios e linhas de conexão somente quando representam relação sustentada pela narrativa.
- Objetos relevantes tratados como evidências documentais.
- Superfícies envelhecidas, fibras, grão de impressão e sombras de recortes.

Paleta de referência: tan/manila, preto de tinta, cinza halftone, vermelho-sinal e mostarda secundária. Os códigos finais precisam ser medidos a partir de frames aprovados; não congelar códigos provisórios.

## 3. Composição

Hierarquia:
1. Evidência principal.
2. Até 2–3 evidências de apoio.
3. Relação entre elementos, quando necessária.
4. Superfície documental contextual.
5. Espaço negativo para leitura.

Cada cena deve responder visualmente: o que está sendo examinado, o que a evidência demonstra e a que informação se conecta? Não acumular documentos sem uma função clara.

## 4. Movimento

Movimentos possíveis:
- revelar documento sob outra folha;
- inserir fotografia ou ficha e assentá-la;
- desenhar uma conexão entre evidências;
- marcar localização ou detalhe;
- aplicar sublinhado, círculo ou tarja;
- carimbar classificação documental quando justificável;
- transferir atenção entre evidências sem zoom automático repetitivo.

Evitar usar fio vermelho, carimbo ou zoom como fórmula em todas as cenas. O movimento deve variar conforme a função narrativa.

## 5. Câmera

Base: composição estável de mesa, mural ou superfície de arquivo. Push-in ou pan curto podem ser usados para guiar leitura. Não transformar a cena em travessia cinematográfica por um mundo 3D; isso pertence ao Diorama.

## 6. Tipografia e precisão

Documentos reais não podem ser falsificados por texto gerado. Datas, nomes, números e trechos essenciais devem ser aplicados por processo controlado. Etiquetas editoriais curtas são permitidas, desde que não sejam confundidas com documento autêntico. Registrar fonte e procedência de toda evidência.

## 7. Fronteiras

- **Versus Paper Collage:** Archival é definido por evidências e relações investigativas; Paper Collage é definido pela composição editorial física de papel.
- **Versus Cartographic:** mapas podem ser evidências, mas não precisam governar a cena. Se escala, orientação e rota organizam a explicação, Cartographic é mais adequado.
- **Versus Mixed Media:** gráficos podem aparecer, mas a materialidade de arquivo e a lógica de evidência permanecem dominantes.

## 8. Prompt Master — imagem

    STYLE LOCK: ARCHIVAL INVESTIGATION. Create a documentary investigative evidence-board composition made from authentic-looking archival paper materials, aged documents, halftone black-and-white photographic cutouts, rough paper edges, restrained tape, evidence labels and carefully justified connection marks. This is an investigative dossier, not a generic paper collage.

    SCENE: [state the single investigative idea represented by this narration segment].
    PRIMARY EVIDENCE: [one dominant document, photograph, object, location record or artifact].
    SUPPORTING EVIDENCE: [no more than two or three items, each with a clear evidentiary relationship].
    RELATION: [explain exactly what connects the elements; do not invent a relationship].
    COMPOSITION: [positions, relative scale, hierarchy, negative space, layer order].
    MATERIALS: aged archival paper, newsprint, halftone print, torn edges, restrained tape, pins and thread only when narratively justified.
    PALETTE: archival tan, ink black, halftone gray, one restrained signal-red accent, optional restrained mustard.
    TEXT CONTROL: [exact approved text, or explicitly no readable text]. Never invent factual document text.
    DOCUMENTARY ACCURACY: distinguish authentic source material from illustrative reconstruction. Preserve names, dates, geography and object identity.
    NEGATIVE: no clean flat-vector identity, no glossy CGI, no cinematic paper-diorama world, no decorative evidence clutter, no fabricated official documents, no illegible pseudo-text, no watermark.

## 9. Prompt Master — animação

    Animate the approved ARCHIVAL INVESTIGATION composition for [3–5 seconds, never over 5 seconds]. Preserve the approved evidence, identity, proportions, final positions and all factual details. Do not replace, redesign or fabricate documents.

    INITIAL STATE: [describe the approved starting state].
    PRIMARY ACTION: [one action: reveal, pin, connect, mark, stamp, or shift attention].
    SECONDARY MOTION: [only if necessary; subtle and subordinate].
    CAMERA: [locked by default, or one restrained move with explicit purpose].
    TIMING: [describe entry, action, settle and readable hold].
    FINAL STATE: match the approved reference composition exactly.
    AUDIO: no generated narration or dialogue; sound effects only if required by the production plan.
    NEGATIVE: no invented writing, no document morphing, no evidence replacement, no random string movement, no repetitive zoom, no camera shake, no layout drift.

## 10. Handoff específico

Além dos campos comuns, informar evidence_id, fonte/procedência, status factual, tipo de evidência, relação sustentada, camada, posição, escala, trajeto de conexão, detalhe a destacar e restrições de manipulação. A Fase C não pode substituir uma evidência real por uma aproximação gerada sem registrar a mudança e obter aprovação editorial quando afetar o significado.

## 11. Identidade e bloqueio do episódio

O valor de visual_model_id para este modelo é ARCHIVAL_INVESTIGATION. Todas as cenas do episódio devem manter esse mesmo identificador. Um mapa, fotografia, documento, gráfico ou recorte usado como elemento secundário não muda o modelo do episódio. Se a gramática dominante da cena começar a pertencer a outro modelo, redesenhar a composição dentro do modelo bloqueado, em vez de trocar a identidade no meio do episódio.
