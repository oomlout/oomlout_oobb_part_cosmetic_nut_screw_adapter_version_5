$fn = 100;

difference() {
    cylinder(h=2.6, d=12);
    translate([0, 0, 0.933975])
        union() {
            cylinder(h=0.866025, r1=3.7, r2=5.2);
            translate([0, 0, 0.856025])
                cylinder(h=0.82, r=5.2);
        }
    translate([0, 0, -1])
        cylinder(h=4.6, r=3.7);
}
