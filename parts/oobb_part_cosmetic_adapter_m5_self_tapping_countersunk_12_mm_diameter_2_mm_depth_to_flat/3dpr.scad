$fn = 100;

difference() {
    cylinder(h=2, d=12);
    translate([0, 0, 0.5])
        cylinder(h=1.5, r1=2.7, r2=4.2);
    translate([0, 0, -1])
        cylinder(h=4, r=2.7);
}
