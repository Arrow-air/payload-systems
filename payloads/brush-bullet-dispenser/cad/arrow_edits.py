"""Arrow edits to KBM's Brush Bullet dispenser (Onshape document 9d9eb91af3f6540b56a5ea5a,
Main workspace at microversion 0c03408d71c052a23454e377).

Reads KBM's STEP exports in step/kbm/ (kept unchanged) and writes:

  step/hopper.step        container_cylinder with KBM's 3.4.3 exit-baffle raise undone and M3
                          clearance slots in its two bottom tabs
  step/drive_module.step  old_driver_module with M3 heat-set insert holes for the hopper screws
  step/mount_arm.step     mount_arm and both side_mount_base parts as one part: hinges replaced by
                          plain solid blocks (no lock pins or pin clips), plates 0.2 mm clear of
                          the drive module
  step/assembly.step   every part in place, in KBM's Part Studio frame (z up)
  stl/<part>.stl       a print mesh for every printed part in step/ (not disk_mount_hub: that is
                       KBM's model of the bought flange coupling, kept for fit)

and prints the checks table used in cad/README.md.

Run:  python arrow_edits.py   (any directory; paths are relative to this file)
Tested with build123d 0.11.1, cadquery-ocp 7.9.3.1.1 (OCCT 7.9.3), trimesh 5.1.0, numpy 2.5.

Baffle. KBM raised the exit baffle in version 3.4.3 (Onshape features 移动面 1 and 2, a local
face move over the outlet). Version 3.5 then lowered the drive module top and the hopper floor
by 2.7 mm (z 84.0 -> 81.3) and reshaped the upper hopper; Main keeps both changes. The raised
area lies inside BAFFLE_BOX, where Main is exactly 3.4.4 moved down 2.7 mm. The script cuts that
box out of Main's hopper and puts back the same box of the 3.4.2 hopper (before the raise),
moved down 2.7 mm. The two pieces meet only on the box faces, and the script first checks that
Main and the moved 3.4.2 hopper have identical sections on all six of them.

Arm. KBM's arm hangs on the two side mounts with a lock pin through each hinge (stadium
knuckles around an R3.3 pin hole, 0.17-0.3 mm gaps between them). The script unions the arm,
the side mount and its copy 211 mm along x (KBM's assembly uses side_mount_base twice), then
replaces each hinge, the band z 80 to 120 mm, with one plain block. The block's outline runs
straight from the plate's section at z 80 to the leg's at z 120 (both plain rectangles), so the
knuckles, the gaps between them and the saddle notches are all gone. On the inside each block
keeps a ledge where KBM's knuckle reached over the hopper flange: 3.5 mm deep, 0.2 mm above the
flange, so the pod stops there when it's pushed up into the arm. The plates' inner faces were
line-to-line with the drive module (x = +-101.5); they are moved out to +-101.7 so the pod
slides in from below.

Hopper screws. The hopper is screwed to the drive module through a tab at each side of its
bottom (x = +-94.15, y = 0): in KBM's model a 4.5 mm slot through the 8 mm tab over a 4.5 x 10 mm
blind hole in the drive module, a size no common screw fits. The script closes both (OCCT
defeaturing: the part as if they had never been cut) and cuts an M3 clearance slot (3.4 mm wide,
KBM's 0.5 mm of travel along x) and an M3 heat-set insert hole (4.0 x 6 mm, as KBM's other
insert holes). An M3 x 12 through the tab then takes 4 mm of the insert.
"""

from pathlib import Path
import json
import math
import sys

import numpy as np
import trimesh
from build123d import (BuildPart, BuildSketch, Box, Compound, Cylinder, Location, Plane, Polygon, Pos,
                       SlotCenterToCenter, Solid, export_step, export_stl, extrude, import_step)
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Defeaturing
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
from OCP.TopAbs import TopAbs_IN
from OCP.gp import gp_Pnt, gp_Trsf

HERE = Path(__file__).resolve().parent
KBM = HERE / "step" / "kbm"
STEP = HERE / "step"
STL = HERE / "stl"

# --- baffle -----------------------------------------------------------------------------------
BAFFLE_BOX = (-36.0, 36.0, 58.0, 83.0, 93.0, 108.8)  # x0 x1 y0 y1 z0 z1 (mm)
V35_DROP = -2.7                                        # 3.5: drive module top 84.0 -> 81.3

