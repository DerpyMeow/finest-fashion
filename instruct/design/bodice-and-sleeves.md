# Fitting bodices, sleeves and gloves

A fitted bodice needs a skin bridge from neck to shoulder, an outer fabric shell, and trim that follows the shell. Inspect the neckline unadorned first. Sample torso(a,t) for curved seams at a changing angle. Scale only X and Z slightly to pull those seams clear. A solid waist and a lighter rolled edge read better than a uniformly bright chest. Celestial.corset uses curved boning, a rolled satin facing, draped chain and pointed appliqué. The twinkle panel remains separate.

Keep shoulder pivots near ±5.95. Limit excess fullness close to the neck. For a puff, use couture.gathered_puff or rose.sleeve. Converge folds at the cuff, round the upper bulge and keep lace at the edge. Oversized continuous tubes with circumferential cords produced the rejected bag-like effect. Check the overlap with the torso when bending forward and lifting a fan.

Construct glove-on and bare variants on the same arm profile. Preserve the cuff, hand point and wrist decorations in both, with opposite masks. Celestial uses a dedicated region on the velvet tile to avoid changing the shoes. embroidery(mesh, True) maps the forearm vertically from y 4.71 through 11.94. The bodice uses u 0–.592, the glove .608–1. The buffer prevents bleed. Fit scallops at the upper edge, dim the pattern towards the hand and align the wrist ribbon independently. Hiding a glove should never hide the entire arm.

For a tailored front use `accused.torso(turn, y, off)`. It spaces points evenly around the rounded torso, so pinstripes keep an equal gap. The waistcoat is two overlapping panels with tubes along each cut edge. The jabot, frills and bow follow `accused.chest`.

For a gathered taffeta sleeve see `rosecloth.sleeve`. It is one tube of cloth, much longer and wider than the arm, held at the top band and the cuff and caught at half height along a slanted line. Only a few gathers reach the outside, so it does not read as two rings. Use a different seed for each arm. `limit` keeps the cloth off the torso. In first person a full sleeve hides the hand, so `Dress.firstPerson` draws the cloth of the Couturiere's sleeve in towards the arm.
