<!-- oomp:readme:start -->
# M6 bolt insert for the 17 mm driver socket · AI notes

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_cosmetic_driver_insert_m10_m6_bolt_19_6299_mm_diameter_12_mm_depth_hex_socket/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_cosmetic_driver_insert_m10_m6_bolt_19_6299_mm_diameter_12_mm_depth_hex_socket/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_cosmetic_driver_insert_m10_m6_bolt_19_6299_mm_diameter_12_mm_depth_hex_socket`

Input | Value
---|---
`size` | `m10`
`fastener_type` | `m6_bolt`
`mounting` | `hex_socket`
`diameter` | `19.6299`
`depth` | `12`
`insert_flats` | `17`
`insert_projection` | `2`
`bolt_head_flats` | `10.35`
`bolt_head_depth` | `4.25`
`bolt_bore` | `6.5`
`overhang` | `True`
`bridge_layer` | `0.2`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_cosmetic_driver_insert_m10_m6_bolt_19_6299_mm_diameter_12_mm_depth_hex_socket"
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

Part ID `oobb_part_cosmetic_driver_insert_m10_m6_bolt_19_6299_mm_diameter_12_mm_depth_hex_socket`

[Printed piece](part_1/) · [Piece index](pieces.json) · Alpha `4qequm` · BIP39 `junk matrix nothing east`

[Part overview](README.md) · [Project workflow](../../README_AI.md)

Edit the [source definition](../../config/part_details/oobb_part_cosmetic_driver_insert_m10_m6_bolt_19_6299_mm_diameter_12_mm_depth_hex_socket/working.yaml). Rebuild with `python action_make_all.py` from the project root.

[Populated record](../../parts_source/oobb_part_cosmetic_driver_insert_m10_m6_bolt_19_6299_mm_diameter_12_mm_depth_hex_socket/working.yaml) · [Generated record](working.yaml) · [Print project and slice checks](plates.yaml)
<!-- oomp:readme:end -->
