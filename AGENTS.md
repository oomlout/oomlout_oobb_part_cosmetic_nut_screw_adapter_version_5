# Cosmetic adapter publishing

- Edit the fastener dimensions, mounting styles, driven caps and assembly actions in `working_oomp_populate.py`. Run `python action_make_all.py` to regenerate the catalogue, the two 40-piece sets, the driven caps and drivers, illustrated guides and editable print projects.
- Run `python working_3mf.py --slice` to rebuild and validate the combined and per-part projects. The combined projects and readable summary live in `output/main/`. Each individual part keeps `working.3mf` and `plates.yaml` beside its production STL. The per-part README shows its printable plate under **Parts**.
- Keep the existing 40-piece mounting sets and their assembly guides in `output/basic_set_to_flat/` and `output/basic_set_to_m6/`. Each guide opens on the cover. The Parts inventory appears on page 3, followed by the 2 × 2 instruction page and the fastener reference pages. Workshop pages pad the booklet to 12 pages.
- Use GitHub Pages for assembly viewer links. Verify the actual pages after deployment. Run `working_validate.main()` with the populated records to check production meshes, the two special print sets, navigation STL copies, booklets and local README links. Check the slice hashes in `plates.yaml` before publishing.

[Shared rollout runbook](https://github.com/oomlout/oomlout_oobb_version_5/blob/main/AGENTS_ROLLOUT.md)
