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
- CI checks that the file only grows, by well-formed lines (`anchors-append-only` in `scripts/hygiene.py`). An anchor takes no comment.
- The judge reads the file on the local copy of `origin/main`. It refuses a charter that is not the last one anchored for its campaign, and a campaign that has a `registry` anchor (`src/cvntradeag/anchors.py`). A campaign that is open keeps its charter: a new protocol is a new campaign.
