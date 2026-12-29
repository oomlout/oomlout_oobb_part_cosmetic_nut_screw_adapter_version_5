"""Regenerate the complete catalogue from the editable populate definitions."""

from pathlib import Path

import working_navigation
import working_basic_set
import working_oomp
import working_oomp_populate
import working_scad
import working_render
import working_contact_sheet
import working_printed_pieces
import working_manual
import working_validate


def main(**kwargs):
    kwargs.setdefault("root", Path(__file__).resolve().parent)

    options = working_oomp_populate.main(**kwargs)
    records = working_oomp.main(options=options, **kwargs)
    working_scad.main(records=records, **kwargs)
    working_basic_set.publish(records=records, **kwargs)
    working_render.main(records=records, **kwargs)
    working_contact_sheet.main(records=records, **kwargs)
    working_printed_pieces.main(**kwargs)
    working_manual.main(records=records, **kwargs)
    import working_3mf
    working_3mf.main(root=kwargs["root"], filter=kwargs.get("filter", ""), publish_readme=False)
    working_navigation.main(records=records, **kwargs)
    working_validate.main(records=records, **kwargs)
    print(f"Validated {len(records)} catalogue entries, all three mounting plates and all three assembly guides.")


if __name__ == "__main__":
    main()
    import working_showcase
    working_showcase.main(render=True)
