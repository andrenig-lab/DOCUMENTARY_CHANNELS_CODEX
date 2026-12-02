# Arquitetura do Asset Intelligence

**Modo aprovado:** INVESTIGAÇÃO VISUAL APROFUNDADA.  
**Estado:** runtime compartilhado ampliado; a aprovação de direitos e a aprovação editorial/visual permanecem humanas e independentes.

## Fluxo e autoridade

```mermaid
flowchart LR
  A[FASE A: afirmações e evidências aprovadas] --> Q[Plano de consultas por cena e investigação complementar]
  B[FASE B: plano visual aprovado] --> Q
  Q --> P[Catálogos públicos: Commons, LOC, Internet Archive, Openverse]
  P --> C[Candidatos e fonte original]
  C --> R[Revisão de procedência, contexto e direitos]
  R --> D[Download restrito e inspeção local]
  D --> I[Inventário JSONL + índice de documentos + hash]
  I --> K[Core Source/Asset por episódio]
  K --> H[Entrega B→C somente após gates existentes]
  C --> E[Descoberta editorial documentada] --> A
```

Asset Intelligence sugere fontes, candidatos e descobertas; não muda roteiro, claims, áudio ou aprovação visual. Uma evidência que possa mudar a compreensão de um evento volta à FASE A. A FASE B escolhe e aprova o uso visual. A FASE C só recebe ativos elegíveis segundo o contrato ativo e o gate de direitos do projeto.

## Componentes implementados

- `asset_intelligence.py`: pesquisa, download limitado por host/tamanho, hash SHA-256, inspeção de imagem/vídeo/PDF, amostragem de quadros, extração PDF e avaliação de candidatos.
- `resolve_internet_archive.py`: resolve arquivo público a partir dos metadados do item; URLs não são adivinhadas.
- `core_adapter.py`: cria Source/Asset do Core com IDs por fonte/episódio; verifica que o arquivo baixado está dentro do workspace e que o hash confere.
- `asset_inventory.jsonl`: histórico append-only de candidatos, aquisição e inspeção. Campos originais do provedor permanecem em `metadata` e nas chaves legadas do registro.
- `asset-record.schema.json`: registro aditivo alinhado com os campos de ASSET_ID pedidos nesta tarefa. `additionalProperties` preserva campos de origem ainda não mapeados.
- `document_index.schema.json`: páginas, texto, coordenadas, tabelas, OCR, arquivos extraídos e ligações ao PDF original.
- Skills Asset Research and Rights (pesquisa claim-first) e FASE C existente; o contrato B→C ativo não foi alterado.

## Duas escalas de pesquisa

1. **Orientada à cena/claim:** entidade, evento, local, período, objeto, produto e evidência primária; candidatos são comparados por relevância, autenticidade, contexto, qualidade da fonte, valor visual e clareza de licença.
2. **Complementar:** pesquisa de documentos, mapas, instalações, produtos, registros públicos, imagens históricas e filmes fora dos itens já listados no storyboard. Descobertas factuais seguem para avaliação editorial da FASE A.

A pesquisa semântica e a formulação de consultas são feitas pelo agente a partir da narração e do planejamento aprovado. O ranking lexical do runtime é triagem, não avaliação semântica, autenticidade ou verdade.

## Document Intelligence

`extract-document` usa PyMuPDF opcional para texto por página, blocos com caixas, extração de tabela quando disponível, menções candidatas de datas/entidades, extração de imagens e renderização de página inteira. Isso conserva o original e mantém os artefatos associados a `source_document` + SHA-256 + página. Datas e entidades heurísticas são pistas, não fatos aprovados. A implementação não inventa uma descrição de gráfico; tabelas e renderizações devem ser revistas visualmente.

OCR só é tentado com `--ocr` e depende do mecanismo/Tessdata configurado para PyMuPDF. O índice registra `APPLIED`, `APPLIED_NO_TEXT`, `FAILED` ou `NOT_REQUESTED`. Se o OCR não estiver instalado, o erro aparece por página em vez de substituir o conteúdo silenciosamente.

## Vídeo

Pesquisa cobre Internet Archive, Library of Congress e Wikimedia Commons. `inspect --sample-frames N` fornece quadros distribuídos para revisão visual; não há detecção automática de cenas neste runtime. `cut-video` cria um MP4 derivado somente se houver uma revisão JSON com SHA-256 exato, `RIGHTS_VERIFIED`, URL original, licença, data de revisão e `derive_clip` autorizado. O arquivo original é preservado; o corte recebe sidecar de timecode/hash e permanece `PENDING_REVIEW`, `publication_eligible=false`.

YouTube fica como referência externa com URL/canal/timestamps. Não existe downloader implementado. A duração curta do trecho não autoriza download ou publicação.

## Biblioteca, armazenamento e relação com A/B/C

Metadados e código entram no Git; mídia, caches, downloads e derivados ficam fora do Git. A pasta de episódio é a fronteira de armazenamento/registro usada pelo adaptador Core. O MCP potencial de Flow deve usar staging local separado, mas atualmente não está habilitado; Flow exige 18+ e não foi conectado nesta sessão.

Não reutilizar o schema proposto em `PHASE_B/ASSET_MANIFEST_SPEC_v1.0.0.md` como contrato ativo. A saída detalhada permanece um registro de pesquisa/sidecar e só é mapeada para a entrega B→C através dos contratos existentes.

## Limites atuais

- Fontes com conector runtime: Wikimedia Commons, Library of Congress, Internet Archive e Openverse (imagens, resultados apenas).
- Openverse é agregador: só descobre candidatos; URL de download fora da allowlist não é baixada pelo runtime.
- Direitos desconhecidos ou pendentes nunca passam a aprovados por score ou metadado do provedor.
- Sem embeddings, busca vetorial, reconhecimento automático confiável de entidades, descrição automática de gráficos, detecção de cenas, licença automática ou aprovação automática.
- PyMuPDF é opcional e AGPL-3.0; implantação comercial requer revisão de licença ou licença comercial. Docling é MIT, mas sua pilha/modelos têm dependências e licenças próprias; não foi instalado por padrão.
- Nenhum episódio piloto foi criado nesta tarefa.
