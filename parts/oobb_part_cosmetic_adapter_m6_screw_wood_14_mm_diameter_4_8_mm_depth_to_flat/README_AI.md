<!-- oomp:readme:start -->
# 6 mm Screw-Tite 2 adapter - To flat · AI notes

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_cosmetic_adapter_m6_screw_wood_14_mm_diameter_4_8_mm_depth_to_flat/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_cosmetic_adapter_m6_screw_wood_14_mm_diameter_4_8_mm_depth_to_flat/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_cosmetic_adapter_m6_screw_wood_14_mm_diameter_4_8_mm_depth_to_flat`

Input | Value
---|---
`size` | `m6`
`fastener_type` | `screw_wood`
`mounting` | `to_flat`
`diameter` | `14`
`depth` | `4.8`
`bore_radius` | `3.2`
`seat_radius` | `6.25`
`seat_depth` | `4.0`
`seat_mouth_depth` | `0.95`
`body_depth` | `4.8`
`sleeve_depth` | `0`
`sleeve_diameter` | `5.75`
`catalogue_order` | `2`
`basic_set_order` | `12`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_cosmetic_adapter_m6_screw_wood_14_mm_diameter_4_8_mm_depth_to_flat"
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

Part ID `oobb_part_cosmetic_adapter_m6_screw_wood_14_mm_diameter_4_8_mm_depth_to_flat`

[Printed piece](part_1/) · [Piece index](pieces.json) · Alpha `3q0tbw` · BIP39 `garage erupt write cloth`

[Part overview](README.md) · [Project workflow](../../README_AI.md)

Edit the [source definition](../../config/part_details/oobb_part_cosmetic_adapter_m6_screw_wood_14_mm_diameter_4_8_mm_depth_to_flat/working.yaml). Rebuild with `python action_make_all.py` from the project root.

[Populated record](../../parts_source/oobb_part_cosmetic_adapter_m6_screw_wood_14_mm_diameter_4_8_mm_depth_to_flat/working.yaml) · [Generated record](working.yaml) · [Print project and slice checks](plates.yaml)

## Fit evidence

The design uses a 12 mm maximum head diameter. 90 degree lower seat and straight head relief are design assumptions. Physical fit has not been checked.

[Screwfix example](https://www.screwfix.com/p/screw-tite-2-pz-double-countersunk-thread-cutting-screws-6mm-x-100mm-50-pack/101fy) · [Tite-Fix dimensions](https://www.tite-fix.co.uk/product/screw-tite-multipurpose-screw/)
<!-- oomp:readme:end -->
