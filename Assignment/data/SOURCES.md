# Source register

Every document an agent relies on gets one row here. `Assignment/data/facts.csv` → `source_id` must match an `id` in this table.

`id` format: `<company>-<type>-<period>`. Examples: `adidas-AR-FY2024`, `on-20F-FY2023`, `puma-Q3-2026`.

The `type` part of the id is one of:
- `AR` = annual report
- `20F` = Form 20-F
- `IR` = investor relations release or presentation
- `CALL` = earnings call transcript
- `BRK` = broker or analyst source
- `WEB` = other web page
- `MKT` = market data

For downloaded files, compute `sha256` with `sha256sum`.

| id | company | title | type | period | url | local_path | sha256 | retrieved |
|---|---|---|---|---|---|---|---|---|
