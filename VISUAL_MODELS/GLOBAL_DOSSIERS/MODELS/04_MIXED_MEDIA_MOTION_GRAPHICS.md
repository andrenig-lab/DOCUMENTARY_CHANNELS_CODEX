# MODELO 04 — MIXED MEDIA MOTION GRAPHICS

**Identidade:** motion design editorial de mídia mista  
**Versão:** 1.0.0 — modelo canônico Global Dossiers

> **Identidade canônica:** MIXED_MEDIA_MOTION_GRAPHICS. Este documento é a especificação normativa do modelo dentro do Laboratório Vox.
> O modelo é escolhido uma vez por episódio e permanece bloqueado até o encerramento. Elementos de outros meios podem aparecer como assets subordinados, sem alterar a identidade dominante.
> **Governança:** prevalecem as regras globais de VISUAL_MODELS/GLOBAL_DOSSIERS/GOVERNANCE_v1.1.0.md, o catálogo de cinco modelos e o contrato B–C vigente.

## 1. Definição

Composição editorial de motion design que combina fotografia recortada, formas gráficas, campos de cor, texturas, anotações, diagramas, mapas simplificados e elementos tipográficos. É híbrida por natureza, mas governada por uma direção de arte coerente.

## 2. Materiais documentados no repositório

O material Mixed Media descreve campos de cor sólida; recortes fotográficos com borda branca; halftone; paper scraps e fita; anotações manuais; gráficos abstratos; mapas animados; comparações de escala; entradas snappy; ease-out; overshoot; slide/pop; push-ins; whip-pans/page turns e parallax. O repositório recomenda evitar texto legível gerado e inserir títulos/legendas na pós-produção.

## 3. Composição

Uma ideia central por cena. Elemento principal dominante, com apoios subordinados. Composições divididas, comparativas ou sequenciais. Campos de cor separam argumentos. Gráficos devem ser integrados à composição, não transformar a cena em dashboard. Fotografia recortada é elemento de design, não vídeo live-action dominante.

## 4. Movimento

- slide, pop e overshoot;
- desenho de linhas e anotações;
- gráficos que crescem, diminuem ou se revelam;
- parallax moderado;
- push-in pontual;
- whip-pan ou page-turn quando a mudança narrativa justificar;
- elementos secundários em movimento somente quando não competirem com a ação principal.

Uma ação dominante por vez. Evitar coreografia excessiva.

## 5. Câmera

Composição plana ou com parallax editorial. Push-in, pan e whip-pan são opções pontuais. Não criar profundidade física contínua nem atravessar um cenário de papel; isso pertence ao Diorama.

## 6. Tipografia e dados

Dados, valores, unidades, logos e bandeiras precisam ser autênticos e validados. Preferir texto e legendas aplicados em pós-produção. Não permitir que o gerador invente números, marcas ou rótulos.

## 7. Fronteiras

- Paper Collage é dominado por materialidade de papel envelhecido e montagem artesanal.
- Flat Vector é dominado por ilustração vetorial consistente, sem mistura fotográfica.
- Diorama é um espaço tridimensional físico.
- Mixed Media é uma composição editorial de linguagens gráficas e fotográficas combinadas.

## 8. Prompt Master — imagem

    STYLE LOCK: MIXED MEDIA MOTION GRAPHICS. Create a coherent editorial motion-design composition combining selected photographic cutouts, solid color fields, graphic shapes, restrained paper textures, hand-drawn annotations and clear data visuals.

    SCENE: [single narrative idea].
    HERO: [dominant image, photograph, object, chart or graphic].
    MEDIA MIX: [explicitly list the materials used and their roles].
    SUPPORTING ELEMENTS: [only essential secondary elements].
    COMPOSITION: [layout, hierarchy, overlap, negative space].
    PALETTE: [approved episode palette].
    DATA AND IDENTITY: [exact validated values, logos, flags or source assets].
    TEXT CONTROL: [exact text for post-production or no visible text].
    NEGATIVE: no dominant live-action footage, no full paper-collage identity, no pure flat-vector-only identity, no cinematic paper-diorama environment, no fabricated data, no pseudo-text, no clutter, no watermark.

## 9. Prompt Master — animação

    Animate the approved MIXED MEDIA MOTION GRAPHICS composition for [3–5 seconds, never over 5 seconds]. Preserve the approved design, assets, proportions, colors and final layout.

    PRIMARY ACTION: [one dominant slide, pop, chart build, annotation draw, reveal or parallax action].
    SECONDARY ACTION: [optional, limited and subordinate].
    CAMERA: [fixed, push-in, pan or whip-pan; one clearly specified move only].
    EASING: [ease-out, restrained overshoot or other explicit behavior].
    TIMING: [entry, action, settle and readable hold].
    FINAL STATE: match the approved image.
    NEGATIVE: no random motion, no competing actions, no asset replacement, no data changes, no text hallucination, no camera shake.

## 10. Handoff específico

Registrar media_type, asset_source, color_field, graphic_layer, layer_order, position, animation_type, easing, parallax_depth, camera_move, exact_data, text_overlay, license/provenance e continuity references.

## 11. Identidade e bloqueio do episódio

O valor de visual_model_id para este modelo é MIXED_MEDIA_MOTION_GRAPHICS. Todas as cenas do episódio devem manter esse mesmo identificador. Um mapa, fotografia, documento, gráfico ou recorte usado como elemento secundário não muda o modelo do episódio. Se a gramática dominante da cena começar a pertencer a outro modelo, redesenhar a composição dentro do modelo bloqueado, em vez de trocar a identidade no meio do episódio.

## 12. Módulo FLAT VECTOR 2D

FLAT VECTOR 2D é um módulo interno de MIXED_MEDIA_MOTION_GRAPHICS, não um sexto modelo. Quando selecionado como técnica de uma cena, preservar a identidade do episódio e aplicar as regras específicas de desenho vetorial, consistência de personagens, formas, paleta, contornos e animação definidas em MODULE_FLAT_VECTOR_2D.md. Não permitir que o módulo substitua o modelo principal no manifesto do episódio.
