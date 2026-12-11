# CAD

## Source

KBM's Onshape document
[brush-bullet-applicator_KBM-evolve](https://cad.onshape.com/documents/9d9eb91af3f6540b56a5ea5a)
(public), Main workspace at microversion `0c03408d71c052a23454e377` (last
changed 2026-04-01; Main was never saved as a named version). Exported on
2026-12-11, one STEP per part (AP242), from the `brush-pod_total`,
`spinning_disk` and `new_disk_mount_hub` Part Studios; the microversion was
the same before and after the export. Every file shares the `brush-pod_total`
Part Studio's coordinates (z up). The disk parts come from their own Part
Studios and sit in `assembly.step` where KBM's `brush-pod_assy` places them.

| File | KBM part | Part Studio | |
|---|---|---|---|
| `step/hopper.step` | `container_cylinder` | brush-pod_total | Arrow edits 1 and 3 |
| `step/lid.step` | `lid` | brush-pod_total | KBM's export |
| `step/lid_hatch.step` | `lid_hatch` | brush-pod_total | KBM's export |
| `step/mount_arm.step` | `mount_arm` and 2× `side_mount_base` | brush-pod_total | Arrow edit 2 |
| `step/drive_module.step` | `old_driver_module` | brush-pod_total | Arrow edit 3: KBM's printed copy of the Brush Pod's drive module, with M3 insert holes for the hopper screws |
| `step/bottom_cap.step` | `old_bottom_cap` | brush-pod_total | KBM's export |
| `step/spinning_disk.step` | `spinning_disk` | spinning_disk | KBM's export |
| `step/disk_mount_hub.step` | `new_disk_mount_hub` | new_disk_mount_hub | KBM's export: the 6 mm flange coupling's shape, for fit. The coupling is bought |
| `step/disk_hub_cap.step` | `disk_hub_cap` | spinning_disk | KBM's export |
| `step/assembly.step` | | | All of the above in place, from `arrow_edits.py` |
| `step/kbm/` | `container_cylinder`, `mount_arm`, `side_mount_base`, `old_driver_module` at Main; `container_cylinder` at version 3.4.2 (`7f7c2c38c6cc463c3b16b03b`) | brush-pod_total | KBM's exports, unchanged: the inputs of `arrow_edits.py` |

Not in the build: `lock_pin` and `pin_clip` (the one-piece arm has no pins),
`old_disk_gate` (KBM's model of the stock metering disk, replaced by
`spinning_disk`), `quick_release_connector` (KBM's model of the clip half,
which is bought), `mount_base(right)` (the same part as `side_mount_base`
moved 211 mm along x; KBM's assembly uses `side_mount_base` twice), and the
hidden `old_*` models of the stock pod's hopper, top cap and side mount.

## Arrow edits

[`arrow_edits.py`](arrow_edits.py) makes the three edits in build123d from
the STEP files in `step/kbm/` and writes `hopper.step`, `drive_module.step`,
`mount_arm.step`, `assembly.step` and the STLs. It checks its own work and stops if a check
fails. Tested with build123d 0.11.1, cadquery-ocp 7.9.3.1.1 (OpenCascade
7.9.3), trimesh 5.1.0 and numpy 2.5:

```sh
python arrow_edits.py
```

### 1. Exit baffle raise undone

In version 3.4.3 KBM raised the exit baffle over the outlet "to stop pellets
jamming and breaking on too-tight clearance": Onshape features 移动面 1 and
移动面 2, a local face move that lifts a 66 × 17 mm area by up to 7.8 mm.
Version 3.5 then lowered the drive module's top and the hopper floor by
2.7 mm (z 84.0 to 81.3) and reshaped the upper hopper, and Main keeps both
changes. Around the baffle, Main is exactly 3.4.4 moved down 2.7 mm. The
script cuts the box x ±36, y 58 to 83, z 93.0 to 108.8 mm out of Main's
hopper and puts back the same box of the 3.4.2 hopper (before the raise),
moved down 2.7 mm. Main and the moved 3.4.2 hopper have identical sections on
all six faces of the box, so the pieces join without a seam: outside the box
the hopper is Main's, inside it is 3.4.2's (both checked to 0.000 mm by
sampling points on every face).

Baffle underside above the top of the disk. Pellets are 12 mm (KBM's
`brush_bullet_ball`); the disk's pockets go through its 11 mm thickness, so a
seated pellet stands 1.0 mm proud of the disk.

| | Gap |
|---|---|
| KBM's Main (raised) | 9.0 mm (10.7 mm at its leading edge) |
| This hopper (raise undone) | 3.0 mm |
| KBM's 3.4.2 with the stock metering disk | 3.0 mm |

In use, the lower baffle has worked better than KBM's raised one.

### 2. Arm and side mounts in one part

KBM's arm hangs on the two side mounts with a lock pin through each hinge,
held by a pin clip. Each hinge is a stadium knuckle (R7.3 around two centres
at z 96.3 and 101.3 mm, x ±105.5 mm) with an R3.3 pin hole: the side mount
has the two outer knuckles and the arm the middle one, with 0.17 to 0.3 mm
gaps between them. The script unions the arm, the side mount and its copy
moved 211 mm along x, then replaces each hinge, the band z 80 to 120 mm,
with one plain solid block. At z 80 the block meets the plate's section and
at z 120 the leg's (both plain 50 × 8 mm rectangles, so they join face to
face), with straight faces in between. The knuckles, the gaps between them
and the notches where they met are gone, and the block is the same all
across its 50 mm width. On the inside each block has a ledge, 3.5 mm deep
and 6 mm tall, reaching x ±98.2 mm as KBM's knuckle did: it sits 0.2 mm
above the hopper flange, so the pod stops there when it's pushed up into
the arm. Outside z 80 to 120 the part is KBM's arm and side mounts
unchanged. Each plate keeps its four Ø3.3 screw holes (z 43.6 and 73.6 mm),
and the arm keeps its four Ø3.0 clip-plate holes at ±19 mm.

The plates' inner faces were line-to-line with the drive module (x = ±101.5
mm). With the arm in one part, the pod slides up between the plates from
below, so the script moves each plate's inner face out 0.2 mm, to ±101.7 mm,
up to the ledge.

