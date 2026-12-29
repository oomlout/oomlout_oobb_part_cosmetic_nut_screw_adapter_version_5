<!-- oomp:readme:start -->
# M7 Confirmat cap - To flat · AI notes

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_cosmetic_cap_m7_confirmat_14_mm_diameter_3_6_mm_depth_to_flat/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_cosmetic_cap_m7_confirmat_14_mm_diameter_3_6_mm_depth_to_flat/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_cosmetic_cap_m7_confirmat_14_mm_diameter_3_6_mm_depth_to_flat`

Input | Value
---|---
`size` | `m7`
`fastener_type` | `confirmat`
`mounting` | `to_flat`
`diameter` | `14`
`depth` | `3.6`
`wall_thickness` | `1`
`roof_thickness` | `1`
`fit_taper` | `0.075`
`catalogue_order` | `3`
`basic_set_order` | `15`
`references.hardware` | `hardware_screw_wood_mdf_confirmat_hex_head_bright_zinc_plated_m7_diameter_50_mm_length`
`references.lengths_mm` | `[40, 50, 70]`
`references.thread_diameter_mm` | `7`
`references.head_diameter_mm` | `10`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_cosmetic_cap_m7_confirmat_14_mm_diameter_3_6_mm_depth_to_flat"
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

Edit the full-ID YAML in `config/part_details/` and preserve its taxonomy. See [the build entry point](../../action_make_all.py) for downstream stages. The project publisher also updates related records.

**Check the result** — Check the head or nut profile, mounting face and cap fit. Keep the driven inserts and plain covers with their matching families.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [First of 1 indexed pieces](part_1/)
<!-- workshop:end -->

Part ID `oobb_part_cosmetic_cap_m7_confirmat_14_mm_diameter_3_6_mm_depth_to_flat`

[Printed piece](part_1/) · [Piece index](pieces.json) · Alpha `1np2cb` · BIP39 `clerk wood demand hour`

[Part overview](README.md) · [Project workflow](../../README_AI.md)

Edit the [source definition](../../config/part_details/oobb_part_cosmetic_cap_m7_confirmat_14_mm_diameter_3_6_mm_depth_to_flat/working.yaml). Rebuild with `python action_make_all.py` from the project root.

[Populated record](../../parts_source/oobb_part_cosmetic_cap_m7_confirmat_14_mm_diameter_3_6_mm_depth_to_flat/working.yaml) · [Generated record](working.yaml) · [Print project and slice checks](plates.yaml)

## Fit evidence

The OOMP M7 Confirmat models share a 120 degree seat and a 0.6 mm rim. The 7.4 mm bore and 10.4 mm mouth allow 0.2 mm radial clearance. The seated head sits about 0.32 mm below the roof. Physical fit is untested.

[OOMP model parameters](https://github.com/oomlout/oomp_hardware_screw_version_5/tree/main/parts/hardware_screw_wood_mdf_confirmat_hex_head_bright_zinc_plated_m7_diameter_50_mm_length/three_d_model/parameters.json)
<!-- oomp:readme:end -->
