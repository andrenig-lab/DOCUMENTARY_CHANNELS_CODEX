# Operação do Asset Intelligence

Os comandos são executados na raiz do repositório com a Python `.venv` do projeto. Os arquivos de mídia devem ficar em workspace de episódio fora do Git.

## Pesquisa e avaliação

```powershell
python ASSET_INTELLIGENCE/asset_intelligence.py search --query "Apollo 11 lunar module 1969" --media-type mixed
python ASSET_INTELLIGENCE/asset_intelligence.py score --relevance 5 --authenticity 4 --context-match 5 --source-quality 4 --visual-value 4 --license-clarity 3 --rights-status PENDING
```

Planeje consultas por scene/claim e também uma trilha complementar. Resultados são candidatos. Abra a URL original e faça a avaliação de contexto e direitos.

## Aquisição e inspeção

```powershell
python ASSET_INTELLIGENCE/asset_intelligence.py download --url "https://upload.wikimedia.org/..." --output "D:/documentary-work/episode/assets/candidates"
python ASSET_INTELLIGENCE/asset_intelligence.py inspect --file "D:/documentary-work/episode/assets/candidates/file.jpg"
python ASSET_INTELLIGENCE/asset_intelligence.py inspect --file "D:/documentary-work/episode/assets/candidates/file.mp4" --sample-frames 5
python ASSET_INTELLIGENCE/resolve_internet_archive.py --identifier "item-id" --media-type video
```

Downloads aceitam HTTPS de Wikimedia, LOC e Internet Archive, incluindo redirecionamento validado, e têm limite de 500 MiB. Openverse é pesquisa-only até validar host/fonte. Um download não aprova direitos.

## Documentos PDF

```powershell
python ASSET_INTELLIGENCE/asset_intelligence.py extract-document --file "D:/documentary-work/episode/assets/source.pdf" --output "D:/documentary-work/episode/assets/documents/source" --ocr
```

PyMuPDF não é dependência obrigatória nem incluída no ambiente. A distribuição PyMuPDF é AGPL-3.0; uso comercial precisa de revisão/licença comercial. OCR requer Tesseract/Tessdata compatíveis. O comando deixa o PDF original intacto e escreve `document_index.json`, texto separado por página, tabelas quando suportadas, imagens embutidas e renderizações integrais. OCR não é tentado sem `--ocr`. Revisar cada página e separar OCR inferido do texto digital original.

## Vídeo e corte autorizado

1. Use busca/catálogo e veja quadros amostrados; não invente timecode.
2. Faça uma revisão de direitos do hash exato do arquivo original.
3. Grave o sidecar conforme `ASSET_INTELLIGENCE/rights-review.schema.json`: `source_sha256`, `rights_status: "CLEARED"` (Core), `workflow_status: "RIGHTS_VERIFIED"`, URL original, licença, revisor, data e `allowed_operations: ["derive_clip"]`.
4. Execute:

```powershell
python ASSET_INTELLIGENCE/asset_intelligence.py cut-video --file "D:/documentary-work/episode/assets/original.mp4" --output "D:/documentary-work/episode/assets/derived/clip.mp4" --start 12.5 --end 20.5 --rights-review "D:/documentary-work/episode/assets/reviews/original-rights.json"
```

O comando valida intervalos, ferramenta, hash e permissão de derivação; usa FFmpeg e grava sidecar de procedência. O original não é substituído. O corte continua `PENDING_REVIEW`, e o sidecar o declara inelegível para publicação até nova revisão do hash do derivado.

## Registro e integração

`append_inventory` escreve um JSONL append-only com ID estável, metadados da fonte, datas, status, path/hash, licença e aprovação pending. `core_adapter.register_candidate` cria Source e Asset. O arquivo local tem de estar dentro do workspace do episódio para registro no Core. Grave links claim/capítulo/cena em relação própria e não duplique arquivos físicos para criar novos links.

## Diagnóstico e erros

- `ffmpeg` e `ffprobe`: obrigatórios para quadros/cortes; sua ausência gera erro acionável.
- PyMuPDF: opcional, importado ao executar PDF; ausência gera aviso/erro explícito.
- Tesseract: necessário para OCR de páginas escaneadas; o índice registra falha em vez de sinalizar texto extraído.
- API indisponível/rate limit: pesquisa isola falha por catálogo e devolve `warnings`.
- Direitos pendentes, hash mismatch, host fora da allowlist ou destino já existente: parar e revisar; não tentar baixar de um host alternativo.
