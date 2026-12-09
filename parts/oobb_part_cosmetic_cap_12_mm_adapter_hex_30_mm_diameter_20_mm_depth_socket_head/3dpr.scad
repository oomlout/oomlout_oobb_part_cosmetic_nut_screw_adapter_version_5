$fn = 100;

difference() {
    rotate_extrude() polygon([[0, 0], [14.3, 0], [15.0, 0.7], [15.0, 18.65], [13.65, 20], [0, 20]]);
    rotate_extrude() polygon([[0, -0.01], [6.075, -0.01], [5.95, 1.25], [6.075, 2.5], [6.075, 7.4], [0, 7.4]]);
    translate([0, 0, 10])
        linear_extrude(height=10.01)
            circle(d=19.6299092, $fn=6);
    for (i = [0:47])
        rotate([0, 0, (i + 0.5) * 360 / 48]) translate([15, 0, 2])
            hull() {
                sphere(r=0.55, $fn=16);
                translate([0, 0, 16]) sphere(r=0.55, $fn=16);
            }
}