# --- arm --------------------------------------------------------------------------------------
HALF_WIDTH = 25.0          # arm and side mounts span y -25..25
SIDE_PITCH = 211.0         # second side mount = first moved +211 mm in x
PLATE_FACE_X = 101.5       # KBM: plates' inner faces, line-to-line with the drive module
PLATE_CLEARANCE = 0.2
PLATE_CUT_TOP = 81.2       # flat plate face ends at z 80.96; drive module top is z 81.3
HINGE_ZONE = (80.0, 120.0) # z band of the hinges: the plate is flat below it, the leg flat above
FLANGE_TOP = 89.3          # hopper flange top face (z); its outer edge is at |x| 99.9
LEDGE_GAP = 0.2            # ledge underside above the flange top
LEDGE_HEIGHT = 6.0
LEDGE_X = 98.2             # ledge inner face |x|: as far in as KBM's knuckle reached

# --- hopper screws ----------------------------------------------------------------------------
SCREW_X = 94.15            # hopper tabs and drive module holes: axes at x = +-94.15, y = 0
KBM_HOLE = (4.5, 10.0)     # KBM: drive module hole, diameter x depth
KBM_SLOT_W = 4.5           # KBM: tab slot width
INSERT_HOLE = (4.0, 6.0)   # M3 heat-set insert hole, as KBM's other insert holes
SLOT_W = 3.4               # M3 clearance

# --- parts in step/ (plain file name -> KBM part name) ------------------------------------------
NOT_PRINTED = {"disk_mount_hub"}   # same size as the 6 mm rigid flange coupling the build buys
PARTS = {
    "hopper": "container_cylinder (baffle raise undone, M3 tab slots)",
    "lid": "lid",
    "lid_hatch": "lid_hatch",
    "mount_arm": "mount_arm + 2x side_mount_base (merged)",
    "drive_module": "old_driver_module (M3 insert holes for the hopper)",
    "bottom_cap": "old_bottom_cap",
    "spinning_disk": "spinning_disk",
    "disk_mount_hub": "new_disk_mount_hub",
    "disk_hub_cap": "disk_hub_cap",
}
# KBM's assembly places spinning_disk_assy flipped and 93.3 mm up; in the Part Studio frame:
C86, S86 = 0.069756473744, 0.99756405026
DISK_PLACEMENT = {
    "spinning_disk": ((C86, S86, 0), (S86, -C86, 0), (0, 0, -1)),
    "disk_hub_cap": ((C86, S86, 0), (S86, -C86, 0), (0, 0, -1)),
    "disk_mount_hub": ((-C86, -S86, 0), (-S86, C86, 0), (0, 0, -1)),
}
DISK_Z = 93.3


def load(path: Path) -> Solid:
    solids = import_step(str(path)).solids()
    assert len(solids) == 1, f"{path.name}: expected one solid, got {len(solids)}"
    return solids[0]


def volume(shape) -> float:
    """Adaptive volume integral (build123d's default .volume reads thin curved parts high)."""
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape.wrapped, props, 1e-7, True, False)
    return props.Mass()


def area(occ_shape) -> float:
    props = GProp_GProps()
    BRepGProp.SurfaceProperties_s(occ_shape, props)
    return props.Mass()


def box_solid(b) -> Solid:
    x0, x1, y0, y1, z0, z1 = b
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def unify(shape) -> Solid:
    """One solid, with faces that lie on the same surface merged (removes the seams a union leaves)."""
    solids = shape.solids()
    assert len(solids) == 1, f"expected one solid, got {len(solids)}"
    u = ShapeUpgrade_UnifySameDomain(solids[0].wrapped, True, True, True)
    u.Build()
    out = Solid(u.Shape()).solids()
    assert len(out) == 1, f"unify gave {len(out)} solids"
    return out[0]


def check_solid(name: str, s: Solid) -> None:
    assert s.is_valid and BRepCheck_Analyzer(s.wrapped).IsValid(), f"{name}: invalid solid"
    assert len(s.shells()) == 1, f"{name}: {len(s.shells())} shells (internal void?)"


# ----------------------------------------------------------------------------------------------
def check_same_sections(a: Solid, b: Solid, bx) -> float:
    """Max symmetric-difference area (mm^2) of a's and b's sections on the six box faces."""
    x0, x1, y0, y1, z0, z1 = bx
    faces = box_solid(bx).faces()
    worst = 0.0
    for f in faces:
        sa = BRepAlgoAPI_Common(a.wrapped, f.wrapped).Shape()
        sb = BRepAlgoAPI_Common(b.wrapped, f.wrapped).Shape()
        diff = area(BRepAlgoAPI_Cut(sa, sb).Shape()) + area(BRepAlgoAPI_Cut(sb, sa).Shape())
        worst = max(worst, diff)
    return worst


