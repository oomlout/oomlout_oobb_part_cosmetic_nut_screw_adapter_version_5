<!-- oomp:readme:start -->
# M6 hex nut adapter - To flat · AI notes

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_cosmetic_adapter_m6_nut_12_mm_diameter_7_mm_depth_to_flat/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_cosmetic_adapter_m6_nut_12_mm_diameter_7_mm_depth_to_flat/working.yaml) · [Project workflow](../../README_AI.md)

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

Edit the full-ID YAML in `config/part_details/` and preserve its taxonomy. See [the build entry point](../../action_make_all.py) for downstream stages. The project publisher also updates related records.

**Check the result** — Check the head or nut profile, mounting face and cap fit. Keep the driven inserts and plain covers with their matching families. The nut pocket is 5 mm deep. A 5.2 mm nut lifts the cap by 0.2 mm. Allow for that difference on the finished surface.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [First of 1 indexed pieces](part_1/)
<!-- workshop:end -->

Part ID `oobb_part_cosmetic_adapter_m6_nut_12_mm_diameter_7_mm_depth_to_flat`

[Printed piece](part_1/) · [Piece index](pieces.json) · Alpha `6fu5gc` · BIP39 `pink glimpse answer pretty`

[Part overview](README.md) · [Project workflow](../../README_AI.md)

Edit the [source definition](../../config/part_details/oobb_part_cosmetic_adapter_m6_nut_12_mm_diameter_7_mm_depth_to_flat/working.yaml). Rebuild with `python action_make_all.py` from the project root.

[Populated record](../../parts_source/oobb_part_cosmetic_adapter_m6_nut_12_mm_diameter_7_mm_depth_to_flat/working.yaml) · [Generated record](working.yaml) · [Print project and slice checks](plates.yaml)

## Print checks

Keep `overhang: true` and the pocket on the bed. Check for two 0.2 mm bridge layers between the hex seat and the bore. The outside wall must stay closed.
<!-- oomp:readme:end -->
