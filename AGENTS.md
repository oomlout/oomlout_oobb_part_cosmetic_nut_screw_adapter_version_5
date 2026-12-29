# Cosmetic adapter publishing

- Set `overhang: true` on every nut adapter. Check for both closing rectangles above the hex pocket and verify the pocket prints face down.
- Edit the [part definition](config/part_details/README.md) at `config/part_details/<oomp-id>/working.yaml`. Keep dimensions, usage, references and assumptions with that definition. Run `python working_oomp_populate.py` to check the generated records and `python action_make_all.py` for the full build.
- Run `python working_3mf.py --slice` to rebuild and validate the combined and per-part projects. The combined projects and readable summary live in `output/main/`. Each individual part keeps `working.3mf` and `plates.yaml` beside its production STL. The per-part README shows its printable plate under **Parts**.
- Print each adapter and cap as a selectable pair in both part projects and the combined catalogue. Use yellow PLA in slot 3 for both objects and every mounting set. Keep individual STL files separate. Use the driven cap definition’s `print_adapter_id` for its adapter.
- Keep the 80-piece mounting sets and their assembly guides in `output/basic_set_to_flat/` and `output/basic_set_to_m6/`. Each guide opens on the cover. The Parts inventory appears on page 3, followed by the 2 × 2 instruction page and the fastener reference pages. Workshop pages pad the booklet to 12 pages.
- Publish the indexed part_1 export through working_printed_pieces after CAD. Each design has one physical piece. Keep its index stable and check the local links, previews and CAD copies before release.
- Keep paired `README.md` and `README_AI.md` files at the root and in each canonical part folder. Run `python action_generate_readmes.py` for a documentation refresh. Keep manual notes outside the generated markers.
- Use GitHub Pages for assembly viewer links. Verify the actual pages after deployment. Run `working_validate.main()` with the populated records to check production meshes, the three mounting projects, navigation STL copies, booklets and local README links. Check the slice hashes in `plates.yaml` before publishing.

[Shared rollout runbook](https://github.com/oomlout/oomlout_oobb_version_5/blob/main/AGENTS_ROLLOUT.md)

<!-- workshop:start -->
## OOBB documentation and scenes

Start at [README_AI.md](README_AI.md) and open the matching full ID under `parts/`. Read its inputs before editing. Edit the full-ID YAML in `config/part_details/` and preserve its taxonomy. Keep physical piece numbers stable. Use named lists, explicit append calls and editable kwargs defaults. Run populate, working_oomp and the affected working stages through the project build.

Check the head or nut profile, mounting face and cap fit. Keep the driven inserts and plain covers with their matching families.

Use teal as the primary OOBB plate colour, black second and sunflower yellow third. Never use white for OOBB plates. Show OOBB mounting plates and adapters at real hole centres. Use wood screws with matching cosmetic adapters and caps on wall-mounted tool holders. Check bolt heads, nuts and the full path of moving parts for interference.

Keep real workshop photos first. Show the actual assembly in use in Blender and identify illustrative props. Use sourced OOMP hex bolts for M6, countersunk M3 screws in countersinks and M3 socket caps on flat seats. Keep general plates mechanical. Record model origins and check scale, seating and clearance.

Edit [working_ai.yaml](working_ai.yaml) for prose, links and optional full-ID overrides. Keep geometry in the design records. For shared layout changes edit the [OOBB base templates](https://github.com/oomlout/oomlout_oobb_version_5/tree/main/presentation/workshop/templates) and sync the local copies. Keep project-specific notes outside generated sections.

Install `showcase/requirements.txt`. Refresh with `python working_showcase.py` or add `--render` after a scene edit. Run `python working_showcase.py --check` and test the changed ID's Python example. Publish individual files.
<!-- workshop:end -->
