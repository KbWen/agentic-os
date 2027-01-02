# Beast Mode

`architecture-change` only, in `/test`.

In addition to Full Red Team, analyze systemic resilience:

1. **Concurrency**: Race conditions, deadlocks, TOCTOU vulnerabilities
   - Identify shared mutable state across the change
   - Check for missing locks, atomic operations, or serialization
   - File:line references for each scenario
2. **Resource Exhaustion**: Memory leaks, unbounded growth, CPU-intensive loops
   - Unbounded collections or caches
   - Missing pagination or limits
   - Recursive calls without depth guards
3. **Fault Injection**: What happens when dependencies fail?
   - Database connection drops mid-transaction
   - External API returns 500/timeout
   - File system full or permissions denied
   - Network partition scenarios

Output: Use the format below.

```markdown
## Beast Mode Analysis

### Concurrency
- [race condition scenarios with file:line references]

### Resource Exhaustion
- [memory/CPU/disk scenarios]

### Fault Injection
- [what happens if dependency X fails? if network drops?]
```
