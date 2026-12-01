# 04 — MIXED MEDIA MOTION GRAPHICS
## Motion design de mídia mista

### Identidade e promessa
Um sistema de motion design editorial combina mídias diferentes — fotografia, tipografia, formas, mapas, dados, recortes, textura e ilustração — em uma gramática visual coesa. O episódio é organizado por sistemas gráficos e transformações visuais, não por uma superfície de papel ou um arquivo físico.

### Gramática visual
- Campos de cor, grids, formas geométricas e hierarquia tipográfica.
- Fotografia recortada, halftone, mapas, diagramas, gráficos e texturas.
- Transições motivadas por relações visuais ou narrativas.
- Vermelho `#d0312d` como destaque principal, com paleta secundária definida por episódio.
- Consistência de espessura de linha, contorno, escala, easing, tipografia e ícones.

### Módulo interno exclusivo: `FLAT_VECTOR_2D`
Não é um modelo independente. Pode dominar uma cena ou sequência dentro de Mixed Media.
- Formas planas, silhuetas, ícones e personagens simplificados.
- Diagramas de mecanismo, comparações, fluxos abstratos e mudanças de estado.
- Contornos, espessuras, paleta e proporções consistentes.
- Animação de formas, conexões, montagem/desmontagem e transformação.
- Não misturar vetores aleatórios com fotografia/colagem sem uma regra de integração.
- Em novas entregas: `visual_model_id = MIXED_MEDIA_MOTION_GRAPHICS`; quando usado, `visual_module_ids` pode conter `FLAT_VECTOR_2D`.

### Composição
Uma ação principal por cena. Mídias variadas precisam compartilhar grid, paleta, ritmo, escala e hierarquia. Cada camada deve ter uma função. Evitar colagem indiscriminada ou estética de apresentação corporativa genérica.

### Movimento permitido
Transformação de forma; diagrama construído em etapas; texto cinético pontual; gráfico que cresce conforme dado; recorte que revela relação; máscara; parallax discreto; slide/pop com easing consistente; transição de escala motivada. Whip-pan/overshoot somente se justificados e não repetidos mecanicamente.

### Movimento proibido como padrão
Pop em todo objeto; zoom contínuo; textos pulando sem semântica; gráficos sem fonte; ícones decorativos; alternância de estilos de ilustração; transições chamativas sem função.

### Tipos de cena ideais
- Explicação de mecanismo.
- Comparação quantitativa.
- Sequência de causa e efeito.
- Estrutura organizacional/rede.
- Conceito abstrato.
- Mudança de estado.
- Relação entre variáveis.
- Síntese gráfica de argumento.

### Prompt de imagem — estrutura
Definir a ideia e a função; linguagem gráfica; grid; forma dominante; mídias combinadas; paleta; tipografia/áreas de texto; profundidade; hierarquia; espaço negativo; consistência com cenas anteriores. Se usar Flat Vector, declarar o módulo interno e as regras vetoriais.

### Prompt de animação — estrutura
Definir estado inicial; sequência de transformação; ordem de entrada; easing; velocidade; ponto de atenção; estado final; elementos travados; limites de movimento e preservação da geometria. Máximo 5s.

### QC específico
- Todas as mídias pertencem à mesma direção de arte?
- A ação principal é compreensível?
- Gráficos e números têm fonte?
- O módulo Flat Vector está corretamente subordinado a Mixed Media?
- A animação esclarece um mecanismo ou apenas decora?
