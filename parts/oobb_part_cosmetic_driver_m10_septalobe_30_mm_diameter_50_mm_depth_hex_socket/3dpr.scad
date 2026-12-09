$fn = 100;

module bit_outline() {
    offset(delta=-0.25)
        union() {
        circle(r=7.7);
        for (i = [0:6])
            rotate(i * 360 / 7) translate([7.2, 0])
                circle(r=2.4, $fn=40);
    }
}
difference() {
    union() {
        cylinder(h=0.7, d1=28.6, d2=30, $fn=6);
        translate([0, 0, 0.69]) cylinder(h=45.62, d=30, $fn=6);
        translate([0, 0, 46.3]) cylinder(h=0.7, d1=30, d2=28.6, $fn=6);
        translate([0, 0, 46.99])
            linear_extrude(height=2.41) bit_outline();
        translate([0, 0, 49.39])
            linear_extrude(height=0.61, scale=0.92) bit_outline();
    }
    translate([0, 0, -0.01])
        cylinder(h=10.01, d=20.0917894, $fn=6);
    translate([-4.35, -8.68, 9.99])
        cube([8.7, 17.36, 0.21]);
    translate([-4.25, -4.25, 10.19])
        cube([8.5, 8.5, 0.21]);
}