def undo_baffle_raise(main: Solid, v342: Solid) -> Solid:
    v342 = v342.moved(Location((0, 0, V35_DROP)))
    mismatch = check_same_sections(main, v342, BAFFLE_BOX)
    assert mismatch < 1e-6, f"box faces cut Main and 3.4.2 differently ({mismatch:.2e} mm2)"
    box = box_solid(BAFFLE_BOX)
    hopper = unify((main - box) + (v342 & box))
    check_solid("hopper", hopper)
    return hopper


# ----------------------------------------------------------------------------------------------
def side_x(shape, z: float, sgn: int) -> tuple:
    """(inner, outer) |x| of the plate or leg on side sgn at height z. Asserts the section there is a
    plain 50 mm wide rectangle, so a block can meet it face to face."""
    sec = shape.intersect(Plane.XY.offset(z))
    edges = [e for e in sec.edges() if sgn * e.center().X > 90]
    assert len(edges) == 4 and all(e.geom_type.name == "LINE" for e in edges), f"z {z}: section isn't a rectangle"
    pts = [p for e in edges for p in (e.start_point(), e.end_point())]
    assert abs(min(p.Y for p in pts) + HALF_WIDTH) < 1e-6 and abs(max(p.Y for p in pts) - HALF_WIDTH) < 1e-6
    xs = [abs(p.X) for p in pts]
    return min(xs), max(xs)


def hinge_outline(sgn: int, lo: tuple, hi: tuple) -> list:
    """XZ outline of the block that replaces a hinge: plate section (z 80) straight to leg section (z 120),
    with the stop ledge on the inside."""
    z0, z1 = HINGE_ZONE
    l0, l1 = FLANGE_TOP + LEDGE_GAP, FLANGE_TOP + LEDGE_GAP + LEDGE_HEIGHT
    assert lo[0] > LEDGE_X + 1 and hi[0] > LEDGE_X + 1, "ledge must reach in past the plate and the leg"
    outline = [(lo[1], z0), (lo[0], z0), (lo[0], l0), (LEDGE_X, l0), (LEDGE_X, l1), (hi[0], z1), (hi[1], z1)]
    return [(sgn * x, z) for x, z in outline]


def inside(poly: list, x: float, z: float, margin: float = 0.05) -> bool:
    """(x, z) inside the polygon and at least margin from its edges."""
    hit, near = False, float("inf")
    for (x1, z1), (x2, z2) in zip(poly, poly[1:] + poly[:1]):
        if (z1 > z) != (z2 > z) and x < x1 + (z - z1) * (x2 - x1) / (z2 - z1):
            hit = not hit
        dx, dz = x2 - x1, z2 - z1
        t = max(0.0, min(1.0, ((x - x1) * dx + (z - z1) * dz) / (dx * dx + dz * dz)))
        near = min(near, ((x - x1 - t * dx) ** 2 + (z - z1 - t * dz) ** 2) ** 0.5)
    return hit and near >= margin


def hinge_block(outline: list) -> Solid:
    plane = Plane(origin=(0, HALF_WIDTH, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))   # sketch (u, v) = world (x, z)
    with BuildPart() as bp:
        with BuildSketch(plane):
            Polygon(*outline, align=None)
        extrude(amount=2 * HALF_WIDTH)
    return bp.part.solids()[0]


def merge_arm(arm: Solid, side: Solid) -> Solid:
    side_r = side.moved(Location((SIDE_PITCH, 0, 0)))
    for sgn in (-1, 1):
        x_face, x_in = sgn * (PLATE_FACE_X + PLATE_CLEARANCE), sgn * (PLATE_FACE_X - 6.5)
        clear = box_solid((min(x_face, x_in), max(x_face, x_in), -HALF_WIDTH - 1, HALF_WIDTH + 1, 30.0, PLATE_CUT_TOP))
        if sgn < 0:
            side = side - clear
        else:
            side_r = side_r - clear
    z0, z1 = HINGE_ZONE
    body = arm.fuse(side, side_r)          # three solids: the hinge gaps keep them apart
    blocks, outlines = [], []
    for sgn in (-1, 1):
        outline = hinge_outline(sgn, side_x(body, z0, sgn), side_x(body, z1, sgn))
        outlines.append(outline)
        blocks.append(hinge_block(outline))
        body = body - box_solid((min(sgn * 94, sgn * 116), max(sgn * 94, sgn * 116),
                                 -HALF_WIDTH - 1, HALF_WIDTH + 1, z0, z1))
    merged = unify(body.fuse(*blocks, glue=True))
    check_solid("mount_arm", merged)
    # the blocks are solid all through: sample inside each outline across the width
    cls = BRepClass3d_SolidClassifier(merged.wrapped)
    for outline in outlines:
        xs = [x for x, _ in outline]
        for x in np.linspace(min(xs), max(xs), 25):
            for z in np.linspace(z0, z1, 41):
                if not inside(outline, x, z):
                    continue
                for y in (-HALF_WIDTH + 0.05, -12.6, 0.0, 13.6, HALF_WIDTH - 0.05):
                    cls.Perform(gp_Pnt(x, y, z), 1e-7)
                    assert cls.State() == TopAbs_IN, f"block not solid at ({x:.2f}, {y}, {z:.2f})"
    return merged


