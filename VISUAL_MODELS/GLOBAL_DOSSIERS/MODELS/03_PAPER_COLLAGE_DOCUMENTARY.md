# MODELO 03 — PAPER COLLAGE DOCUMENTARY

**Identidade:** colagem documental de papel  
**Versão:** 1.0.0 — modelo canônico Global Dossiers

> **Identidade canônica:** PAPER_COLLAGE_DOCUMENTARY. Este documento é a especificação normativa do modelo dentro do Laboratório Vox.
> O modelo é escolhido uma vez por episódio e permanece bloqueado até o encerramento. Elementos de outros meios podem aparecer como assets subordinados, sem alterar a identidade dominante.
> **Governança:** prevalecem as regras globais de VISUAL_MODELS/GLOBAL_DOSSIERS/GOVERNANCE_v1.1.0.md, o catálogo de cinco modelos e o contrato B–C vigente.

## 1. Definição

Linguagem editorial composta por recortes físicos de papel. A cena parece uma página, mesa ou quadro editorial artesanal. A montagem dos elementos de papel comunica a ideia central da narração. Não exige lógica investigativa: pode representar acontecimentos, comparações, metáforas, objetos e explicações.

## 2. Materiais documentados nas fontes

O estilo Vox 4 e o VOX PROMPT descrevem hand-cut documentary paper collage sobre newsprint envelhecido e mapas de arquivo; fotografias P&B em halftone; bordas irregulares; papel rasgado; fita; tiras datilografadas; carimbos; fios e alfinetes quando a história exige conexões; paleta tan, ink black e halftone gray, com um acento vermelho e mostarda secundária; grão de impressão, fibras e sombras suaves.

O prompt-fonte recomenda um elemento principal dominante, no máximo 2–3 elementos de apoio e espaço negativo generoso. Tratar isso como orientação composicional, não como proporção matemática rígida para todas as cenas.

## 3. Composição

Um hero element carrega a ideia central. Os elementos de apoio contextualizam ou comparam. A superfície de papel unifica. A hierarquia vem de escala, posição, contraste, sobreposição e direção. Bordas e sombras devem comunicar materialidade física.

## 4. Movimento

- recortes entram um por vez, de trás para frente;
- elementos deslizam e assentam;
- fita é pressionada;
- tiras datilografadas entram;
- carimbo ou marca aparece;
- fio ou seta se desenha quando necessário;
- papel é revelado, rasgado ou sobreposto;
- pequenas pausas permitem leitura.

O prompt antigo contém divergência temporal: há uma versão com 0–7 s e 7–10 s, outra com 0–3 s e 3–4 s, e instruções de duração diferentes. Não transportar esses tempos. O padrão do projeto é geração de no máximo cinco segundos, com cronograma coerente dentro desse limite.

Câmera fixa é uma opção segura e recorrente nas fontes, mas não uma obrigação universal. Movimento discreto pode ser usado quando a composição exigir e sem cortar informação.

## 5. Câmera

Plano editorial estável ou profundidade curta entre camadas. Push-in discreto ou pan curto são permitidos quando necessários. Não usar órbitas, travessias FPV ou câmera cinematográfica que converta a página em mundo tridimensional; isso desloca a identidade para Diorama.

## 6. Tipografia

Tiras datilografadas, manchetes, etiquetas e carimbos podem integrar a composição. Texto gerado por IA não é confiável para informação factual. Datas, nomes, números e títulos essenciais devem ser aplicados por processo controlado. Texto pseudo-legível não deve simular documento autêntico.

## 7. Fronteiras

- Archival Investigation é definido por evidências e conexões investigativas.
- Paper Collage é definido pela montagem editorial física de papel.
- Cartographic Editorial exige geografia como estrutura da explicação.
- Cinematic Paper Diorama exige um mundo tridimensional coerente explorado pela câmera.

## 8. Prompt Master — imagem

    STYLE LOCK: PAPER COLLAGE DOCUMENTARY. Create a premium hand-cut documentary paper collage made from aged newsprint, archival map paper, halftone photographic cutouts, torn paper edges, restrained masking tape, typewriter strips and layered paper shadows.

    SCENE IDEA: [visualize the central idea, not every literal word].
    HERO ELEMENT: [one dominant subject carrying the scene].
    SUPPORTING ELEMENTS: [no more than two or three, each with a clear purpose].
    SURFACE: [aged newsprint, archival map, ledger, paper board or other relevant paper].
    MATERIALITY: visible cut edges, paper fibers, print grain, halftone texture and soft separation shadows.
    PALETTE: archival tan, ink black, halftone gray, one hot red accent and restrained mustard secondary.
    COMPOSITION: [relative positions, hierarchy, overlap and negative space].
    TEXT CONTROL: [exact short approved label or explicitly no text]. No invented document copy.
    CONTINUITY: keep recurring subjects and props identical across scenes.
    NEGATIVE: no clean vector illustration, no glossy CGI, no photorealistic live-action as dominant composition, no cinematic 3D diorama, no clutter, no gradients, no watermark, no logos.

## 9. Prompt Master — animação

    Transform the approved image into a PAPER COLLAGE DOCUMENTARY animation lasting [3–5 seconds, never over 5 seconds]. The provided image is the approved final composition. Preserve all elements, proportions, positions, textures and text.

    INITIAL STATE: [background plate and elements present].
    ASSEMBLY: [only the selected paper pieces enter or are revealed, back to front].
    PRIMARY ACTION: [one action: slide, settle, reveal, tear, stamp, draw or press].
    SECONDARY MOTION: [subtle and subordinate].
    CAMERA: locked by default; restrained movement only when specified.
    CADENCE: handcrafted stepped motion or controlled editorial easing, consistent with the chosen scene.
    FINAL HOLD: match the approved composition and remain readable.
    AUDIO: no narration or dialogue; optional restrained diegetic paper sound only.
    NEGATIVE: no layout redesign, no object replacement, no morphing, no random text, no repeated zoom, no glossy CGI.

## 10. Handoff específico

Registrar layer_id, file_id, layer_order, position, scale, crop, paper_material, shadow, initial_state, final_state, motion_path, timing, text overlay, continuity reference e asset source.

## 11. Identidade e bloqueio do episódio

O valor de visual_model_id para este modelo é PAPER_COLLAGE_DOCUMENTARY. Todas as cenas do episódio devem manter esse mesmo identificador. Um mapa, fotografia, documento, gráfico ou recorte usado como elemento secundário não muda o modelo do episódio. Se a gramática dominante da cena começar a pertencer a outro modelo, redesenhar a composição dentro do modelo bloqueado, em vez de trocar a identidade no meio do episódio.
