# Fontes e projetos auditados — Asset Intelligence

**Auditoria:** 2026-12-02. Repositórios públicos foram clonados superficialmente para inspeção de código, manifests/dependências, licenças e histórico. Nenhum código de referência foi copiado. Licença do código não concede direitos de uso sobre mídias hospedadas.

## Projetos solicitados

| Projeto | Licença e estado observado | Recursos / dependências / Windows | Limitações | Decisão |
|---|---|---|---|---|
| [edigeh/broll-mcp](https://github.com/edigeh/broll-mcp) | MIT; commit `d8fda0a` (2026-10-23); sem release/tag observada. | Python/FastMCP, HTTPX/Pydantic e FFmpeg; busca, inspeção por cenas/keyframes, cortes e sidecar de proveniência. Código Python e CLI independentes de OS; não foi executado no Windows. | Jovem e focado em Internet Archive; “public domain” em item não equivale a liberação de todos os direitos. O runtime atual já pesquisa IA, usa FFmpeg e Core. | Não adotar como registro ou downloader paralelo. Usar como referência técnica; corte local foi adicionado ao runtime compartilhado com gate de hash/direitos. |
| [afshinator/mcp-server-pexels](https://github.com/afshinator/mcp-server-pexels) | MIT; commit `57c4786` (2026-05-27); sem releases; 40 commits na página examinada. | Node 20+, TypeScript/MCP; busca de foto/vídeo, detalhe e atribuição; requer Pexels API key. Compatível em princípio com Node Windows, sem teste local. | 2 stars na página consultada; credencial é pré-requisito; licença de mídia e termos Pexels devem ser revisados por asset. | Não instalar nem armazenar token. Fonte de expansão possível se o projeto pedir conector Pexels e configurar API key via secret store. |
| [pipeworx-io/mcp-commons-wikimedia](https://github.com/pipeworx-io/mcp-commons-wikimedia) | MIT; commit `38964fe` (2026-11-09); 13 commits, sem release. | Node/MCP; API MediaWiki sem chave; busca, metadata e revision history. | Projeto pequeno; README também destaca gateway remoto, que não é necessário nem foi autorizado aqui. | Não integrar como segundo servidor: o runtime já consulta Wikimedia diretamente, preserva fonte e mapeia no Core. |
| [docling-project/docling](https://github.com/docling-project/docling) | MIT para o código Docling; commit auditado `24b03bb`, versão 2.156.0; mais de 2 mil commits. | Python; PDF, Office, imagens, tabelas/layout, OCR e exportações estruturadas; Windows é suportado pelo ecossistema Python, mas esta máquina não o instalou. Pipeline opcional pode usar modelos CPU/GPU. | Dependências e modelos pesados; cada modelo pode ter licença separada. Não se encaixa na meta de instalar leve na GTX 970 4 GB sem prova de execução/custo. | Alternativa madura para uma evolução futura de alto volume. Não instalar nesta fase; extrator local atual usa PyMuPDF opcional e preserva páginas/figuras. |
| [pymupdf/PyMuPDF](https://github.com/pymupdf/PyMuPDF) | AGPL-3.0; commit auditado `8000aab` (2026-12-01), milhares de commits. | Python/MuPDF; renderização, texto, caixas, imagens e tabelas; wheels Windows disponíveis. OCR requer Tesseract/Tessdata. | AGPL pode afetar redistribuição/serviço; há opção comercial separada. OCR precisa de runtime/dados. Revisão comercial obrigatória. | Já existe integração opcional em `asset_intelligence.py`, sem dependência obrigatória. Não vendorizado; deploy comercial depende de decisão legal/licença. |

## Alternativas e conectores de fontes

| Fonte/projeto | O que oferece | Licença/limite | Decisão de integração |
|---|---|---|---|
| [Wikimedia Commons API](https://commons.wikimedia.org/w/api.php) | Imagem, áudio e vídeo; API com metadados de autor/licença. | Licenças são por item; atribuição/modificações podem variar. | Integrado; todo resultado fica `PENDING` até conferir página original. |
| [Library of Congress JSON API](https://www.loc.gov/apis/json-and-yaml/) | Fotos, filmes, mapas, livros, manuscritos e catálogos. | Direitos variam por item/coleção; thumbnails de filmes não são o arquivo original. | Integrado; itens sem mídia original selecionável são referências, não downloads. |
| [Internet Archive APIs](https://archive.org/developers/) | Filmes, imagens, textos/documentos e metadata de item/arquivo. | Uploads/itens têm avisos de direitos heterogêneos; domínio público não presumido. | Pesquisa e resolução por metadata integradas; licença sempre pendente até review. |
| [Openverse API](https://api.openverse.org/v1/) | Busca de imagens com dados de licença/autor/origem; leitura anônima sujeita a rate limits, sem scraping. | A licença agregada não substitui a verificação do titular; hosts de download variados. | Busca de imagem integrada como fonte de candidatos; download externo segue bloqueado pela allowlist. |
| [Pexels API](https://www.pexels.com/api/documentation/) | Fotos e vídeos via API com chave e atribuição. | Requer credencial; API e licença de uso são regras distintas. | Futuro adaptador opcional; não foi instalado nem autenticado. |
| [Unsplash API](https://unsplash.com/documentation) | Fotografia de catálogo e metadata de autor. | API exige chave e tem regras próprias de hotlink/atribuição; licença do serviço não equivale a qualquer operação irrestrita. | Não integrado; requer cadastro/credencial e auditoria dos termos atuais. |
| [NASA Image and Video Library API](https://images.nasa.gov/docs/images.nasa.gov_api_docs.pdf) | Material espacial e histórico; metadata pública de assets. | Conteúdo deve ser verificado item a item; logos/terceiros podem ser protegidos. | Descoberta complementar documentada; não é conector implementado. |
| [SEC EDGAR APIs](https://www.sec.gov/edgar/sec-api-documentation) | Arquivos financeiros corporativos, submissions e XBRL. | Regras de acesso/identificação do cliente; documentos de exhibits podem ter direitos próprios. | Fonte primária para investigação documental; conector futuro, respeitar fair access e termos. |
| [PySceneDetect](https://github.com/Breakthrough/PySceneDetect) / FFmpeg | Detecção de cortes/cenas e recorte/transcodificação local. | PySceneDetect MIT; FFmpeg licença depende do build e codecs. | FFmpeg já é usado para amostras/cortes aprovados; detecção automática não implementada. |

## Categorias de fonte para pesquisa aprofundada

- **Imagens/documentos primários:** páginas originais Commons/LOC/IA, bibliotecas digitais e arquivos governamentais; procurar o objeto catalogado, não só o thumbnail.
- **Filmagem:** catálogos de LOC, Internet Archive e acervos nacionais; registrar timecodes verificados e preservar original.
- **Geografia/mapas:** LOC/Commons para mapas históricos; serviços oficiais cartográficos para dados geoespaciais. Atribuição/termos do provedor de mapas são por dataset.
- **Finanças/empresas:** SEC EDGAR e relatórios publicados pela própria empresa; registrar se um exhibit é de terceiro.
- **OCR/tabelas:** PyMuPDF com Tesseract para extração local leve; Docling pode melhorar layout/tabela, sujeito a requisitos/recursos e licenças de cada modelo.
- **YouTube:** URL, canal e timestamp como referência. Download só de material próprio ou com autorização/licença explícita, sem DRM ou contorno de controle de acesso.

## Resultado da auditoria e gaps

O núcleo integrado cobre quatro catálogos de pesquisa e três caminhos testados historicamente (Wikimedia, LOC, IA). Pexels/Unsplash pedem chaves ou termos próprios; Openverse não abre a licença de terceiros por si só. Mapas, SEC, YouTube, NARA e detecção de cenas permanecem fontes/integrações futuras. Não há integração com arquivo jornalístico pago nem autorização presumida.
