# Catálogo de telas (`docs/14`) — como regenerar

Gera `docs/14-catalogo-de-telas.md` e as capturas em `docs/interface/catalogo/`. Refazer a cada
versão publicada (passo 7 do §8.1 de `docs/04`). A área de trabalho é `tools/doc_screens/_work/`
(fora do Git).

Requisitos: o ambiente do aplicativo, mais `pip install playwright pillow` e `playwright install chromium`.

1. **Código das telas.** `python tools/doc_screens/pages_ast.py` e `python tools/doc_screens/writes.py`
   leem `ui/navigation.py` e as páginas: seções, controles, atalhos e as tabelas que cada tela grava.
2. **Aplicativo com o rastro de SQL.** Numa base com as tabelas do B2 (`tools/load_b2.py`), rode, por exemplo
   no PowerShell:

   ```
   $env:PYTHONPATH="tools/doc_screens/trace"; $env:I3ET_MASTER_PASSWORD="catalogo123"
   $env:I3ET_ACCOUNTS_DB="$env:TEMP\contas_catalogo.sqlite"
   streamlit run app.py --server.port 8502
   ```

   Use um arquivo de contas novo: o roteiro cria a primeira conta Master.
3. **Percurso.** Em outro terminal, `python tools/doc_screens/tour.py`: abre o projeto de exemplo, visita as
   telas na ordem do menu, captura cada uma e marca o intervalo de tempo. `python tools/doc_screens/reads.py`
   cruza esse intervalo com o rastro e lista as tabelas lidas por tela.
4. **Protótipos.** `python tools/doc_screens/proto.py "<pasta Interfaces Revisadas para o i3ET_T01-T46_20261116>"`.
5. **Fichas.** Revisar em `fichas.py` a finalidade e a comparação com o protótipo das telas que mudaram, e
   acrescentar a ficha de cada tela nova.
6. **Montagem.** `python tools/doc_screens/build_catalog.py`.

O inventário de tabelas (`docs/13`) tem gerador próprio: `python tools/doc_inventory.py`
(`--check` só confere se está atualizado).
