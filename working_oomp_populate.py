"""Editable dimensions for the cosmetic adapters and their over-caps, in millimetres."""

PROJECT_ID = "oomlout_oobb_part_cosmetic_nut_screw_adapter_version_5"
PROJECT_TITLE = "OOBB cosmetic nut and screw adapters (Version 5)"


def get_fasteners(**kwargs):
    # Dimensions from the original 12 mm, flat, 3dpr models.
    fasteners = []
    fasteners.append({
        "size": "m3",
        "fastener_type": "countersunk",
        "seat_depth": 1.9,
        "seat_radius": 3.6,
        "bore_radius": 1.8,
        "base_depth": 0,
    })
    fasteners.append({
        "size": "m3",
        "fastener_type": "nut",
        "seat_depth": 2.5,
        "seat_radius": 3.462,
        "bore_radius": 1.8,
        "base_depth": 2,
    })
    fasteners.append({
        "size": "m6",
        "fastener_type": "nut",
        "seat_depth": 5,
        "seat_radius": 5.91425,
        "bore_radius": 3.25,
        "base_depth": 2,
    })
    fasteners.append({
        "size": "m3_5",
        "fastener_type": "screw_wood",
        "seat_depth": 4.2,
        "seat_radius": 4.5,
        "bore_radius": 2.375,
        "base_depth": 0,
    })
    return fasteners


def main(**kwargs):
    adapter_diameter = kwargs.get("adapter_diameter", 12)
    wall_thickness = kwargs.get("wall_thickness", 1)
    roof_thickness = kwargs.get("roof_thickness", 1)
    fit_taper = kwargs.get("fit_taper", 0.075)

    sleeve_diameter = kwargs.get("sleeve_diameter", 5.75)
    parts = []
    for mounting in ("to_flat", "to_m6"):
        for fastener in get_fasteners(**kwargs):
            body_depth = fastener["seat_depth"] + fastener["base_depth"]
            sleeve_depth = 0
            if mounting == "to_m6" and 2 * fastener["bore_radius"] < sleeve_diameter:
                sleeve_depth = 1.5 if fastener["fastener_type"] == "nut" else 3
            adapter = {
                **fastener,
                "mounting": mounting,
                "oobb_type": "adapter",
                "diameter": adapter_diameter,
                "body_depth": body_depth,
                "sleeve_depth": sleeve_depth,
                "sleeve_diameter": sleeve_diameter,
                "depth": body_depth + sleeve_depth,
            }
            parts.append(adapter)

            cap = {
                "size": fastener["size"],
                "fastener_type": fastener["fastener_type"],
                "mounting": mounting,
                "oobb_type": "cap",
                "diameter": adapter_diameter + 2 * wall_thickness,
                "depth": body_depth + roof_thickness,
                "wall_thickness": wall_thickness,
                "roof_thickness": roof_thickness,
                "fit_taper": fit_taper,
            }
            parts.append(cap)
    parts.extend(get_driven_parts(**kwargs))
    return parts


def get_driven_parts(**kwargs):
    diameter = kwargs.get("driven_diameter", 30)
    adapter_diameter = kwargs.get("adapter_diameter", 12)
    fit_taper = kwargs.get("fit_taper", 0.075)
    cavity_depth = kwargs.get("driven_cavity_depth", 7.4)
    grip_height = kwargs.get("driven_grip_height", 1.25)
    grip_interference = kwargs.get("driven_grip_interference", 0.05)
    button_height = kwargs.get("button_cap_height", 13)
    socket_head_height = kwargs.get("socket_cap_height", 20)
    socket_recess_depth = kwargs.get("socket_cap_recess_depth", 10)
    button_recess_depth = kwargs.get("button_cap_recess_depth", 3.5)
    driver_height = kwargs.get("driver_height", 50)
    drive_clearance = kwargs.get("drive_clearance", 0.25)
    insert_flats = kwargs.get("insert_flats", 17)
    insert_clearance = kwargs.get("insert_clearance", 0.2)
    socket_depth = kwargs.get("driver_socket_depth", 10)
    insert_projection = kwargs.get("insert_projection", 2)
    bridge_layer = kwargs.get("bridge_layer", 0.2)
    overhang = kwargs.get("overhang", True)
    m6_head_flats = kwargs.get("m6_head_flats", 10.35)
    m6_head_depth = kwargs.get("m6_head_depth", 4.25)
    m6_bore = kwargs.get("m6_bore", 6.5)

    ddict_profiles = []
    ddict_profiles.append({
        "drive": "phillips",
        "drive_label": "Phillips",
        "head": "button_head",
        "cap_height": button_height,
        "recess_depth": button_recess_depth,
        "cross_span": 20,
        "cross_width": 5.2,
    })
    ddict_profiles.append({
        "drive": "hex",
        "drive_label": "Hex",
        "head": "socket_head",
        "cap_height": socket_head_height,
        "recess_depth": socket_recess_depth,
        "recess_flats": 17,
        "edge_flutes": 48,
        "flute_radius": 0.55,
    })
    ddict_profiles.append({
        "drive": "septalobe",
        "drive_label": "Septalobe",
        "head": "button_head",
        "cap_height": button_height,
        "recess_depth": button_recess_depth,
        "lobes": 7,
        "lobe_pitch_radius": 7.2,
        "lobe_radius": 2.4,
        "lobe_core_radius": 7.7,
    })

    ddict_parts = []
    for profile in ddict_profiles:
        drive = profile["drive"]
        ddict_parts.append({
            **profile,
            "oobb_type": "cap",
            "size": "12_mm_adapter",
            "fastener_type": drive,
            "mounting": profile["head"],
            "diameter": diameter,
            "depth": profile["cap_height"],
            "adapter_diameter": adapter_diameter,
            "cavity_depth": cavity_depth,
            "fit_taper": fit_taper,
            "grip_height": grip_height,
            "grip_interference": grip_interference,
        })
        ddict_parts.append({
            **profile,
            "oobb_type": "driver",
            "size": "m10",
            "fastener_type": drive,
            "mounting": "hex_socket",
            "diameter": diameter,
            "depth": driver_height,
            "tip_depth": profile["recess_depth"] - 0.5,
            "drive_clearance": drive_clearance,
            "socket_flats": insert_flats + 2 * insert_clearance,
            "socket_depth": socket_depth,
            "overhang": overhang,
            "bridge_layer": bridge_layer,
        })
    ddict_parts.append({
        "oobb_type": "driver_insert",
        "size": "m10",
        "fastener_type": "m6_bolt",
        "mounting": "hex_socket",
        "diameter": round(2 * insert_flats / 3**0.5, 4),
        "depth": socket_depth + insert_projection,
        "insert_flats": insert_flats,
        "insert_projection": insert_projection,
        "bolt_head_flats": m6_head_flats,
        "bolt_head_depth": m6_head_depth,
        "bolt_bore": m6_bore,
        "overhang": overhang,
        "bridge_layer": bridge_layer,
    })
    return ddict_parts


