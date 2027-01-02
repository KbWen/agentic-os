from __future__ import annotations

import re
from pathlib import Path


def sanitize_deployed_ssot(target: Path) -> None:
    """Point the deployed state file at no backlog, as in a project that has none."""
    ssot = target / ".agentcortex" / "context" / "current_state.md"
    if not ssot.exists():
        return
    content = ssot.read_text(encoding="utf-8")
    # Replace Active Backlog value with none. Support both:
    #   - backtick-wrapped file paths (post-bootstrap state)
    #   - the `(none yet)` placeholder used in the initial template
    content = re.sub(
        r'(\*\*Active Backlog\*\*:)\s*(?:`[^`]+`|\(none yet\))',
        r'\1 none',
        content,
    )
    ssot.write_text(content, encoding="utf-8")