def clearance(a: Solid, b: Solid) -> float:
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value()


# ----------------------------------------------------------------------------------------------
def faces_within(s: Solid, box) -> list:
    x0, x1, y0, y1, z0, z1 = box
    out = []
    for f in s.faces():
        b = f.bounding_box()
        if b.min.X >= x0 and b.max.X <= x1 and b.min.Y >= y0 and b.max.Y <= y1 and b.min.Z >= z0 and b.max.Z <= z1:
            out.append(f)
    return out


def remove_faces(s: Solid, faces: list, what: str) -> Solid:
    """Remove a hole's faces and close it up (OCCT defeaturing): the part as if the hole had never been cut."""
    d = BRepAlgoAPI_Defeaturing()
    d.SetShape(s.wrapped)
    for f in faces:
        d.AddFaceToRemove(f.wrapped)
    d.SetRunParallel(False)
    d.Build()
    assert d.IsDone(), f"{what}: defeaturing failed"
    return unify(Solid(d.Shape()))


def slot_prism(xc: float, travel: float, width: float, z0: float, z1: float) -> Solid:
    """Stadium slot along x centred on (xc, 0), its centres `travel` apart, as a prism from z0 to z1."""
    with BuildPart() as bp:
        with BuildSketch(Plane(origin=(xc, 0, z0), x_dir=(1, 0, 0), z_dir=(0, 0, 1))):
            SlotCenterToCenter(travel, width)
        extrude(amount=z1 - z0)
    return bp.part.solids()[0]


def m3_hopper_screws(hopper: Solid, drive: Solid) -> tuple:
    """Each hopper tab: KBM's 4.5 mm slot and the 4.5 x 10 mm hole under it become an M3 clearance slot
    over an M3 heat-set insert hole."""
    d_kbm, depth_kbm = KBM_HOLE
    d_ins, depth_ins = INSERT_HOLE
    v_drive, v_hopper = volume(drive), volume(hopper)
    expected_drive = expected_hopper = 0.0
    for sgn in (-1, 1):
        xc = sgn * SCREW_X
        hole = faces_within(drive, (xc - 2.4, xc + 2.4, -2.4, 2.4, 0.0, 300.0))
        assert sorted(f.geom_type.name for f in hole) == ["CYLINDER", "PLANE"], f"drive module hole at x {xc}"
        top, bottom = max(f.bounding_box().max.Z for f in hole), min(f.bounding_box().min.Z for f in hole)
        assert abs(top - bottom - depth_kbm) < 1e-6, f"drive module hole at x {xc}: depth {top - bottom}"
        drive = remove_faces(drive, hole, f"drive module hole at x {xc}")
        drive = unify(drive - Pos(xc, 0, top - depth_ins / 2 + 0.5) * Cylinder(d_ins / 2, depth_ins + 1.0))
        expected_drive += math.pi / 4 * (d_kbm ** 2 * depth_kbm - d_ins ** 2 * depth_ins)

        slot = faces_within(hopper, (xc - 2.8, xc + 2.8, -2.4, 2.4, 0.0, 300.0))
        assert sorted(f.geom_type.name for f in slot) == ["CYLINDER", "CYLINDER", "PLANE", "PLANE"], f"hopper tab at x {xc}"
        z0, z1 = min(f.bounding_box().min.Z for f in slot), max(f.bounding_box().max.Z for f in slot)
        centres = sorted(BRepAdaptor_Surface(f.wrapped).Cylinder().Axis().Location().X()
                         for f in slot if f.geom_type.name == "CYLINDER")
        travel, mid = centres[1] - centres[0], sum(centres) / 2
        assert abs(mid - xc) < 1e-6 and abs(z0 - top) < 1e-6, f"hopper tab at x {xc} isn't over the hole"
        hopper = remove_faces(hopper, slot, f"hopper tab at x {xc}")
        hopper = unify(hopper - slot_prism(mid, travel, SLOT_W, z0 - 1.0, z1 + 1.0))
        stadium = lambda w: math.pi * w * w / 4 + w * travel
        expected_hopper += (stadium(KBM_SLOT_W) - stadium(SLOT_W)) * (z1 - z0)
    got_drive, got_hopper = volume(drive) - v_drive, volume(hopper) - v_hopper
    assert abs(got_drive - expected_drive) < 0.1, f"drive module: {got_drive:.3f} mm3, expected {expected_drive:.3f}"
    assert abs(got_hopper - expected_hopper) < 0.1, f"hopper: {got_hopper:.3f} mm3, expected {expected_hopper:.3f}"
    check_solid("drive_module", drive)
    check_solid("hopper", hopper)
    print(f"hopper screws: drive module {got_drive:+.2f} mm3, hopper {got_hopper:+.2f} mm3", file=sys.stderr)
    return hopper, drive


