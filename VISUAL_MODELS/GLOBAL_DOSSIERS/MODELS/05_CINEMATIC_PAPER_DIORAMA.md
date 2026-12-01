# MODELO 05 — CINEMATIC PAPER DIORAMA

**Identidade:** diorama cinematográfico de papel  
**Versão:** 1.0.0 — modelo canônico Global Dossiers

> **Identidade canônica:** CINEMATIC_PAPER_DIORAMA. Este documento é a especificação normativa do modelo dentro do Laboratório Vox.
> O modelo é escolhido uma vez por episódio e permanece bloqueado até o encerramento. Elementos de outros meios podem aparecer como assets subordinados, sem alterar a identidade dominante.
> **Governança:** prevalecem as regras globais de VISUAL_MODELS/GLOBAL_DOSSIERS/GOVERNANCE_v1.1.0.md, o catálogo de cinco modelos e o contrato B–C vigente.

## 1. Definição

Mundo documental tridimensional construído como maquete artesanal de papel, jornal, papelão e objetos recortados. A cena representa um espaço físico com profundidade, iluminação e relações espaciais coerentes. A câmera explora esse ambiente. Não é apenas uma colagem plana com zoom.

## 2. Materiais e acabamento

O material diorama-doc.md descreve cenários de jornal e papelão, figuras halftone, tarjas pretas nos olhos quando aplicável, burnt orange como acento, tipografia letterpress, iluminação quente de tungstênio, profundidade de campo macro/tilt-shift e acabamento stop-motion. O vídeo 7 é a referência mais clara de ambientes tridimensionais; o vídeo 6 será usado como referência complementar de técnicas e variações editoriais.

## 3. Composição

Um set ou ambiente por cena. Elemento principal, apoios em primeiro plano/meio/fundo, escala coerente e espaço para movimento de câmera. A composição deve funcionar como cenário físico, não como página plana.

## 4. Movimento e câmera

Movimentos possíveis: push-in, tracking lateral, dive entre camadas, travessia de primeiro plano para fundo, revelação por perspectiva, macro e plano aberto. Uma trajetória principal por clipe. O repositório descreve fake-oner com continuidade de câmera e motion blur de entrada/saída como técnica possível, não como obrigação.

Não impor movimento agressivo em toda cena. A continuidade espacial é mais importante que a velocidade.

## 5. Luz e profundidade

Luz quente direcional, sombras físicas entre camadas, profundidade de campo controlada, grão e poeira discretos. Desfoque de primeiro plano só quando o elemento principal permanecer legível. Não usar material plástico ou CGI glossy.

## 6. Tipografia

Pequenos rótulos letterpress podem integrar o cenário. Textos longos, datas e dados factuais devem ser aplicados ou revisados por processo controlado. Não permitir manchetes aleatórias geradas no ambiente.

## 7. Fronteiras

- Paper Collage: composição editorial plana ou em camadas rasas.
- Mixed Media: composição gráfica híbrida.
- Diorama: mundo físico coerente em profundidade, com câmera explorando o espaço.

## 8. Prompt Master — imagem

    STYLE LOCK: CINEMATIC PAPER DIORAMA. Build a physically coherent miniature documentary world made from aged newsprint, paperboard, cardboard, cut paper and handcrafted set materials.

    WORLD: [specific environment and historical/contextual setting].
    HERO OBJECT OR ACTION: [dominant subject].
    FOREGROUND: [near-lens elements].
    MIDGROUND: [main action and structures].
    BACKGROUND: [environment and depth].
    MATERIALS: visible paper fibers, printed newsprint, cardboard edges, handmade cutouts and physical layered construction.
    LIGHTING: warm directional tungsten-style light, coherent shadows and controlled contrast.
    LENS AND DEPTH: [perspective, macro/tilt-shift character, depth-of-field behavior].
    PALETTE: sepia, ink black, halftone gray and restrained burnt-orange accent.
    TEXT: [exact short approved label or no text].
    NEGATIVE: no flat paper collage, no clean vector illustration, no plastic materials, no glossy CGI, no photorealistic conventional live-action set, no incoherent scale, no impossible geometry, no watermark.

## 9. Prompt Master — animação

    Animate the approved CINEMATIC PAPER DIORAMA scene for [3–5 seconds, never over 5 seconds]. Preserve the physical world, object scale, geometry, lighting and approved final composition.

    CAMERA START: [exact starting position].
    PRIMARY CAMERA PATH: [one continuous move with direction and distance].
    REVEAL: [what the camera reveals].
    OBJECT MOTION: [only physically plausible movement].
    FOCUS: [focus target and any rack focus].
    CAMERA END: [exact final position and composition].
    CONTINUITY: maintain spatial relationships and matching entry/exit conditions for adjacent clips.
    NEGATIVE: no teleporting, no changing set geometry, no object morphing, no random speed ramps, no impossible camera path, no glossy CGI, no layout drift.

## 10. Handoff específico

Registrar set_id, set layout, object dimensions/relative scale, depth planes, camera_start, camera_end, camera_path, focus target, lighting direction, shadows, continuity anchors, entry/exit frame requirements e assets.

## 11. Identidade e bloqueio do episódio

O valor de visual_model_id para este modelo é CINEMATIC_PAPER_DIORAMA. Todas as cenas do episódio devem manter esse mesmo identificador. Um mapa, fotografia, documento, gráfico ou recorte usado como elemento secundário não muda o modelo do episódio. Se a gramática dominante da cena começar a pertencer a outro modelo, redesenhar a composição dentro do modelo bloqueado, em vez de trocar a identidade no meio do episódio.
