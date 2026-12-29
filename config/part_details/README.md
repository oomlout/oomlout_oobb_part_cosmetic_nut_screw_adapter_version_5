# Part definitions

Edit one `working.yaml` per full OOMP ID. The nine taxonomy fields joined with underscores determine the folder name. Dimensions are in millimetres. Record measurements, allowances, references and uncertainty alongside the design they affect.

- Put geometry inputs such as `diameter`, `depth` and `seat_radius` at the top level. `working_oomp.py` copies them into the generated `oobb_details`.
- Set `basic_set_order` for a part that belongs in the mounting kit. Alternate an adapter with its matching cap. Use `mini_set_order` for each of the eight designs in the smaller To M6 project. Give both mountings the same order. `catalogue_order` controls the order of families in the combined files.
- Put the shared fastener example and assembly text in `usage` on the To flat adapter. Keep the matching print-specific dimensions in each part's own definition.
- Keep one stable `printed_pieces` entry at index 1 for each standalone part. Its source is `3dpr`. The plate and slot describe the individual printer project. The colour is for illustrations. Extra copies in the basic sets reuse the same piece.
- Each basic adapter and cap 3MF includes one of each, matched by size, fastener type and mounting. Driven caps use the `print_adapter_id` from the cap definition. Assign both pieces to yellow PLA in slot 3. Keep the drivers and insert separate.
- Use `references` for source links and geometry assumptions. The part's AI notes link to the source record and the generated outputs.

Run `python working_oomp_populate.py` to check the populated YAML, then `python action_make_all.py` to rebuild the deliverables. See the [AI guide](../../README_AI.md) for prerequisites and verification.
