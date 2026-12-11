# Brush Bullet Dispenser

**Status:** prototype. A unit printed from KBM's Main state (this design before the Arrow edits below) worked well; no flight record is documented for it, and the Arrow edits haven't been printed yet. Earlier KBM revisions, built around Brush Bullet's own Applicator Pod, flew on Quiver prototypes.
**Target port(s):** bottom (needs 12VSW, which only the bottom port has)
**ICD version:** 1.0

A printed dispenser for Brush Bullet herbicide pellets that hangs on the
Quiver's bottom quick-release. It is built on KBM's printed copy of the drive
in Brush Bullet's
[Applicator Pod](https://brushbullet.com/products/applicator-pod) (the "Brush
Pod"), so no Brush Bullet pod is needed: a 12 V gearmotor turns a printed
metering disk under a printed hopper.

Designed by KBM (Dow Fisher Kirisame) in Onshape under the Arrow grant
*Brush Bullet Applicator Initial Modeling Modification For Drones*
([forum](https://dao.arrowair.com/t/93)), with test prints by Julius. Three
Arrow edits on top of KBM's design: the exit baffle is back at its height
before KBM raised it in version 3.4.3, the mount arm and both side mounts are
one part with no lock pins or clips, and the hopper screws to the drive
module with M3 screws into heat-set inserts. Details in
[`cad/README.md`](cad/README.md).

![Dispenser assembly: hopper, lid and hatch on the drive module, under the one-piece mount arm](cad/renders/assembly_iso.png)

## What it does

Hangs under the aircraft on the bottom quick-release. Pellets sit in the
printed hopper. When the flight controller switches on the bottom port's
12VSW rail, the gearmotor turns the printed disk; each of its 12 pockets
carries a pellet under the exit baffle, and pellets drop through two 20 mm
holes in the drive module and bottom cap. The sliding hatch in the lid is the
fill port.

| | |
|---|---|
| Mass | Not weighed. The printed parts are 1,524 cm³ of solid (about 1.9 kg if printed solid; less with infill), plus the motor (about 200 g) and the pellets |
| Power | Gearmotor on 12VSW (bottom port, relay K1, 2 A fuse). Rated 0.6 A (maker's figure); running and stall current not yet measured against that fuse |
| Data | None. The flight controller switches 12VSW |
| Port | bottom |
| Envelope | 250 mm tall from the clip-plate top to the bottom cap, 219 mm across the mount arm, 203 × 178 mm drive module |

## CAD

[`cad/step/`](cad/step/) has one STEP per part and the assembly
(`assembly.step`); [`cad/stl/`](cad/stl/) has print-ready STLs. They come
from KBM's Onshape document at its Main workspace (microversion
`0c03408d71c052a23454e377`, last changed 2026-04-01, never saved as a named
version). The Arrow edits are made in build123d by
[`cad/arrow_edits.py`](cad/arrow_edits.py) from KBM's unchanged exports in
[`cad/step/kbm/`](cad/step/kbm/); rerun it to rebuild `hopper.step`,
`drive_module.step`, `mount_arm.step`, `assembly.step` and the STLs. Version history, the edits,
export settings and checks: [`cad/README.md`](cad/README.md). Live model:
[Onshape](https://cad.onshape.com/documents/9d9eb91af3f6540b56a5ea5a/w/635a8ab526b8b9d145aa4388/e/e4f46004af7e190882276375).

## Build

Parts and sources: [BOM.md](BOM.md).

**Print** in PETG or PETG-CF. KBM's test set was printed in PETG-CF.

- Hopper: origin side up, supports on (the exit baffle inside needs them).
- Lid: flat side down, in a tough filament.
- Hatch: flat side down.
- Mount arm: on its side. It is 219 × 203 mm that way, so it needs a bed of
  at least 220 mm in both directions (a 256 mm bed fits).
- Drive module, bottom cap, spinning disk and hub cap: no notes from KBM.

**Assemble.**

1. Heat-set M3 inserts (for the CAD's Ø4.0 × 6 mm holes): three in the
   drive module's bottom face, two in its top plate (under the hopper's
   tabs), four in each of its two side faces, and four around the center of
   the spinning disk.
2. Motor. The six holes in the drive module's top plate (on a 31 mm circle,
   the gearbox face pattern) are Ø2.8 in the CAD; drill them to 3.2 mm. Put
   the gearmotor in from below with its gearbox face against the top plate
   and its shaft up through the Ø12.5 hole, and fix it with six M3 × 6
   button-head screws from above (the heads sit in Ø6 × 2 mm counterbores).
   Bring the motor leads out through one of the two 10 × 20 mm slots in the
   drive module's wall.
3. Disk. The disk sits on the drive module's top plate and is driven
   through a 6 mm rigid flange coupling (KBM's `disk_mount_hub` is a model
   of it, for fit only). Put the coupling on the motor's D-shaft first, hub
   down, and tighten its set screws on the flat: once the disk is on they're
   covered. Then lower the disk over it, so the hub goes into the disk's
   Ø10.2 bore and the flange sits in the Ø22.2 × 2 mm recess in its top. The
   hub cap goes over the flange, with four M3 × 10 button-head screws through
   the cap and the flange into the disk's inserts.
4. Hopper. Set it on the drive module around the disk, with the tab at each
   side of its bottom over the hole in the drive module's top plate, and screw
   it down with an M3 × 12 socket-head screw through each tab into the
   insert below. These two screws stop the hopper turning on the drive
   module.
5. Bottom cap: three M3 × 8 button-head screws into the bottom inserts.
6. Press the lid onto the hopper until it locks. Hatch: hold its latch outside
   the lid opening, line both sliders up with the lid's toothed edge and push
   it in, then push the small center handle hard to get past the first lock.
   To open, press and push the center handle past the lock and the hatch
   slides forward. To close, pull it back by the side handles and pull it past
   the lock (easier than opening). To remove it, push it up from inside the
   hopper and slide it out.
7. Slide the whole pod up into the mount arm from below, between its two
   plates (0.2 mm clearance each side), until the hopper flange stops against
   the ledges inside the arm. The plate holes then line up with the drive
   module's side inserts (the flange sits 0.2 mm under the ledges once
   screwed). Fix it with eight M3 × 12 socket-head screws.
8. Bolt the quick-release clip half to the top of the arm (4 holes at
   ±19 mm, the same pattern as
   [`2112_attach_plate_payload_side.step`](../../interface/mechanical/)),
   with the payload-side attachment interface PCB in the clip half. The clip
   half fits the arm four ways round. Fit it so that on the aircraft the arm
   runs left to right and the hatch faces the rear: you refill from behind,
   away from the gimbal camera. All four ways clear the Quiver; this one leaves
   42 mm to the nearest landing-gear tube and 48 mm to the camera.

## Wiring (ICD 1.0)

| Attachment interface PCB J1 (payload side) | To |
|---|---|
| 2 and 4, 12VSW | motor + |
| 6 and 8, GND | motor − |

- 12VSW is the bottom port's relay-switched 12 V (relay K1 on FMU_CH2,
  2 A fuse, about 24 W; [ICD §3](../../interface/ICD.md)). It was added to
  the aircraft for this motor. In Mission Planner it is the `P1 12V` relay.
- The mission switches the relay on, waits, and switches it off: the
  motor's on-time sets how many pellets drop.
- Pins 10 (12V_PL) and 12 (FMU_CH1) stay unconnected.
- Quiver PT1 switched the motor through a 5 V relay module on the dispenser
  instead, driven by FC PWM 1 with 5 V from the power PCB. ICD 1.0 aircraft
  have no 5 V at the connector, and 12VSW makes that relay unnecessary.

## Open items

- Weigh a loaded dispenser. The mass above is printed solid only.
- Motor current: measure the running and stall current against the 2 A
  12VSW fuse. A pellet jam is the test: stall the disk and see whether the
  fuse holds.
- Confirm the screws for the clip half. The arm and the clip half both have
  Ø3.0 holes at ±19 mm; the BOM assumes M3.
- Units already in the field are earlier KBM revisions, built on the stock
  pod. The changes between versions are listed in
  [`cad/README.md`](cad/README.md).
