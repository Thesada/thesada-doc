---
title: Node case
parent: Hardware
nav_order: 2
description: "The Thesada node case: a printed, gasket-sealed wall case for the base carrier and a LILYGO T-SIM7080G-S3, with a Freenove variant. Renders, photos, materials, inserts, glands and print settings."
---

# Node case

**Printed.** A gasket-sealed wall case for a Thesada node: the [base carrier]({{ site.baseurl }}/hardware/base-carrier.html) at the bottom, a LILYGO T-SIM7080G-S3 on long stacking pins above it and the 18650 cell in the gap. A shorter variant takes a Freenove ESP32-S3 instead of the LILYGO. One parametric OpenSCAD file makes both.

<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="A printed, gasket-sealed wall case for a thesada node" -->
<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="18650 cell under the LILYGO in the gap" -->
<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="A shorter variant takes a Freenove FNK0085 instead of the LILYGO" -->

---

## At a glance

| | LILYGO case | Freenove case |
|---|---|---|
| Outside | 104 x 146 x 55 mm (body 49, lid 6), plus two 16 mm wall ears | 104 x 96 x 59 mm (body 53, lid 6), plus the ears |
| Seal | TPU 95A ring 2.5 x 2.2 mm in a 3.2 x 3.0 mm groove, squeezed 12 % by a lid tongue | same |
| Lid screws | 4x M3 x 12 DIN 912 from the top, heads in counterbores, outside the seal line | same |
| Inserts | 8 mm M3 heat-set inserts in the body corners, 4 mm ones in the four carrier standoffs | same |
| Probe glands | 4 PG7 knockouts in one row on the wall next to J3A to J3D | 4 PG7 knockouts in two staggered rows |
| CT jacks | recessed port panel, TPU boots for the two 3.5 mm plugs, caps for unused seats | same |
| DC jack | knockout in the port wall | knockout in the end wall away from the antenna |
| LTE | flex antenna glued under the lid, or an SMA knockout in the top wall for an external one | no modem |
| Vent | knockout for an adhesive ePTFE patch in the bottom wall | same |
| Mounting | two wall ears, or magnet adapters on the ears for sheet steel | same |

<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="\| Outside \| 104 x 146 x 55 mm \(body 49, lid 6\), plus two 16 mm wall ears \|" -->
<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="\| Outside \| 104 x 96 x 59 mm \(body 53, lid 6\), plus the ears \|" -->
<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="TPU ring 2\.5 x 2\.2 mm in a 3\.2 x 3\.0 groove, squeezed 12 %" -->
<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="4x M3 x 12 DIN 912 from the top into 8 mm long M3 heat-set inserts" -->
<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="carrier on four 5 mm standoffs \(4 mm long M3 heat-set inserts" -->
<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="four PG7 knockouts for the 1-Wire probes" -->
<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="\| PG7 knockouts \| 4 on the right wall next to J3A-D, staggered in two rows \| 4 on the right wall, one row \|" -->
<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="an SMA knockout for an external LTE antenna" -->
<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="Both antennas glue under the lid" -->

The knockouts stay shut by a 0.8 mm membrane on the inside face until you punch them, so an unused hole is still sealed. Punch from outside with a screwdriver.

<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="cut through the wall except for a\n0\.8 mm membrane flush with the inside face" -->

---

## Materials

| Part | Design | As printed |
|---|---|---|
| Body | PETG | white PLA, teal PETG-CF |
| Lid | PETG | PLA on the white case (not in the photo), black PETG on the teal case |
| Gasket | TPU 95A, 100 % infill | black TPU |
| Jack boots, caps | TPU 95A | |
| Label insert | PLA or PETG, a second colour | |

<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="\| `body` \| PETG \| back on the bed, open side up \|" -->
<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="\| `gasket` \| TPU 95A \| flat \| 100 % infill \|" -->

The as-printed materials come from the slicer settings of the print jobs, the colours from the photos above. The white case was printed first, in PLA. PETG is what the design specifies.

The insert hole size depends on the plastic and the insert. `material` and the insert type at the top of the scad pick it from one table, and the `insert_test` coupons print the candidate holes side by side so you can check before printing a body.

<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="\| `material`, `lid_insert`, `pcb_insert` \| pla, m3_small, m3_small \|" -->
<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="\| `insert_test` \| PETG, as the body \|" -->

---

## Print settings

| | PETG body and lid | TPU gasket, boots, caps |
|---|---|---|
| Layer height | 0.20 (0.16 for the lid if the label edge looks rough) | 0.20 |
| Walls | 5 loops, so the 2.4 mm walls print solid | 100 % infill |
| Top / bottom | 5 / 5 | |
| Infill | 25 % gyroid | |
| Speed | profile default | 20 to 25 mm/s, short or no retraction, direct drive |

<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="\| Walls \| 5 loops, so the 2\.4 mm walls print solid \| 100 % infill \|" -->
<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="\| Infill \| 25 % gyroid" -->
<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="\| Speed \| profile default \| 20 to 25 mm/s" -->

Body and lid print without supports: the body on its back, the lid top face down (the STL is already flipped). Two modifier STLs mark the insert bosses and carrier standoffs for solid walls in the slicer. Read layer 1 before printing: the body back and ear outlines, the lid top, the full gasket ring.

<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="Two modifier STLs share the body's coordinate system" -->
<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="Read layer 1 in the slicer before printing" -->

---

## Parts to buy

| Part | Qty | Notes |
|---|---|---|
| M3 x 12 DIN 912 screws | 4 | lid |
| M3 heat-set inserts, 8 mm long | 4 | lid columns |
| M3 heat-set inserts, 4 mm long | 4 | carrier standoffs |
| M3 x 6 screws | 4 | carrier to its standoffs |
| M2 x 6 self-tapping screws | 2 | LILYGO modem end, optional |
| PG7 cable glands | up to 4 | one per probe cable |
| Panel-mount DC barrel jack | 1 | optional, 7.8 mm threaded body |
| Adhesive ePTFE vent patch | 1 | 12 mm |
| Stick-on heatsinks | 3 | ESP32-S3, SIM7080G and PMU on the LILYGO |

<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="Carrier on its standoffs, jacks against the port panel, four M3 x 6\." -->
<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="two M2 x 6 self-tapping\n   screws through its modem-end holes" -->
<!-- claim: repo=thesada-hw file=enclosure/node/README.md match="\| `vent_patch_d` \| 12 \| adhesive ePTFE vent patch" -->

The [case README](https://github.com/Thesada/thesada-hw/blob/main/enclosure/node/README.md) has the assembly steps, the magnet mount, the antenna placement and where every dimension comes from.

---

## Files

| | |
|---|---|
| [node-case.scad](https://github.com/Thesada/thesada-hw/blob/main/enclosure/node/node-case.scad) | The model, every size is a parameter at the top |
| [stl/](https://github.com/Thesada/thesada-hw/tree/main/enclosure/node/stl) | Every LILYGO case part in print orientation |
| [stl/freenove/](https://github.com/Thesada/thesada-hw/tree/main/enclosure/node/stl/freenove) | The Freenove variant parts |
| [png/](https://github.com/Thesada/thesada-hw/tree/main/enclosure/node/png) | Preview renders |
| [README.md](https://github.com/Thesada/thesada-hw/blob/main/enclosure/node/README.md) | Dimensions, sources, parameters, assembly |

Licence: [CERN-OHL-P-2.0](https://github.com/Thesada/thesada-hw/blob/main/LICENSE).