Fit, from the assembly and from sliding the pod up into the arm (checked at
20 heights from 0.5 to 120 mm below its place):

| Minimum distance | In place | On the way in |
|---|---|---|
| Drive module to plates | 0.20 mm | 0.20 mm |
| Hopper flange to the arm | 0.20 mm (under the ledges) | 1.80 mm (to the plates), then it stops at the ledges |
| Lid to arm | 5.6 mm | 5.6 mm |
| Hatch to arm | 5.0 mm | 5.0 mm |

No two parts in `assembly.step` overlap. The one-piece arm is 219 × 50 ×
203 mm.

### 3. M3 inserts for the hopper screws

The hopper is screwed to the drive module through a tab at each side of its
bottom, under each end of the arm (x ±94.15 mm, y 0). These two screws are
what stop the hopper turning on the drive module. In KBM's model each 8 mm
tab has a 4.5 × 5 mm slot over a Ø4.5 × 10 mm blind hole in the drive
module's top, a size no common screw fits. The script closes both with
OpenCascade's defeaturing (the part as if they had never been cut), then cuts
an M3 clearance slot, 3.4 × 3.9 mm (KBM's 0.5 mm of travel along x kept),
and an M3 heat-set insert hole, Ø4.0 × 6 mm like KBM's other insert holes.
It checks that each part's volume changes by exactly the swapped holes
(drive module +167.29 mm³, hopper +118.00 mm³). An M3 × 12 socket-head screw
through the tab takes 4.0 mm of the insert and ends 2.0 mm above the bottom
of the hole; its head sits on a full ring of the tab and clears the arm by
1.3 mm.

## Checks

Volumes in cm³: Onshape's mass properties for KBM's part, the STEP here
(adaptive integration), and the STL.

| Part | Onshape | STEP | STL | STL watertight | Triangles | Size (mm) |
|---|---|---|---|---|---|---|
| `hopper` | 319.798 (raised) | 319.482 | 316.558 | yes | 14,388 | 199.8 × 179.8 × 88.7 |
| `lid` | 103.583 | 103.579 | 103.527 | yes | 40,582 | 202.0 × 189.9 × 25.3 |
| `lid_hatch` | 74.963 | 74.963 | 74.963 | yes | 25,590 | 209.9 × 112.6 × 17.3 |
| `mount_arm` | 188.694 (arm + 2 side mounts) | 189.076 | 189.063 | yes | 26,048 | 219.0 × 50.0 × 202.5 |
| `drive_module` | 542.401 (KBM's holes) | 542.567 | 542.600 | yes | 44,784 | 203.0 × 177.8 × 76.0 |
| `bottom_cap` | 121.953 | 121.953 | 121.902 | yes | 6,164 | 177.8 × 177.8 × 5.3 |
| `spinning_disk` | 170.342 | 170.341 | 170.307 | yes | 60,290 | 150.4 × 150.4 × 12.0 |
| `disk_mount_hub` | 1.129 | 1.129 | no STL | | | 22.0 × 22.0 × 12.0 |
| `disk_hub_cap` | 1.903 | 1.903 | 1.901 | yes | 9,244 | 28.2 × 28.2 × 5.0 |

Every STEP holds one valid solid. The hopper loses 0.21 cm³ in the baffle
box (Main's raised baffle out, 3.4.2's in) and gains 0.12 cm³ where its tab
slots narrow to M3; the drive module gains 0.17 cm³ (two Ø4.5 × 10 mm holes
become Ø4.0 × 6 mm insert holes). The arm gains 0.4 cm³ net: plain
blocks replace the hinges (the knuckles' bulges go, the gaps and pin holes
fill), less 0.2 mm off each plate. The hopper's STL comes out
0.9 % under its STEP because its walls are thin and the mesh sits up to
0.02 mm inside curved faces.

STEP from Onshape is AP242; `arrow_edits.py` writes AP214 (OpenCascade). The
STLs are OpenCascade tessellations at 0.02 mm linear and 0.1 rad angular
deflection, with coincident vertices merged at 0.00001 mm to close mesher
seams.

## Revision history

KBM's version notes, translated from Chinese. Dates are UTC.

| Version | Date | Notes |
|---|---|---|
| Start | 2024-12-10 | Initial modeling |
| 1 | 2024-12-19 | Findings: hatch tolerance interferes with the toothed edge; hatch comes off too easily; lid and hatch need +0.75 mm thickness; lid rear end needs retention |
| 2 | 2024-12-19 | Needs ~8 cm more clearance under the mount so a hand can reach in |
| 2.1 | 2024-12-19 | Fillet regions need strength adjustment |
| 2.2 | 2024-12-19 | Fillet strength corrected further |
| 2.3 | 2024-12-19 | Element names fixed |
| 2.4 | 2025-01-04 | Cut the hook off the lid slide groove and closed up the groove-to-rail gap, for print reliability and smoother fit |
| 2.5 | 2025-01-09 | Findings: lid open/close friction too high; rear snap latch too weak |
| 2.6 | 2025-01-09 | Stronger cover plate; less hatch friction; mount arm profile tuned, lightening holes added |
| 3.0 | 2025-01-12 | Mount arm gets quick-release and safety-lock features; lightening holes rearranged; stiffening-rib math error fixed |
| 3.0.1 | 2025-01-12 | Non-essential chamfers removed for printing |
| 3.0.2–3.0.3 | 2025-01-12 | Feature tree order fixed |
| 3.0.4 | 2025-01-13 | Assembly mate errors removed |
| 3.1 | 2025-01-22 | From Julius's test prints: hinge/pin side clearance 0.1 → 0.17 mm, shaft clearance 0.15 mm; safety lock pin stiffer so it takes a reasonable force to open |
| 3.2 | 2025-01-23 | Per Julius: side and shaft clearance 0.2 mm |
| 3.2.1 | 2025-01-24 | Per Julius: side and shaft clearance 0.3 mm |
| 3.2.2 | 2025-01-25 | Mount arm hinge joined in a more standard way |
| 3.3 | 2025-01-30 | Hinge redesigned (simpler), clearances back to 0.2–0.24 mm; latch and safety pins resized and strengthened; arm lightening holes rounded for print quality |
| 3.3.1 | 2025-01-30 | Bad tangency near the arm hinge fixed; arm re-mated |
| 3.3.2 | 2025-02-12 | Part names cleaned up, redundant parts removed, BOM table added. **First version handed over for building** |
| 3.4 | 2025-03-11 | After the March 2025 crash findings: round lightening holes in the upper mount arm replaced by a lattice |
| 3.4.1 | 2025-03-11 | Missed fillets added |
| 3.4.2 | 2025-03-11 | Less lattice, to fix possible weakness in the lower arm |
| 3.4.3 | 2025-09-09 | Exit baffle raised, to stop pellets jamming and breaking on too-tight clearance |
| 3.4.4 | 2025-09-26 | Feature history errors fixed (3.4.3 lost the lid and hatch) |
| 3.5 | 2025-11-02 | Overall design of the stock-pod structure refined; feature errors fixed. From the document: the drive module model gains a motor mount (`motor_mount_hole`), bottom-cap insert holes (`buttom_cap_screw_insert`) and cable inlets; its top and the hopper floor drop 2.7 mm; hopper and arm reshaped |
| Main (no version) | 2026-03-20 to 2026-04-01 | No note; from the document history: printed spinning disk, disk mount hub and hub cap (`spinning_disk_assy`) added, pellet reference model inserted, hopper and side mounts changed again. The base of this folder's parts |
| Arrow edits | 2026-12-11 | Not KBM's: exit baffle raise undone, arm and side mounts in one part, M3 inserts for the hopper screws (`arrow_edits.py`) |
