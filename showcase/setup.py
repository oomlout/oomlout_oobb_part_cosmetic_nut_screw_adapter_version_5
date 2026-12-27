"""Arrange this project in millimetres. The studio supplies the Blender primitives."""
PART = ROOT / "parts" / "oobb_part_cosmetic_adapter_m6_nut_12_mm_diameter_7_mm_depth_to_flat"


def arrange(**kwargs):
    bench(100,-4,pad=False)
    cover=PART.parent/"oobb_part_cosmetic_cap_m6_nut_14_mm_diameter_8_mm_depth_to_flat"
    box("Fixture","oak",(0,0,9),(85,36,18),1)
    for x in (-24,0,24):
        mesh(PART/"3dpr.stl","black",pos=(x,0,18),rot=(180,0,0),seat=True)
        if x>=0:
            hardware("nut6",(x,0,20))
            hardware("bolt25",(x,0,0),(180,0,0))
    mesh(cover/"3dpr.stl",pos=(24,0,18.2),rot=(180,0,0),seat=True)
    camera(114,(0,0,15),(.43,-1.31,1.35))
