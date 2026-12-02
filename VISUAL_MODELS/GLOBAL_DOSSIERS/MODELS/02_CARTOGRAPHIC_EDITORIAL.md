# MODELO 02 — CARTOGRAPHIC EDITORIAL

**Identidade:** composição cartográfica editorial  
**Versão:** 1.0.0 — modelo canônico Global Dossiers

> **Identidade canônica:** CARTOGRAPHIC_EDITORIAL. Este documento é a especificação normativa do modelo dentro do Laboratório Vox.
> O modelo é escolhido uma vez por episódio e permanece bloqueado até o encerramento. Elementos de outros meios podem aparecer como assets subordinados, sem alterar a identidade dominante.
> **Governança:** prevalecem as regras globais de VISUAL_MODELS/GLOBAL_DOSSIERS/GOVERNANCE_v1.1.0.md, o catálogo de cinco modelos e o contrato B–C vigente.

## 1. Definição

A geografia é a estrutura da explicação. O espectador precisa compreender onde algo ocorreu, como os lugares se relacionam, que caminho foi percorrido, qual escala está sendo mostrada e como o espaço influencia os acontecimentos.

## 2. Materiais

Cartas náuticas, mapas topográficos, mapas históricos, mapas urbanos, bases cartográficas contemporâneas, linhas costeiras, fronteiras, rios, estradas, ferrovias, coordenadas, escalas, marcadores, rotas e legendas. Fotografias e recortes de embarcações, veículos, edifícios e personagens são recursos complementares, subordinados à leitura espacial.

A textura pode ser histórica ou contemporânea. A identidade é definida pela centralidade da informação geográfica, não pela idade do papel.

## 3. Composição

1. Região ou mapa principal.
2. Área de interesse.
3. Origem, destino e pontos relevantes.
4. Rota ou relação espacial.
5. Elementos de contexto.

A escala deve ser escolhida para a informação da cena. Não mostrar mapa global quando a informação exige detalhe local. Manter orientação e proporções.

## 4. Movimento

- desenhar uma rota com geometria fornecida;
- mover marcador sobre trajeto;
- destacar região;
- aproximar ou afastar escala;
- comparar territórios;
- revelar camadas cartográficas;
- posicionar veículos ou embarcações sobre trajetos;
- percorrer mapa com pan controlado.

A IA não pode inventar rotas, fronteiras, posições, distâncias ou nomes. Dados espaciais devem vir de fontes verificáveis.

## 5. Câmera e escala

Top-down ou visão ortográfica como padrão. Zooms e pans são permitidos para mudança de escala ou percurso, mantendo a geometria e a orientação. Perspectiva inclinada somente quando não comprometer a leitura. Não deformar mapas para criar movimento.

## 6. Tipografia

Nomes, datas, coordenadas, escala e legendas precisam ser exatos. Texto gerado por IA não é fonte de dados. Rótulos essenciais devem ser aplicados ou revisados em pós-produção.

## 7. Fronteiras

- Mapa como textura de fundo não basta para classificar Cartographic.
- Se a investigação e as evidências organizam a cena, Archival Investigation é mais adequado.
- Se o mapa é apenas um recorte numa composição editorial de papel, Paper Collage é mais adequado.
- Um mapa animado dentro de Mixed Media não altera automaticamente a identidade do episódio.

## 8. Prompt Master — imagem

    STYLE LOCK: CARTOGRAPHIC EDITORIAL. Create a clear editorial cartographic visualization in which geographic information is the main narrative structure.

    GEOGRAPHIC SOURCE: [named map/base/source and provenance].
    REGION AND EXTENT: [exact geographic area].
    HERO INFORMATION: [route, location, border, distance, movement or spatial relationship].
    SUPPORTING ASSETS: [ships, vehicles, buildings, people, documents; subordinate to the map].
    ORIENTATION AND SCALE: [north/orientation, scale, projection if known, visible extent].
    COMPOSITION: [map framing, origin/destination, labels, negative space].
    PALETTE AND MATERIAL: [approved episode palette and map treatment].
    LABELS: [exact verified labels, or no readable text].
    ACCURACY: preserve verified geography, route geometry, boundaries, distances and relative positions. Do not invent geographic facts.
    NEGATIVE: no distorted coastlines, fake borders, invented labels, decorative route lines, generic map texture replacing real geography, clutter, watermark.

## 9. Prompt Master — animação

    Animate the approved CARTOGRAPHIC EDITORIAL scene for [3–5 seconds, never over 5 seconds]. Preserve the map geometry, orientation, scale relationships and approved final layout.

    INITIAL MAP EXTENT: [defined region].
    PRIMARY GEOGRAPHIC ACTION: [route draw, marker movement, regional highlight, scale transition or map-layer reveal].
    PATH DATA: [explicit route geometry or ordered coordinates; never infer].
    CAMERA: [top-down/orthographic by default; explicit pan or scale move only].
    LABEL BEHAVIOR: labels remain attached to their correct locations and stay legible.
    TIMING: [start, movement, arrival, readable hold].
    FINAL STATE: match approved map and all verified positions.
    NEGATIVE: no route invention, no geographic warping, no label drift, no incorrect scale, no random zoom, no camera roll.

## 10. Handoff específico

Registrar map_source, license, coordinate reference/projection quando conhecida, geographic_extent, scale, orientation, coordinates, route_geometry, ordered waypoints, marker positions, label strings, source for each geographic claim e map asset ID. A Fase C deve usar dados originais quando disponíveis, não reconstruir coordenadas a partir de uma imagem raster.

## 11. Identidade e bloqueio do episódio

O valor de visual_model_id para este modelo é CARTOGRAPHIC_EDITORIAL. Todas as cenas do episódio devem manter esse mesmo identificador. Um mapa, fotografia, documento, gráfico ou recorte usado como elemento secundário não muda o modelo do episódio. Se a gramática dominante da cena começar a pertencer a outro modelo, redesenhar a composição dentro do modelo bloqueado, em vez de trocar a identidade no meio do episódio.
