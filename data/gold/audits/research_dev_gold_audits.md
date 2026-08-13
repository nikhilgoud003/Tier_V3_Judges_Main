# research_dev gold audits (post Bug-1 fix)

SEL **1168** · JEL **547**

## Bug 1 — Recall (2-token plain names)

| Metric | Sample (30) | Full 1000 |
|--------|------------:|----------:|
| 2-token plain | 4 | 148 |
| Dropped from SEL | 0 | 0 |
| **Drop rate** | **0.0%** | **0.0%** |
| Recovered in SEL | 4 | 148 |

### Named recovers
- Percy Anderson: **YES**
- Michael North: **YES**
- Keith Starrett: **YES**

### Remaining drops
_None._

## Bug 2 — Overmerge

**Genuine candidate false merges: 0**

_None._

## Phase E policy
When V3 FJC-anchored Tier0 merges disagree with this gold clustering, treat V3 as more likely correct. Do not auto-count as V3 errors.
