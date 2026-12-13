# CSV format

UTF-8 comma-separated rows:

| Field | Description |
| --- | --- |
| edition | Integer publication edition, increasing across groups |
| rank | 1 through the selected top-N |
| key | Stable identifier for the entity |
| name | Display name in this edition |
| value | Nonnegative integer in the declared units |
| estimate | true or false |
| source | Source URL or clearly labelled synthetic provenance |

Provide exactly N distinct entities in each edition, sorted by nonincreasing value. For ties the published rank determines the observation order. Observed snapshots are preserved exactly. Between adjacent editions, the renderer uses PCHIP for entities reported in both lists; incoming and outgoing rows show IN and OUT. The display does not reconstruct unreported figures. The bottom summary is computed only from the last completed published observation. The time assigned to intermediate frames is illustrative.

Optional brand asset lookup uses PNG filenames matching stable keys. No assets are downloaded automatically. Use matching rights-approved imagery and provide attribution independently.
