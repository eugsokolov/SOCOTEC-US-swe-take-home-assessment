# Submission Notes

### Part 1 — Find and Fix the Bugs

1. Problem: Failed package installation of pydantic-core
Solution: use latest sqlalchemy and pydantic

2. Problem: No document data after initialization with seed.py
Solution: Incorrect reference to db directory, quick fix to move seed.py to backend/ directory.

3. Nit: Poor route name convention, leading to redirects
Solution: Fix trailing slashes in POST requests and leave in GET requests. Have client.js match route naming from backend.

4. Problem: Conversation (and messages) not initialized properly
Solution: Properly useEffect to call api call to load conversation on init, similarly for messages (reload messages when switching conversations)

5. Problem: Each conversation shows all messages
Solution: In get_messages, filter messages by given conversation_id

6. Problem: AI not aware of all documents selected when creating a conversation
Solution: But in build_document_context should append context string instead of reassigning on iteration of documents

7. Problem: When creating new document, character length shows NaN
Solution: Refactor model schema and use proper pydantic validation

8. Problem: Stale conversation title when creating new conversation
Solution: On first message sent, refetch list of conversations

9. Problem: Diffcult to manage infrastructure
Solution: dockerize

## Source Attribution (Part 2)

### Approach

Attribution is grounded in **retrieved chunks**, not free-form document names.

1. **Chunk** — Each attached document is split into sections (blank-line / paragraph boundaries).
2. **Retrieve** — Sections are scored against the user question with simple token overlap and the top‑k are labeled `C1`, `C2`, … for this turn only.
3. **Generate with constrained citations** — The model sees only those labeled excerpts and must return JSON:
   ```json
   {
     "answer": "... optional [C1] markers ...",
     "citations": [{ "chunk_id": "C1", "quote": "verbatim excerpt" }]
   }
   ```
4. **Validate server-side** — A citation is kept only if:
   - `chunk_id` is one of the retrieved labels for this turn, and
   - `quote` appears in that chunk after whitespace normalization.
   Invalid inline `[Cn]` markers are stripped from the answer text.
5. **Persist structured citations** — Stored on `messages.citations` as:
   `{ document_id, document_name, chunk_id, quote }[]`
   Document names are resolved from retrieval metadata (IDs are the source of truth).
6. **UI** — Assistant bubbles show each citation’s document name, supporting quote, and chunk ID.

### Why this is more reliable than name-only attribution

| Previous (name list) | Current (chunk + quote) |
|---|---|
| Model can name any attached doc without proving use | Only retrieved chunk IDs can be cited |
| No evidence the passage supports the claim | Quote must exist in the cited chunk |
| Renames / typos break matching | Stable `document_id` + request-scoped `chunk_id` |

### Tradeoffs

- **Lexical retrieval** (token overlap) instead of embeddings — good enough for short inspection reports; would swap for embeddings/BM25 at scale.
- **Request-scoped chunk labels** (`C1`…) — simple for the model; not durable across turns (we store `document_id` + quote for persistence).
- **JSON citations column** — enough for this prototype; a join table would be cleaner if we later need to query “all answers citing doc X.”
- **Quote validation is substring matching** — catches invented quotes but not subtle paraphrase-as-evidence cases; a second verifier pass could go further.

### Edge cases

- **Multiple documents** — Citations can span several docs; UI lists each separately.
- **None** — Empty `citations` when the model cannot ground an answer (or all citations fail validation).
- **Schema** — `ensure_schema()` adds `messages.citations` via `ALTER TABLE` for existing SQLite DBs.

