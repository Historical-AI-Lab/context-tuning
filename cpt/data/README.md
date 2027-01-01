# CPT instances (step 8)

Built by `cpt/prefixes.py build`; seeds, counts and the ledger snapshot are in `manifest.json`.

- **Layout.** The window text is stored once; each variant has its own prefix table. Shards are
  row-aligned: row *i* of `text/train-00042.parquet` is row *i* of `metadata/train-00042.parquet`,
  `metadataless/…` and `model_g/…` (the same `instance_id`).
  - `text/`: instance_id, barcode, window, text, n_text_tokens, period, stratum_group
  - `metadata/`, `metadataless/`, `model_g/`: instance_id, prefix, n_prefix_tokens, fields
- **An instance** is `[EOT] + encode(prefix) + encode(text)`, with Talkie's base tokenizer
  (`encode_ordinary`). Loss falls on the text only: `n_prompt = 1 + n_prefix_tokens`. There is no
  closing EOT. Encoding the two parts separately equals encoding them joined (checked on 2,000
  instances). Every instance is at most 2,048 tokens (longest 2,007), so nothing is truncated;
  right-pad, one instance per row, no packing (plan §5.4).
- **Order.** Shards are in training order, train-00000 first. Any prefix of the stream is a
  stratified sample of period × genre group, so a 50M- or 200M-token run can be cut from the start.
- **Variants.** metadata: models E, F, F′, I. metadataless: C, D, D′. model_g: metadata minus the
  Date and Genre lines for volumes that may belong to a `C_held_out_of_cpt` cell.
- **Dev.** `dev-*` shards: 1% of volumes, author-disjoint from train, no SFT volumes.
