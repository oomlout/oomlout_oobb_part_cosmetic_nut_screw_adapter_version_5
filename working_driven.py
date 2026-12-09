"""SCAD recipes for the large cap heads, matching bits and bolt insert."""

from math import cos, pi, sin, sqrt


def drive_profile(**kwargs):
    drive = kwargs.get("drive", "hex")
    recess_flats = kwargs.get("recess_flats", 17)
    cross_span = kwargs.get("cross_span", 20)
    cross_width = kwargs.get("cross_width", 5.2)
    lobes = kwargs.get("lobes", 7)
    pitch_radius = kwargs.get("lobe_pitch_radius", 7.2)
    lobe_radius = kwargs.get("lobe_radius", 2.4)
    core_radius = kwargs.get("lobe_core_radius", 7.7)

    if drive == "hex":
        return f"circle(d={2 * recess_flats / sqrt(3):.7f}, $fn=6);"
    if drive == "phillips":
        return f"""union() {{
        square([{cross_span:g}, {cross_width:g}], center=true);
        square([{cross_width:g}, {cross_span:g}], center=true);
    }}"""
    return f"""union() {{
        circle(r={core_radius:g});
        for (i = [0:{lobes - 1}])
            rotate(i * 360 / {lobes}) translate([{pitch_radius:g}, 0])
                circle(r={lobe_radius:g}, $fn=40);
    }}"""


def bridge(**kwargs):
    z = kwargs["z"]
    across_flats = kwargs["across_flats"]
    width = kwargs["width"]
    layer = kwargs.get("bridge_layer", 0.2)
    overhang = kwargs.get("overhang", True)
    if not overhang:
        return ""

    # Close the long sides first, then bridge across the narrower strip.
    length = across_flats - 0.04
    square = width - 0.2
    return f"""
    translate([-{width / 2:g}, -{length / 2:g}, {z - 0.01:g}])
        cube([{width:g}, {length:g}, {layer + 0.01:g}]);
    translate([-{square / 2:g}, -{square / 2:g}, {z + layer - 0.01:g}])
        cube([{square:g}, {square:g}, {layer + 0.01:g}]);"""


def get_cap(**kwargs):
    diameter = kwargs.get("diameter", 30)
    depth = kwargs["depth"]
    head = kwargs.get("head", "button_head")
    recess_depth = kwargs["recess_depth"]
    cavity_depth = kwargs.get("cavity_depth", 7.4)
    adapter_radius = kwargs.get("adapter_diameter", 12) / 2
    taper = kwargs.get("fit_taper", 0.075)
    grip_height = kwargs.get("grip_height", 1.25)
    grip_interference = kwargs.get("grip_interference", 0.05)
    flute_count = kwargs.get("edge_flutes", 48)
    flute_radius = kwargs.get("flute_radius", 0.55)
    radius = diameter / 2
    if depth - recess_depth - cavity_depth < 1:
        raise ValueError("The drive recess needs at least a 1 mm floor above the adapter cavity.")

    if head == "socket_head":
        outline = [[0, 0], [radius - 0.7, 0], [radius, 0.7], [radius, depth - 1.35],
                   [radius - 1.35, depth], [0, depth]]
        texture = f"""
    for (i = [0:{flute_count - 1}])
        rotate([0, 0, (i + 0.5) * 360 / {flute_count}]) translate([{radius:g}, 0, 2])
            hull() {{
                sphere(r={flute_radius:g}, $fn=16);
                translate([0, 0, {depth - 4:g}]) sphere(r={flute_radius:g}, $fn=16);
            }}"""
    else:
        skirt = depth * 0.51
        outline = [[0, 0], [radius - 0.45, 0], [radius, 0.45]]
        for i in range(25):
            angle = i * pi / 48
            outline.append([round(radius * (0.72 + 0.28 * cos(angle)), 6),
                            round(skirt + (depth - skirt) * sin(angle), 6)])
        outline.append([0, depth])
        texture = ""

    mouth_radius = adapter_radius + taper
    # Put the fit band near the opening so it also catches the shallow M3 adapter.
    cavity = [[0, -0.01], [mouth_radius, -0.01],
              [adapter_radius - grip_interference, grip_height],
              [mouth_radius, 2 * grip_height], [mouth_radius, cavity_depth],
              [0, cavity_depth]]
    return f"""difference() {{
    rotate_extrude() polygon({outline});
    rotate_extrude() polygon({cavity});
    translate([0, 0, {depth - recess_depth:g}])
        linear_extrude(height={recess_depth + 0.01:g})
            {drive_profile(**kwargs)}{texture}
}}
"""


def get_driver(**kwargs):
    diameter = kwargs.get("diameter", 30)
    depth = kwargs.get("depth", 50)
    tip_depth = kwargs["tip_depth"]
    clearance = kwargs.get("drive_clearance", 0.25)
    socket_flats = kwargs.get("socket_flats", 17.4)
    socket_depth = kwargs.get("socket_depth", 10)
    shaft = depth - tip_depth
    closing_steps = bridge(z=socket_depth, across_flats=socket_flats, width=socket_flats / 2, **kwargs)

    # Socket down keeps the broad hex on the bed and the drive tip above it.
    return f"""module bit_outline() {{
    offset(delta=-{clearance:g})
        {drive_profile(**kwargs)}
}}
difference() {{
    union() {{
        cylinder(h=0.7, d1={diameter - 1.4:g}, d2={diameter:g}, $fn=6);
        translate([0, 0, 0.69]) cylinder(h={shaft - 1.38:g}, d={diameter:g}, $fn=6);
        translate([0, 0, {shaft - 0.7:g}]) cylinder(h=0.7, d1={diameter:g}, d2={diameter - 1.4:g}, $fn=6);
        translate([0, 0, {shaft - 0.01:g}])
            linear_extrude(height={tip_depth - 0.59:g}) bit_outline();
        translate([0, 0, {depth - 0.61:g}])
            linear_extrude(height=0.61, scale=0.92) bit_outline();
    }}
    translate([0, 0, -0.01])
        cylinder(h={socket_depth + 0.01:g}, d={2 * socket_flats / sqrt(3):.7f}, $fn=6);{closing_steps}
}}
"""


def get_insert(**kwargs):
    depth = kwargs.get("depth", 12)
    flats = kwargs.get("insert_flats", 17)
    head_flats = kwargs.get("bolt_head_flats", 10.35)
    head_depth = kwargs.get("bolt_head_depth", 4.25)
    bore = kwargs.get("bolt_bore", 6.5)
    diameter = 2 * flats / sqrt(3)
    closing_steps = bridge(z=head_depth, across_flats=head_flats, width=bore + 0.4, **kwargs)

    return f"""difference() {{
    union() {{
        cylinder(h=0.65, d1={diameter - 1.3:.7f}, d2={diameter:.7f}, $fn=6);
        translate([0, 0, 0.64]) cylinder(h={depth - 1.28:g}, d={diameter:.7f}, $fn=6);
        translate([0, 0, {depth - 0.65:g}])
            cylinder(h=0.65, d1={diameter:.7f}, d2={diameter - 1.3:.7f}, $fn=6);
    }}
    translate([0, 0, -0.01])
        cylinder(h={head_depth + 0.01:g}, d={2 * head_flats / sqrt(3):.7f}, $fn=6);{closing_steps}
    translate([0, 0, -0.01]) cylinder(h={depth + 0.02:g}, d={bore:g});
}}
"""
