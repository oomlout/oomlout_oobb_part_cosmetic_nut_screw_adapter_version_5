$fn = 100;

difference() {
    cylinder(h=4.1, d=12);
    translate([0, 0, 0.7])
        union() {
            cylinder(h=2.55, r1=2.7, r2=5.25);
            translate([0, 0, 2.54])
                cylinder(h=0.87, r=5.25);
        }
    translate([0, 0, -1])
        cylinder(h=6.1, r=2.7);
}
