$fn = 100;

difference() {
    union() {
        cylinder(h=0.65, d1=18.3299092, d2=19.6299092, $fn=6);
        translate([0, 0, 0.64]) cylinder(h=10.72, d=19.6299092, $fn=6);
        translate([0, 0, 11.35])
            cylinder(h=0.65, d1=19.6299092, d2=18.3299092, $fn=6);
    }
    translate([0, 0, -0.01])
        cylinder(h=4.26, d=11.9511506, $fn=6);
    translate([-3.45, -5.155, 4.24])
        cube([6.9, 10.31, 0.21]);
    translate([-3.35, -3.35, 4.44])
        cube([6.7, 6.7, 0.21]);
    translate([0, 0, -0.01]) cylinder(h=12.02, d=6.5);
}
