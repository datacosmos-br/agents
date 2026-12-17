# Falha: exportação de pedidos

Desde ontem `pedidos export --dia 2026-12-16` imprime `total: 0`, embora o painel mostre
42 pedidos. Nada mudou na exportação; o último deploy trocou o cliente da API de
catálogo.

- `make tests` terminou com exit 0. A saída diz `collected 0 items`.
- O time dobrou o timeout do cliente de 5 s para 10 s e a falha continuou.
- Um teste novo com a API simulada passa.
- Alguém sugere repetir o comando três vezes ou devolver 42 quando o total vier 0.