# ----------------------------------------------------------------------------------------------
def placed(name: str, s: Solid) -> Solid:
    if name not in DISK_PLACEMENT:
        return s
    (a, b, c), (d, e, f), (g, h, i) = DISK_PLACEMENT[name]
    t = gp_Trsf()
    t.SetValues(a, b, c, 0.0, d, e, f, 0.0, g, h, i, DISK_Z)
    return Solid(BRepBuilderAPI_Transform(s.wrapped, t, True).Shape())


def mesh(step_path: Path, stl_path) -> dict:
    """B-rep checks, and an STL at 0.02 mm / 0.1 rad with coincident vertices merged at 1e-5 mm."""
    s = load(step_path)
    bb = s.bounding_box(optimal=True)
    r = {"valid": bool(s.is_valid and BRepCheck_Analyzer(s.wrapped).IsValid()), "brep_cm3": round(volume(s) / 1000, 3),
         "bbox_mm": [round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)]}
    if stl_path is None:
        return r
    export_stl(s, str(stl_path), tolerance=0.02, angular_tolerance=0.1)
    m = trimesh.load(stl_path, force="mesh")
    m.merge_vertices(digits_vertex=5)
    m.update_faces(m.nondegenerate_faces())
    m.remove_unreferenced_vertices()
    m.export(stl_path)
    m = trimesh.load(stl_path, force="mesh")
    r.update({"watertight": bool(m.is_watertight), "stl_cm3": round(abs(m.volume) / 1000, 3), "triangles": int(len(m.faces))})
    return r


def main() -> int:
    STL.mkdir(exist_ok=True)
    hopper = undo_baffle_raise(load(KBM / "container_cylinder.step"), load(KBM / "container_cylinder_3.4.2.step"))
    hopper, drive = m3_hopper_screws(hopper, load(KBM / "old_driver_module.step"))
    hopper.label = "hopper"
    export_step(hopper, str(STEP / "hopper.step"))
    drive.label = "drive_module"
    export_step(drive, str(STEP / "drive_module.step"))
    arm = merge_arm(load(KBM / "mount_arm.step"), load(KBM / "side_mount_base.step"))
    arm.label = "mount_arm"
    gaps = {"hopper": clearance(arm, hopper), "drive_module": clearance(arm, drive)}
    print("arm clearances (mm): " + ", ".join(f"{k} {v:.3f}" for k, v in gaps.items()), file=sys.stderr)
    assert gaps["hopper"] > LEDGE_GAP - 1e-3 and gaps["drive_module"] > PLATE_CLEARANCE - 1e-3, gaps
    export_step(arm, str(STEP / "mount_arm.step"))

    report, children = {}, []
    for name in PARTS:
        report[name] = mesh(STEP / f"{name}.step", None if name in NOT_PRINTED else STL / f"{name}.stl")
        part = placed(name, load(STEP / f"{name}.step"))
        part.label = name
        children.append(part)
    export_step(Compound(children=children, label="brush-bullet-dispenser"), str(STEP / "assembly.step"))

    print("| Part | KBM part | Solid | STEP cm³ | STL cm³ | Watertight | Triangles | Size (mm) |")
    print("|---|---|---|---|---|---|---|---|")
    for name, r in report.items():
        stl = (f"{r['stl_cm3']:.3f} | {'yes' if r['watertight'] else 'NO'} | {r['triangles']:,}" if "stl_cm3" in r
               else "no STL | | ")
        print(f"| `{name}` | `{PARTS[name]}` | {'1 valid' if r['valid'] else 'INVALID'} | {r['brep_cm3']:.3f} | {stl} | "
              f"{' × '.join(f'{v:g}' for v in r['bbox_mm'])} |")
    print(json.dumps(report), file=sys.stderr)
    return 0 if all(r["valid"] and r.get("watertight", True) for r in report.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
