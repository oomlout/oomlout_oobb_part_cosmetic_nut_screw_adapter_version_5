# Cosmetic adapter publishing

- Set `overhang: true` on every nut adapter. Check for both closing rectangles above the hex pocket and verify the pocket prints face down.
- Edit the [part definition](config/part_details/README.md) at `config/part_details/<oomp-id>/working.yaml`. Keep dimensions, usage, references and assumptions with that definition. Run `python working_oomp_populate.py` to check the generated records and `python action_make_all.py` for the full build.
- Run `python working_3mf.py --slice` to rebuild and validate the combined and per-part projects. The combined projects and readable summary live in `output/main/`. Each individual part keeps `working.3mf` and `plates.yaml` beside its production STL. The per-part README shows its printable plate under **Parts**.
- Keep the 70-piece mounting sets and their assembly guides in `output/basic_set_to_flat/` and `output/basic_set_to_m6/`. Each guide opens on the cover. The Parts inventory appears on page 3, followed by the 2 × 2 instruction page and the fastener reference pages. Workshop pages pad the booklet to 12 pages.
- Publish the indexed part_1 export through working_printed_pieces after CAD. Each design has one physical piece. Keep its index stable and check the local links, previews and CAD copies before release.
- Keep paired `README.md` and `README_AI.md` files at the root and in each canonical part folder. Run `python action_generate_readmes.py` for a documentation refresh. Keep manual notes outside the generated markers.
- Use GitHub Pages for assembly viewer links. Verify the actual pages after deployment. Run `working_validate.main()` with the populated records to check production meshes, the three mounting projects, navigation STL copies, booklets and local README links. Check the slice hashes in `plates.yaml` before publishing.

[Shared rollout runbook](https://github.com/oomlout/oomlout_oobb_version_5/blob/main/AGENTS_ROLLOUT.md)
