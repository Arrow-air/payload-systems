# Brush Bullet Dispenser BOM

One dispenser. The printed parts are KBM's design at Onshape Main with the three
Arrow edits ([`cad/README.md`](cad/README.md)); the second table is everything
else the build needs. Costs are indicative (December 2026).

## Printed parts

| Part | Qty | STEP / STL | Solid volume | Size (mm) | Print notes |
|---|---|---|---|---|---|
| hopper | 1 | [step](cad/step/hopper.step) / [stl](cad/stl/hopper.stl) | 319 cm³ | 200 × 180 × 89 | Origin side up, supports on (the exit baffle inside needs them) |
| lid | 1 | [step](cad/step/lid.step) / [stl](cad/stl/lid.stl) | 104 cm³ | 202 × 190 × 25 | Flat side down, tough filament |
| lid_hatch | 1 | [step](cad/step/lid_hatch.step) / [stl](cad/stl/lid_hatch.stl) | 75 cm³ | 210 × 113 × 17 | Flat side down |
| mount_arm | 1 | [step](cad/step/mount_arm.step) / [stl](cad/stl/mount_arm.stl) | 189 cm³ | 219 × 50 × 203 | Arm and both side mounts in one solid part. On its side; needs a bed of 220 mm or more both ways |
| drive_module | 1 | [step](cad/step/drive_module.step) / [stl](cad/stl/drive_module.stl) | 543 cm³ | 203 × 178 × 76 | Holds the motor; 13 inserts |
| bottom_cap | 1 | [step](cad/step/bottom_cap.step) / [stl](cad/stl/bottom_cap.stl) | 122 cm³ | 178 × 178 × 5 | |
| spinning_disk | 1 | [step](cad/step/spinning_disk.step) / [stl](cad/stl/spinning_disk.stl) | 170 cm³ | 150 × 150 × 12 | Metering disk, 12 pockets; 4 inserts |
| disk_hub_cap | 1 | [step](cad/step/disk_hub_cap.step) / [stl](cad/stl/disk_hub_cap.stl) | 1.9 cm³ | 28 × 28 × 5 | Clamps the coupling flange |

1,524 cm³ of solid in all: about 1.9 kg of PETG or PETG-CF printed solid,
less with infill. KBM's test set was printed in PETG-CF; KBM suggests a tough
filament for the lid. [`disk_mount_hub.step`](cad/step/disk_mount_hub.step)
is KBM's model of the flange coupling below, for fit only; it isn't printed.

## Bought parts

| Item | Qty | Source | Unit cost | Notes |
|---|---|---|---|---|
| Gearmotor, 12 V, 30 rpm, 37 mm gearbox, centered 6 × 14 mm D-shaft (Greartisan) | 1 | [Amazon B071KFT4P7](https://www.amazon.com/dp/B071KFT4P7); second source, Greartisan's same-spec motor with a bracket: [Amazon B0FT7CHQXF](https://www.amazon.com/dp/B0FT7CHQXF) | $14.99 ($19.99 with bracket) | 1:172; rated 0.6 A and 6 kg·cm (maker's figures). Six M3 holes in the gearbox face. Both listings in stock on Dec 11, 2026 |
| Rigid flange coupling, 6 mm bore, steel | 1 | [Amazon B08334N261](https://www.amazon.com/dp/B08334N261) (4-pack); second source: [VXB 6 mm / 6.35 mm pair](https://vxb.com/products/6mm-to-6-35mm-rigid-flanged-coupler-shafts-co) | $6.98 per 4 ($19.99 per pair) | Ø22 × 2 mm flange, four M3 holes 16 mm apart, Ø10 hub, 12 mm overall; set screws included. Fits the disk's Ø22.2 recess and Ø10.2 bore |
| M3 heat-set inserts for Ø4.0 holes, 5.7 mm long (Ruthex or CNC Kitchen M3 × 5.7) | 17 | — | about $0.15 | Drive module: 3 for the bottom cap, 2 for the hopper screws, 8 for the arm's plates. Disk: 4 for the coupling |
| M3 × 6 button-head screws | 6 | — | — | Motor to drive module; heads in Ø6 × 2 mm counterbores. Drill the six Ø2.8 holes to 3.2 mm first |
| M3 × 8 button-head screws | 3 | — | — | Bottom cap; Ø3.5 holes with Ø6 × 1.5 mm counterbores |
| M3 × 12 socket-head screws | 10 | — | — | 8 through the arm plates (Ø3.3 holes) into the drive module's side inserts; 2 through the hopper's tabs (3.4 mm slots) into the inserts in its top |
| M3 × 10 button-head screws | 4 | — | — | Hub cap and coupling flange into the disk's inserts |
| Quick-release clip plate set (Quiver BOM 2112) | 1 set | [Alibaba](https://www.alibaba.com/product-detail/Quick-Release-Clip-Plate-Clamp-Quick_1600982145247.html), order without the PCB | $34 | Use the clip half. The aircraft already carries the fixed half |
| Screws, clip half to mount arm | 4 | — | — | M3 assumed; both parts have Ø3.0 holes at ±19 mm. Length to confirm |
| Attachment interface PCB V1.4, payload side | 1 | [project-quiver `src/pcb/attach_pcb`](https://github.com/Arrow-air/project-quiver/tree/main/src/pcb/attach_pcb) | $10 | Same board as Quiver BOM 3331, populated as the payload side: landing pads U11–U20 plus the J1 header. Sits in the clip half on 4× M2 |
| Molex 12-pin header 207760-1281 (HSUP-008) | 1 | [Mouser](https://www.mouser.com/ProductDetail/Molex/207760-1281) | $1.51 | J1 on the payload-side PCB |
| M2 screws, PCB to clip half | 4 | — | — | |
| Molex MLP receptacle housing, 12 circuits, 204523-1201 (HSUP-009) | 1 | [Mouser](https://www.mouser.com/ProductDetail/Molex/204523-1201) | $0.42 | Mates J1 on the PCB |
| Molex pre-crimped lead 79758-1149 (HSUP-012) | 4 | [Mouser](https://www.mouser.com/ProductDetail/Molex/79758-1149) | $1.29 | J1-2 and J1-4 (12VSW) to motor +, J1-6 and J1-8 (GND) to motor − |
| Heat shrink | as req. | — | — | Lead-to-motor splices |
| Filament, PETG or PETG-CF | ~2 kg | — | — | PETG-CF is what KBM's test set was printed in |

About $85 in bought parts per dispenser: motor $15, quick-release set $34,
PCB $10, Molex parts $7, a 4-pack of couplings $7, and screws and inserts
bought in packs (about $10). Plus about 2 kg of filament.

Not needed on ICD 1.0 aircraft: the 5 V relay module Quiver PT1 used to
switch the motor
([Amazon B00LW15A4W](https://www.amazon.com/dp/B00LW15A4W)). The aircraft's
12VSW relay does that job now.
