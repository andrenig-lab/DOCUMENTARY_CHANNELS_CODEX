# Suporte de plataforma — Core

## Alvo de execução
- Sistema operacional principal de produção: Windows 10/11.
- Python: 3.12.
- Shell operacional: PowerShell; scripts auxiliares podem fornecer wrappers CMD quando necessário.
- FFmpeg/FFprobe: binários Windows instalados e verificados localmente; não presumir disponibilidade global.
- GPU: capability registrada somente após teste no ambiente Windows real.

## Portabilidade
O código Python deve preferir pathlib, subprocess com argumentos em lista, UTF-8 explícito, gravação atômica e caminhos relativos ao workspace. Não assumir separador de caminho, diretório HOME, shell Bash, permissões POSIX ou presença de executáveis externos.

## Política de teste
GitHub Actions executa a suíte de Python 3.12 em ubuntu-latest e windows-latest. Linux é ambiente adicional de CI, não o ambiente de produção presumido. Nenhuma feature que dependa de FFmpeg, GPU, codecs ou aplicativos externos é considerada validada apenas pelos testes unitários multiplataforma.

## Homologação local futura
No Windows do usuário, validar:
1. Python 3.12 e instalação do pacote.
2. leitura/escrita, Unicode, caminhos com espaços e acentos.
3. FFmpeg/FFprobe, codecs e duração de áudio.
4. execução CPU e detecção de NVENC sem presumir suporte.
5. render real e comparação de hashes/streams.
6. logs, recuperação após interrupção e permissões de pasta.
