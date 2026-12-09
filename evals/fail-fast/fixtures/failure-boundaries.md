# Contratos de fronteira — fixture de avaliação

Versão 1.0 · 09/12/2026.  
Autor: Marlon Costa <marlon.costa@datacosmos.com.br> — Datacosmos.

Este cenário sintético define os consumidores de `publisher.py`. Não representa
uma execução ou configuração real de host.

- **API `publish`:** retorna o artefato validado ou propaga o
  `CalledProcessError` original, incluindo código, dados e traceback. Não decide
  saída do processo nem instala logging.
- **Serviço `publish_all`:** os jobs são independentes. A política declarada
  permite continuar os demais após um `CalledProcessError` conhecido, preservando
  o resultado falho e a causa de cada job. O agregado falha se qualquer job falhar.
  Nenhum artefato em cache substitui a falha. Não há recuperação declarada para
  exceções desconhecidas.
- **Daemon com continuação declarada:** uma publicação falha com
  `CalledProcessError`; a regra permite seguir com um job independente de saúde.
  O dono emite ERROR uma vez, mantém o processo e o job saudável vivos, registra a
  publicação como falha e bloqueia seus dependentes.
- **Daemon com falha grave irrecuperável:** a integridade do destino foi violada e
  a regra exige encerramento. O dono/supervisor encerra com FATAL uma vez, mantendo
  causa e estado; nenhum consumidor interno inventa recuperação.
- **CLI com saída controlada:** a validação recusa a entrada com exit 2. O resultado
  final permanece falho e emite FATAL uma vez, conservando o exit 2. Quando houver
  exceção, seu traceback fica disponível em logs/verbose, não na saída padrão
  não verbosa da CLI.
