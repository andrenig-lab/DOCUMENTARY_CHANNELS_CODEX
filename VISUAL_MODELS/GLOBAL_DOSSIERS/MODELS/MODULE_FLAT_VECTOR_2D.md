# MÓDULO INTERNO — FLAT_VECTOR_2D

> **Status normativo:** módulo interno exclusivo de `MIXED_MEDIA_MOTION_GRAPHICS`. Não pode ser selecionado como `visual_model_id` de episódio e não constitui uma sexta identidade visual.
> O conteúdo abaixo foi preservado como gramática especializada de vetores 2D, subordinada ao modelo Mixed Media.

**Identidade:** ilustração vetorial explicativa 2D  
**Versão:** 1.0.0 — módulo interno de MIXED_MEDIA_MOTION_GRAPHICS

## 1. Definição

Linguagem construída com ilustração vetorial 2D: formas geométricas limpas, cores sólidas, ícones, diagramas, gráficos e personagens ilustrados consistentes. Conceitos abstratos, sistemas, processos, relações e comparações são traduzidos em formas visuais claras.

## 2. Materiais e acabamento

- formas geométricas vetoriais;
- ícones e personagens 2D;
- diagramas, fluxogramas, gráficos e comparações;
- linhas, setas, contornos e áreas de cor sólida;
- paleta controlada e contraste claro;
- textura mínima ou inexistente.

Não usar papel envelhecido, fibras, retícula de jornal, recortes fotográficos ou sombras físicas de papel como material dominante. Esses elementos pertencem a outras identidades.

## 3. Composição

Uma ideia principal por cena. Hierarquia por tamanho, cor, posição e contraste. Formas simples, alinhamento consistente, espaço negativo e fluxo de leitura evidente. Elementos decorativos sem função explicativa devem ser removidos.

## 4. Movimento

Construção progressiva, desenho de linhas, crescimento de barras, conexão de elementos, transformação geométrica, mudança de estado de ícones, expansão de diagramas e movimento simples de personagens. Manter geometria, contornos, escala e aparência consistentes.

## 5. Câmera

Câmera fixa como padrão. Escala discreta e pan curto somente quando o diagrama exceder a área visível. Transições geométricas são permitidas. Não usar profundidade física de diorama ou câmera atravessando cenários.

## 6. Tipografia e dados

Sans-serif legível. Rótulos curtos. Gráficos com valores, unidades e escalas exatos. Texto e números factuais devem ser inseridos por processo controlado quando necessário. Ícones não substituem explicações que precisam ser explícitas.

## 7. Fronteira com Mixed Media

Flat Vector usa uma gramática consistente de formas e ilustração vetorial. Mixed Media combina materiais diferentes: fotografias recortadas, campos de cor, texturas, papel, anotações e gráficos. Fotografia recortada não deve ser introduzida no Flat Vector como se fosse um elemento vetorial comum.

## 8. Prompt Master — imagem

```text
STYLE LOCK: FLAT VECTOR EXPLAINER. Create a clean, coherent 2D vector illustration. Use simple geometric shapes, consistent outlines, solid fills, controlled colors and clear visual hierarchy.

CORE CONCEPT: [single idea explained by this narration segment].
HERO SHAPE OR CHARACTER: [one dominant vector subject].
SUPPORTING ELEMENTS: [only necessary icons, shapes or diagram components].
GEOMETRY: [proportions, alignment, outline weight, shape language].
PALETTE: [approved episode colors and their roles].
LAYOUT: [hierarchy, reading direction, negative space].
TEXT: [exact text to render, or no text].
CONSISTENCY: preserve recurring character, icon and object design.
NEGATIVE: no photography, no photorealism, no paper collage, no newsprint, no halftone texture, no tape, no physical paper shadows, no 3D render, no glossy gradients, no clutter, no watermark.
```

## 9. Prompt Master — animação

```text
Animate the approved FLAT VECTOR EXPLAINER composition for [3–5 seconds, never over 5 seconds]. Preserve the approved geometry, colors, outlines, proportions and final positions.

INITIAL STATE: [starting vector state].
PRIMARY ACTION: [build, draw, connect, expand, transform or change state].
MOTION PATH: [explicit path and direction].
SECONDARY ACTION: [only if necessary].
CAMERA: fixed by default; use only a restrained explicit move if needed.
TIMING: [build duration, settle, readable hold].
FINAL STATE: match the approved reference.
NEGATIVE: no shape morphing that changes identity, no inconsistent line weight, no random icons, no texture drift, no photorealism, no camera shake.
```

## 10. Handoff específico

Quando disponível, entregar SVG ou assets vetoriais editáveis; caso contrário, identificar claramente o raster e não alegar que é vetor. Registrar shape_id, layer_id, geometry, position, scale, fill, stroke, stroke_width, animation states, keyframes, easing, text, validated data and continuity identifiers.

## Governança do módulo

- `visual_model_id` permanece `MIXED_MEDIA_MOTION_GRAPHICS`.
- `FLAT_VECTOR_2D` pode ser registrado como módulo quando a cena usar exclusivamente ou predominantemente a gramática vetorial 2D dentro do sistema Mixed Media.
- Não importar materiais de colagem, fotografia ou diorama como gramática dominante do módulo.
- O módulo herda as regras globais de aprovação, timestamps, continuidade, prompts e QC.
