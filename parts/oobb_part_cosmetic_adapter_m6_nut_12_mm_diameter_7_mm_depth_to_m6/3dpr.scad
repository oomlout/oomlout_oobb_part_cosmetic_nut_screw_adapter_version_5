$fn = 100;

translate([0, 0, 7]) rotate([180, 0, 0])
difference() {
    union() {
        cylinder(h=7, d=12);
    }
    translate([0, 0, 2]) cylinder(h=5, r=5.91425, $fn=6);
    mirror([0, 0, 1]) union() {
    intersection() {
        translate([0, 0, -2.02])
            cylinder(h=0.44, r=5.91425, $fn=6);
        union() {
    translate([-3.45, -5.10189, -2.01])
        cube([6.9, 10.2038, 0.21]);
    translate([-3.35, -3.35, -1.81])
        cube([6.7, 6.7, 0.21]);
        }
    }
    }
    translate([0, 0, -1]) cylinder(h=9, r=3.25);
}