def get_usage(**kwargs):
    """The selected OOMP full-detail examples and instructions for each pocket."""
    examples = {}
    examples[("m3", "countersunk")] = {
        "label": "M3 countersunk screw",
        "hardware": "hardware_screw_countersunk_pozidriv_bright_zinc_plated_m3_diameter_10_mm_length",
        "counterpart": "hardware_nut_m3",
        "seat": "Seat an M3 nut in a To flat M3 nut adapter. Hold its flat underside against the back of the plate, pocket facing out. Pass the M3 × 10 mm countersunk screw through the front adapter and plate into the nut. Tighten until the head sits below the rim.",
    }
    examples[("m3", "nut")] = {
        "label": "M3 hex nut",
        "hardware": "hardware_nut_m3",
        "counterpart": "hardware_set_screw_m3_8_mm_length",
        "seat": "Align the M3 nut with the hex pocket and seat it against the floor. Insert the M3 screw from the other face of the plate and tighten. If you cap the nut side, check the screw tip clears the roof.",
    }
    examples[("m6", "nut")] = {
        "label": "M6 hex nut",
        "hardware": "hardware_nut_m6",
        "counterpart": "hardware_set_screw_m6_8_mm_length",
        "bolt_head_example": "hardware_set_screw_m6_12_mm_length",
        "bolt_head_seat": "The same M6 nut adapter also captures an M6 hex-head bolt with a 10 mm head across the flats. Feed the shank through the pocket and plate, align the head flats and seat the head. Tighten an M6 nut on the reverse side and press the cap over the bolt head.",
        "seat": "Seat the hex nut in the pocket and thread an M6 screw in from below. The pocket is 5 mm deep. The 5.2 mm example nut stands 0.2 mm proud and lifts the cap by that amount.",
    }
    examples[("m3_5", "screw_wood")] = {
        "label": "3.5 mm wood screw",
        "hardware": "hardware_screw_wood_pozidriv_net_coat_yellow_plated_m3_5_diameter_16_mm_length_screwtite_419fy",
        "counterpart": None,
        "seat": "Align the plate with a pilot hole in the timber. Drive the wood screw through the adapter into the timber until its head seats below the rim. Select the screw length for your backing.",
    }
    return examples


def assembly_steps(**kwargs):
    details = kwargs["details"]
    example = kwargs["example"]
    steps = []
    steps.append("Choose the adapter and cap for the same fastener. Check the screw length against the plate, adapter and available thread or backing.")
    if details["sleeve_depth"]:
        steps.append(f"Insert the {details['sleeve_diameter']:g} mm locating sleeve into the clearance hole until the flange touches the plate.")
    elif details["mounting"] == "to_m6":
        steps.append("Centre the adapter over the M6 clearance hole. On this nut seat the 6.5 mm through-bore leaves a flat underside.")
    else:
        steps.append("Centre the flat underside of the adapter over the hole, with the fastener pocket facing out.")
    steps.append(example["seat"])
    steps.append("Check that the fastener clears the underside of the cap roof. Press the cap over the flange with its open end toward the plate.")
    return steps


def get_mountings(**kwargs):
    mountings = {}
    mountings["to_flat"] = {
        "title": "To flat",
        "description": "A flat underside bears directly on the mounting surface. Centre the adapter by hand before tightening the fastener.",
        "locate": "Centre the adapter over the clearance hole with the conical seat facing up.",
    }
    mountings["to_m6"] = {
        "title": "To M6",
        "description": "A 5.75 mm locating sleeve enters an M6 clearance hole. It projects 3 mm on the two screw adapters and 1.5 mm on the M3 nut adapter. The M6 nut adapter has a flat underside because its 6.5 mm bore is wider than the sleeve.",
        "locate": "Lower the 3 mm sleeve into the M6 clearance hole until the flange rests on the plate.",
    }
    return mountings


def example_steps(**kwargs):
    mounting = kwargs["mounting"]
    steps = []
    steps.append(("Seat the backing nut", "Seat an M3 nut in a To flat M3 nut adapter. Hold the flat underside against the back of the plate, with the nut pocket facing out."))
    steps.append(("Locate the adapter", get_mountings()[mounting]["locate"]))
    steps.append(("Seat the screw", "Pass the M3 × 10 mm countersunk screw through the front adapter and plate. Thread it into the captured nut and tighten until the head is recessed."))
    steps.append(("Fit the cap", "Press the open end of the matching cap over the flange until its rim meets the plate."))
    return steps
