---
description: Onde vivem caminhos, estado de rascunho, caches e ambientes Python
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","route:both"]'
---

# [R0021] Armazenamento

Um dono de armazenamento tipado por projeto valida todo caminho físico antes de efeitos
e prepara no filesystem de destino. `/tmp` não guarda checkout de trabalho, ambiente,
banco persistente, cache, checkpoint ou relatório, e nenhum backup, cópia arquivada,
cópia de quarentena ou irmão `.bak` existe em lugar algum: o histórico Git é a
recuperação. Um arquivo commitado não guarda caminho absoluto privado nem referência
para outro checkout, e um symlink existe só onde uma migração declarada deixa um no
caminho fixo de uma ferramenta. Caches e downloads vivem uma vez nos defaults da
ferramenta para todo checkout, `__pycache__` e o banco do Testmon no seu checkout; todos
são reutilizados, nunca copiados ou rastreados; uma execução remove seus próprios
temporários, também quando parada, ou os deixa para a retenção da ferramenta. Cada
checkout, ou seu workspace declarante, é dono de um `.venv` físico, construído só pelo
seu verbo de setup e nunca emprestado, copiado ou limpo em uso; checkouts fornecedores
locais entram nele só pelo parâmetro supplier-root do verbo de setup. Um checkout de
fixture de teste não é dono de ambiente: roda sob o runtime da própria sessão de teste,
passado explicitamente a ele, e não cria `.venv`.
