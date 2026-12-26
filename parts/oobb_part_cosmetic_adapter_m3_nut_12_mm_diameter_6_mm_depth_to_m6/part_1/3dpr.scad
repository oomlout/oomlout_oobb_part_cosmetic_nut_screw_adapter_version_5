$fn = 100;

translate([0, 0, 4.5]) rotate([180, 0, 0])
difference() {
    union() {
        cylinder(h=4.5, d=12);
        translate([0, 0, -1.5]) cylinder(h=1.5, d=5.75);
    }
    translate([0, 0, 2]) cylinder(h=2.5, r=3.462, $fn=6);
    mirror([0, 0, 1]) union() {
    translate([-2, -2.97818, -2.01])
        cube([4, 5.95636, 0.21]);
    translate([-1.9, -1.9, -1.81])
        cube([3.8, 3.8, 0.21]);
    }
    translate([0, 0, -2.5]) cylinder(h=8, r=1.8);
}
