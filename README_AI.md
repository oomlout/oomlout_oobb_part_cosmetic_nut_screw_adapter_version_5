# Cosmetic adapters · AI guide

[Project overview](README.md) · [Part definitions](config/part_details/README.md) · [Hardware and asset provenance](source_file/README.md)

The project models printable fastener adapters, cosmetic caps and hand drivers. Use the full taxonomy ID to follow a design from its editable definition to its generated CAD and print projects.

## Assembly guides

The [flat](output/basic_set_to_flat/) and [M6](output/basic_set_to_m6/) sets each include a twelve-page guide. The [driven cap guide](output/driven_caps/) shows all three matched profiles and uses the hex driver for the assembly example. Its optional insert accepts a hex-head M6 bolt. The large cap needs a 12 mm adapter flange and room around the joint.

Make-all renders the installation sequence from the production meshes with `working_render.py` and `render_studio.py`. The `working_manual.py` stage produces the illustrated PDFs, inventories and standalone viewers. Save the HTML locally to use **Save PDF** and **Parts CSV** offline. Run `python working_validate.py` to check the three books, part records, saved slice results and catalogue links.

## Edit and rebuild

1. Edit `config/part_details/<oomp-id>/working.yaml`. Keep the taxonomy and IDs of existing parts stable. Record the source, uncertainty and units when changing a dimension.
2. Run `python working_oomp_populate.py` to refresh the YAML records under `parts_source/` and `parts/`. Use the top-level dimension fields for CAD inputs. Explicit `oobb_details` values override matching fields.
3. Install Python dependencies with `python -m pip install -r requirements.txt`. Put OpenSCAD and Blender on PATH. Run `python action_make_all.py` to regenerate CAD, renders, guides, 3MFs and navigation. `make_all.bat` starts the same build on Windows.
4. Run `python working_3mf.py --slice` after the build to slice the catalogue, individual projects, both 70-piece basic sets and the 40-piece To M6 mini set in Bambu Studio. Check the hashes and warnings in the adjacent `plates.yaml` files.
5. Run `python working_validate.py` to verify the published geometry, individual pieces, archive hashes, Bambu slice reports and illustrated guides.
6. Use `python action_generate_readmes.py` to refresh documentation for an existing build. Put handwritten notes outside the generated README markers.

## Printed pieces

Each standalone design has one permanent `part_1/` export. The indexed records, labels, word list and Blender helpers come from [Project Base](https://github.com/oomlout/project_base/tree/c9dd7faee9777a58e1f8a81fcb89bc4e8ecb7202). Use `python working_printed_pieces.py` after exporting the production meshes to refresh piece previews, CAD copies and manifests. The `build/` render cache is disposable. The assembly guides use direct catalogue destinations so they work independently of registration at oom.lt.

## Fit checks

The 5 mm and 6 mm Screw-Tite 2 variants use Screwfix items 984FY and 101FY as examples. Tite-Fix supplies head diameter ranges. The OpenSCAD seat uses a 90° lower cone with straight relief for the head rim. The retained OOMP hardware meshes illustrate the installation. Check a physical sample for head clearance, cap fit and timber engagement.
