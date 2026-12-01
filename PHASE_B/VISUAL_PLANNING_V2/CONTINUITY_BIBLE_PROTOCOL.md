# CONTINUITY BIBLE — PROTOCOLO

Criar um registro por episódio. Cada entidade recorrente recebe ID estável.

## Categorias
- Pessoas/personagens: aparência representacional, roupa, idade aparente apenas se relevante e sustentada, pose, proporções, objetos associados.
- Lugares: período, arquitetura, geografia, orientação, clima, materiais.
- Objetos: forma, cor, escala, desgaste, posição, estado.
- Documentos: tipo, data, proveniência, layout e condição.
- Mapas: fonte, projeção, orientação, topônimos, fronteiras e período.
- Sistema gráfico: paleta, tipografia, espessura de linha, ícones, grids, easing.
- Dioramas: escala, materiais, iluminação, posição relativa, profundidade.

## Registro mínimo
`continuity_id`, `entity_type`, `canonical_description`, `must_remain`, `allowed_variations`, `reference_asset_ids`, `first_scene_id`, `last_scene_id`.

## Regras
- Não alterar silenciosamente identidade, roupa, proporção, cor, arquitetura, mapa ou posição.
- Registrar variações intencionais.
- Reutilizar referências aprovadas quando a ferramenta permitir.
- Uma nova geração deve ser comparada com a referência anterior.
