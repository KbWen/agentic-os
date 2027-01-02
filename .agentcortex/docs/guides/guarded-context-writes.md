# Guarded Context Writes

Use `.agentcortex/tools/guard_context_write.py` as the single approved helper when writing SSoT files such as:

- `.agentcortex/context/current_state.md`
- `.agentcortex/context/archive/INDEX.md` (legacy compatibility mirror)

The archive index (`archive/index/*.json`, one file per ship, and `archive/INDEX.jsonl`) is hash-chained: `work_record.py ship` writes it (`ship.md` §Ship Checklist; by hand only through `append_chain_entry.py`), never this helper. The runnable snapshot → write template is in `ship.md` §State File.

Stage 1 keeps this helper **observable, not hard-blocking**:

- each successful guarded write leaves a receipt in `.agentcortex/context/.guard_receipts/`, one file per target; the folder belongs to the clone and is not committed
- the local hook warns when a guarded file is staged without a receipt of the last hour; `validate` does not warn when there is none yet
- missing receipts do **not** block runtime execution in Stage 1

This preserves backward compatibility while making guarded-write drift visible in CI and downstream validation.
