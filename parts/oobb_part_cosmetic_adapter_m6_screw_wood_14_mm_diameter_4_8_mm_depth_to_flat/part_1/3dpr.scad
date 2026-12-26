$fn = 100;

difference() {
    cylinder(h=4.8, d=14);
    translate([0, 0, 0.8])
        union() {
            cylinder(h=3.05, r1=3.2, r2=6.25);
            translate([0, 0, 3.04])
                cylinder(h=0.97, r=6.25);
        }
    translate([0, 0, -1])
        cylinder(h=6.8, r=3.2);
}
