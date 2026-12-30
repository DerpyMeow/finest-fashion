"""Her proportions, in model pixels before she is drawn larger. Y down, shoulders near 0, ground 24, -Z forward.

A player is drawn at 15/16, so 2.7 blocks are 46.08 pixels. She is eight heads tall: 28.68 pixels from the crown to the ground, drawn TALL times larger from the ground up.
An ordinary avatar has a head of a quarter of its height, hers is an eighth."""
BLOCKS=2.7;GROUND=24.;CROWN=-4.68;CHIN=-1.10
TALL=BLOCKS*16/.9375/(GROUND-CROWN)
CM=(CHIN-CROWN)/22.5            # pixels per centimeter of the head, which is shaped in centimeters: 22.5 from the crown to the chin
AXIS=2.86                       # middle of an arm to the middle of the body
REACH=.93                       # arms against the scale they are drawn on in form.py
SHOULDER,ELBOW,WRIST,TIP=1.28,6.18,10.37,13.44
HIP,KNEE,ANKLE=10.1,16.3,22.4
LEG=1.34                        # middle of a leg
def block(pixels):return pixels*TALL*.9375/16
def pixels(blocks):return blocks*16/.9375/TALL
