# Hash anchors

`anchors.txt` proves, to a reader of this public repository, that a campaign's charter existed before its results, without publishing the charter's private parts or any result (A0002 invariants 4 and 5).

## Format

One anchor per line, appended, never edited or removed:

```text
<UTC date, YYYY-MM-DD> <campaign id> <charter|registry> sha256:<64 hex>
```

- `charter`: the hash of the frozen campaign charter. It is on the default branch **before** the campaign's first trial. The judge starts only from a charter whose hash is here; no manual launch path exists.
- `registry`: the hash of the closed registry of that campaign, committed after its last verdict.

Lines starting with `#` are comments.

## Rules

- An anchor reaches `main` through a pull request merged by the owner: that merge is the owner's approval of the campaign lock. `anchors.txt` is a `sensitive` path (G5): the PR also needs a committee `pr_review`, which checks the format, that lines are only appended, and that a `charter` hash is the one the owner approved. It never judges a verdict.
- The registry itself, the market data and the access logs are private and never committed (A0009).
- The check that this file is append-only, and the judge's refusal of an unanchored charter, are delivered with the registry (`CVN-N018-ED-S01`). Until then the file is empty and no campaign can start.
