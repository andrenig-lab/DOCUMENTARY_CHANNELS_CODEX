# Política de direitos e proveniência do Asset Intelligence

## Princípios

1. Acesso público, download, metadado de agregador e score não significam permissão de edição/publicação.
2. A fonte original e o titular/autor são registrados separadamente do site que hospeda ou agrega.
3. A classe do asset distingue evidência histórica, contexto, ilustração, reconstrução, gráfico original, mídia do usuário e material gerado por IA.
4. Mídia com direito desconhecido/pending não passa para publicação nem intake B→C elegível.
5. Aprovação humana vincula o uso, as condições, o escopo, o arquivo e seu SHA-256 exato. Derivado/corte/recompressão exige novo hash e revisão.
6. FASE A valida significado/claim; FASE B aprova função e uso visual; FASE C consome apenas a entrega que passou pelos gates. A aprovação de uma fase não substitui a de outra.

## Estados e campos

- `DISCOVERED`: página ou referência identificada.
- `DOWNLOADED`: bytes adquiridos por método permitido; licença ainda não foi liberada.
- `ANALYZED`: metadata/arquivo inspecionado.
- `RIGHTS_PENDING`: licença/termo precisa de revisão.
- `RIGHTS_VERIFIED`: evidência de direitos registrada para operações específicas; não implica aprovação editorial nem visual.
- `EDITORIAL_REVIEW` / `VISUAL_REVIEW`: avaliação na fase proprietária.
- `APPROVED`: aprovação explícita, destinada a um uso e hash.
- `REJECTED`: não usar na entrega indicada.

Registre `license_name`, `license_url`, `license_source`, autor/titular, URL original, termos, território/duração quando aplicáveis, uso comercial, atribuição e permissões de modificação. Use `UNKNOWN` quando a fonte não confirmar o dado. O Core mantém `rights_status` em `UNKNOWN`, `PENDING`, `CLEARED`, `RESTRICTED` ou `PROHIBITED`; `rights_workflow_status` registra os estados pedidos `RIGHTS_PENDING`/`RIGHTS_VERIFIED` sem alterar o contrato Core. `CLEARED` exige revisão humana. `approval_status` Core continua `PENDING_REVIEW` até aprovação editorial/visual.

## Verificação

1. Abrir a página do item original e guardar a URL/acesso e o trecho/metadata em que a licença se baseia.
2. Confirmar creator/holder, data, lugar/evento e o que a mídia mostra. Classificar se é evidência direta, contexto, explicação ou referência de reconstrução.
3. Verificar commercial-use, atribuição, alterações, uso de personalidade/marca, restrições territoriais/temporais e termos da plataforma.
4. Baixar somente por HTTPS de host allowlist e dentro dos limites. O arquivo baixado não deve ser tratado como aprovado.
5. Calcular SHA-256 e amostrar/abrir o arquivo. A aprovação deve registrar o mesmo hash, operação, episódio/uso, revisor e data.
6. Para cortes, o manifesto de revisão de direitos precisa incluir o mesmo `source_sha256`, `rights_status: "CLEARED"` (campo do Core), `workflow_status: "RIGHTS_VERIFIED"` e `allowed_operations: ["derive_clip"]`. O corte mantém seu próprio SHA e continua em revisão.

O agregador Openverse, Wikimedia, LOC, Internet Archive, Pexels ou Unsplash pode apresentar metadados úteis; o campo agregado não é prova final. Pesquise o titular/página do recurso. Não marcar licença como liberada só por estar num acervo público.

## Material externo, vídeo e YouTube

- Armazene URL/canal/timestamps como referência sem baixar.
- Download de YouTube só quando o dono da obra, autorização ou licença explícita permite a operação; não usar downloader contra restrições, DRM ou acesso autenticado.
- Um trecho curto não cria autorização.
- Um filme ou acervo pode conter direitos de terceiros mesmo em uma coleção rotulada “public domain”.
- Retenha o original local conforme sua autorização; o script de corte não remove áudio nem watermark, e não autoriza publicação por si só.

## Material gerado/reconstruído

Classifique separado de arquivo autêntico. Registre provedor/modelo/configuração, prompt e hash, referência e SHA-256, horário, projeto/job e custo/quota observado. Identifique imagem gerada ou reconstrução na apresentação quando a narrativa puder confundir o público sobre autenticidade. Gerado/reconstruído permanece candidato e precisa da aprovação da FASE B.

## Bloqueios e correção

Sem licença clara, source page, hash, atribuição ou autorização da operação prevista: manter `UNKNOWN`/`PENDING`, procurar outra fonte e não enviar à FASE C. Não apagar registros antigos; registrar substituição/rejeição. Direitos verificados para download não implicam autorização para publicar.
