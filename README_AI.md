# Cosmetic adapters · AI guide

<!-- workshop:start -->
## Recreate the featured design

[Design](parts/oobb_part_cosmetic_adapter_m6_nut_12_mm_diameter_7_mm_depth_to_flat/README.md) · [Part notes](parts/oobb_part_cosmetic_adapter_m6_nut_12_mm_diameter_7_mm_depth_to_flat/README_AI.md) · [Edit inputs](config/part_details/oobb_part_cosmetic_adapter_m6_nut_12_mm_diameter_7_mm_depth_to_flat/working.yaml) · [Resolved record](parts/oobb_part_cosmetic_adapter_m6_nut_12_mm_diameter_7_mm_depth_to_flat/working.yaml) · [Populated record](parts_source/oobb_part_cosmetic_adapter_m6_nut_12_mm_diameter_7_mm_depth_to_flat/working.yaml)

Full ID `oobb_part_cosmetic_adapter_m6_nut_12_mm_diameter_7_mm_depth_to_flat`

Input | Value
---|---
`size` | `m6`
`fastener_type` | `nut`
`seat_depth` | `5`
`seat_radius` | `5.91425`
`bore_radius` | `3.25`
`base_depth` | `2`
`overhang` | `True`
`bridge_layer` | `0.2`
`mounting` | `to_flat`
`diameter` | `12`
`body_depth` | `7`
`sleeve_depth` | `0`
`sleeve_diameter` | `5.75`
`depth` | `7`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_cosmetic_adapter_m6_nut_12_mm_diameter_7_mm_depth_to_flat"
output = Path("build") / "recreate" / part.name
output.mkdir(parents=True, exist_ok=True)
cad = shutil.which("openscad")
if not cad:
    raise FileNotFoundError("OpenSCAD")
files = ['3dpr.scad', 'part_1/3dpr.scad']
for name in files:
    dst = output / Path(name).with_suffix(".stl")
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([cad, "-o", str(dst), str(part / name)], check=True)
    assert dst.stat().st_size > 84, dst
```

Edit the full-ID YAML in `config/part_details/` and preserve its taxonomy. See [the build entry point](action_make_all.py) for downstream stages. The project publisher also updates related records.

**Check the result** — Check the head or nut profile, mounting face and cap fit. Keep the driven inserts and plain covers with their matching families. The nut pocket is 5 mm deep. A 5.2 mm nut lifts the cap by 0.2 mm. Allow for that difference on the finished surface.

[Layout SCAD](parts/oobb_part_cosmetic_adapter_m6_nut_12_mm_diameter_7_mm_depth_to_flat/3dpr.scad) · [Layout STL](parts/oobb_part_cosmetic_adapter_m6_nut_12_mm_diameter_7_mm_depth_to_flat/3dpr.stl) · [Printer project](parts/oobb_part_cosmetic_adapter_m6_nut_12_mm_diameter_7_mm_depth_to_flat/working.3mf) · [Plate assignments](parts/oobb_part_cosmetic_adapter_m6_nut_12_mm_diameter_7_mm_depth_to_flat/plates.yaml) · [First of 1 indexed pieces](parts/oobb_part_cosmetic_adapter_m6_nut_12_mm_diameter_7_mm_depth_to_flat/part_1/)

## Rebuild the documentation

Edit the full-ID YAML in `config/part_details/` and preserve its taxonomy.

Edit [working_ai.yaml](working_ai.yaml) for descriptions, links and individual design notes. The [templates](showcase/templates/) control the layout. Install the documentation dependencies with `python -m pip install -r showcase/requirements.txt`.

Each design has its own `parts/<full-id>/README_AI.md`. Run `python working_showcase.py` to refresh the workshop sections and `python working_showcase.py --check` to detect drift. Run `python working_showcase.py --render` to rebuild the [Blender scene](showcase/workshop.blend).
<!-- workshop:end -->

[Project overview](README.md) · [Part definitions](config/part_details/README.md) · [Hardware and asset provenance](source_file/README.md)

The project models printable fastener adapters, cosmetic caps and hand drivers. Use the full taxonomy ID to follow a design from its editable definition to its generated CAD and print projects.

## Assembly guides

The [flat](output/basic_set_to_flat/) and [M6](output/basic_set_to_m6/) sets each include a twelve-page guide. The [driven cap guide](output/driven_caps/) shows all three matched profiles and uses the hex driver for the assembly example. Its optional insert accepts a hex-head M6 bolt. The large cap needs a 12 mm adapter flange and room around the joint.

Make-all renders the installation sequence from the production meshes with `working_render.py` and `render_studio.py`. The `working_manual.py` stage produces the illustrated PDFs, inventories and standalone viewers. Save the HTML locally to use **Save PDF** and **Parts CSV** offline. Run `python working_validate.py` to check the three books, part records, saved slice results and catalogue links.

## Edit and rebuild

1. Edit `config/part_details/<oomp-id>/working.yaml`. Keep the taxonomy and IDs of existing parts stable. Record the source, uncertainty and units when changing a dimension.
2. Run `python working_oomp_populate.py` to refresh the YAML records under `parts_source/` and `parts/`. Use the top-level dimension fields for CAD inputs. Explicit `oobb_details` values override matching fields.
3. Install Python dependencies with `python -m pip install -r requirements.txt`. Put OpenSCAD and Blender on PATH. Run `python action_make_all.py` to regenerate CAD, renders, guides, 3MFs and navigation. `make_all.bat` starts the same build on Windows.
4. Run `python working_3mf.py --slice` after the build to slice the catalogue, individual projects, both 80-piece basic sets and the 40-piece To M6 mini set in Bambu Studio. Check the hashes and warnings in the adjacent `plates.yaml` files.
5. Run `python working_validate.py` to verify the published geometry, individual pieces, archive hashes, Bambu slice reports and illustrated guides.
6. Use `python action_generate_readmes.py` to refresh documentation for an existing build. Put handwritten notes outside the generated README markers.

## Printed pieces

Each standalone design has one permanent `part_1/` export. The indexed records, labels, word list and Blender helpers come from [Project Base](https://github.com/oomlout/project_base/tree/c9dd7faee9777a58e1f8a81fcb89bc4e8ecb7202). Use `python working_printed_pieces.py` after exporting the production meshes to refresh piece previews, CAD copies and manifests. The `build/` render cache is disposable. The assembly guides use direct catalogue destinations so they work independently of registration at oom.lt.

## Fit checks

The 5 mm and 6 mm Screw-Tite 2 variants use Screwfix items 984FY and 101FY as examples. Tite-Fix supplies head diameter ranges. The OpenSCAD seat uses a 90° lower cone with straight relief for the head rim. The retained OOMP hardware meshes illustrate the installation. Check a physical sample for head clearance, cap fit and timber engagement.
