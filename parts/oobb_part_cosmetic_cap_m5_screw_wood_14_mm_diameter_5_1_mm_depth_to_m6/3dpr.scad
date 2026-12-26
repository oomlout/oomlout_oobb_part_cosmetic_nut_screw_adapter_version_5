$fn = 100;

difference() {
    cylinder(h=5.1, d=14);
    translate([0, 0, 1])
        cylinder(h=4.1, r1=5.925, r2=6.075);
}
