"""Arrange this project in millimetres. The studio supplies the Blender primitives."""
PART = ROOT / "parts" / "oobb_part_cosmetic_adapter_m6_nut_12_mm_diameter_7_mm_depth_to_flat"


ASSETS = ROOT / "showcase/models"


def arrange(**kwargs):
    bench(132,-6,pad=False)
    for j in range(3):
        mesh(ASSETS/"deck.stl",("teal","black","yellow")[j],(0,0,6*j),(0,0,90))
    cover=PART.parent/"oobb_part_cosmetic_cap_m6_nut_14_mm_diameter_8_mm_depth_to_flat"
    for x in (-30,0,30):
        mesh(PART/"3dpr.stl","black",pos=(x,0,18),rot=(180,0,0),seat=True)
        if x>=0:
            hardware("nut6",(x,0,20))
            hardware("bolt25",(x,0,0),(180,0,0))
    mesh(cover/"3dpr.stl",pos=(30,0,18.2),rot=(180,0,0),seat=True)
    camera(147,(0,0,12),(.35,-1.42,1.25))
