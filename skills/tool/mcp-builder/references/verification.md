# Revisão e validação MCP

Leia após implementar e antes de declarar o servidor validado. Os procedimentos
incluem o ciclo de vida do processo, build e checklists de cada linguagem.

#### Phase 3: Review and Refine

After initial implementation:

##### 3.1 Code Quality Review

To ensure quality, review the code for:

- **DRY Principle**: No duplicated code between tools
- **Composability**: Shared logic extracted into functions
- **Consistency**: Similar operations return similar formats
- **Error Handling**: All external calls have error handling
- **Type Safety**: Full type coverage (Python type hints, TypeScript types)
- **Documentation**: Every tool has comprehensive docstrings/descriptions

##### 3.2 Test and Build

**Important:** MCP servers are long-running processes that wait for requests over
stdio/stdin or sse/http. Running them directly in your main process (e.g.,
`python server.py` or `node dist/index.js`) will cause your process to hang
indefinitely.

**Safe ways to test the server:**

- Use the evaluation harness (see Phase 4) - recommended approach
- Run the server in tmux to keep it outside your main process
- Use a timeout when testing: `timeout 5s python server.py`

**For Python:**

- Verify Python syntax: `python -m py_compile your_server.py`
- Check imports work correctly by reviewing the file
- To manually test: Run server in tmux, then test with evaluation harness in main
  process
- Or use the evaluation harness directly (it manages the server for stdio transport)

**For Node/TypeScript:**

- Run `npm run build` and ensure it completes without errors
- Verify dist/index.js is created
- To manually test: Run server in tmux, then test with evaluation harness in main
  process
- Or use the evaluation harness directly (it manages the server for stdio transport)

##### 3.3 Use Quality Checklist

To verify implementation quality, load the appropriate checklist from the
language-specific guide:

- Python: see "Quality Checklist" in
  [🐍 Python Guide](../reference/python_mcp_server-part5.md)
- Node/TypeScript: see "Quality Checklist" in
  [⚡ TypeScript Guide](../reference/node_mcp_server-part5.md)

---
