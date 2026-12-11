"""Measure undeformed surfaces. All analysis coordinates are in existing master millimetres."""

import argparse
import sys
from collections import deque
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from survey import bounds, catalog, open_blend, triangles, world_vertices, write_json


BODY = ("king_body", "queen_body", "bishop_body", "rook_body", "knight_rider")
VERTICAL_SLICES = (.025, .06, .10, .14, .18, .23, .30, .37, .45, .50, .55, .60, .65, .70,
                   .75, .80, .85, .90, .94, .975)
SIDE_SLICES = (.23, .30, .38, .44, .50, .56, .62, .70, .77)
AXES = "xyz"
RAY_EPS = 0.0006  # mm at the rest-master scale
SECTION_EPS = 0.0004  # mm, for stitching intersection points only


class Surface:
    def __init__(self, objects):
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        self.trees = [(BVHTree.FromObject(obj, graph, deform=False), obj.matrix_world.copy(),
                       obj.matrix_world.inverted()) for obj in objects]
        v = [world_vertices(obj) * 1000 for obj in objects]
        self.vertices = np.concatenate(v)
        self.low, self.high = self.vertices.min(axis=0), self.vertices.max(axis=0)
        self.span = self.high - self.low
        shifts = np.cumsum([0] + [len(array) for array in v[:-1]])
        self.triangles = np.concatenate([triangles(obj.data) + offset for obj, offset in zip(objects, shifts)])

    def coordinate(self, axis, fraction):
        return float(self.low[axis] + self.span[axis] * fraction)

    def ray(self, origin, direction, max_dist, *, all_hits=False):
        origin = Vector(origin) * 0.001
        direction = Vector(direction).normalized()
        intersections = []
        for tree, world, inverse in self.trees:
            travelled = 0.0
            local_direction = inverse.to_3x3() @ direction
            world_per_local = 1 / local_direction.length
            local_direction.normalize()
            for _ in range(48 if all_hits else 1):
                local_start = inverse @ (origin + direction * (travelled * .001))
                point, normal, _, distance = tree.ray_cast(
                    local_start, local_direction, (max_dist - travelled) * 0.001 / world_per_local)
                if point is None:
                    break
                location = (world @ point) * 1000
                pos = travelled + distance * world_per_local * 1000
                dot = (inverse.to_3x3().transposed() @ normal).normalized().dot(direction)
                intersections.append((pos, list(location), dot))
                travelled = pos + RAY_EPS
                if travelled >= max_dist:
                    break
        intersections.sort(key=lambda item: item[0])
        return [hit for i, hit in enumerate(intersections)
                if i == 0 or hit[0] - intersections[i - 1][0] > RAY_EPS]

    def line(self, axis, coords, sign=1, limit=None):
        fixed_axes = [i for i in range(3) if i != axis]
        start = np.zeros(3)
        start[fixed_axes] = coords
        margin = 1.0
        start[axis] = self.low[axis] - margin if sign > 0 else self.high[axis] + margin
        direction = np.eye(3)[axis] * sign
        distance = self.span[axis] + 2 * margin if limit is None else abs(start[axis] - limit)
        hits = self.ray(start, direction, distance, all_hits=True)
        return hits

    def section(self, axis, fraction):
        level = self.coordinate(axis, fraction)
        vertices = self.vertices
        d = vertices[:, axis] - level
        signs = d >= 0
        tri = self.triangles
        crossing = (signs[tri[:, 0]] != signs[tri[:, 1]]) | (signs[tri[:, 1]] != signs[tri[:, 2]])
        tri = tri[crossing]
        if len(tri) == 0:
            return level, np.empty((0, 2, 3), np.float32)
        # Evaluate the two crossings of every straddled triangle on the original edge.
        hits = []
        face_indices = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            i, j = tri[:, a], tri[:, b]
            crosses = signs[i] != signs[j]
            i, j = i[crosses], j[crosses]
            weight = (d[i] / (d[i] - d[j]))[:, None]
            hits.append(vertices[i] + weight * (vertices[j] - vertices[i]))
            face_indices.append(np.flatnonzero(crosses))
        order = np.argsort(np.concatenate(face_indices), kind="stable")
        return level, np.concatenate(hits)[order].reshape(-1, 2, 3)


def stitched_section(segments, axis):
    """Use an independent BMesh graph for cut contours. Source meshes are read only."""
    if not len(segments):
        return []
    bm = bmesh.new()
    seen = {}
    for segment in segments:
        end = []
        for point in segment:
            key = tuple(np.rint(point / SECTION_EPS).astype(int))
            if key not in seen:
                seen[key] = bm.verts.new(point)
            end.append(seen[key])
        if end[0] != end[1] and not bm.edges.get(end):
            bm.edges.new(end)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=SECTION_EPS)
    unseen = set(bm.verts)
    components = []
    dimensions = [i for i in range(3) if i != axis]
    while unseen:
        first = unseen.pop()
        stack = [first]
        vertices = [first]
        edges = set()
        while stack:
            for edge in stack.pop().link_edges:
                edges.add(edge)
                for vertex in edge.verts:
                    if vertex in unseen:
                        unseen.remove(vertex)
                        stack.append(vertex)
                        vertices.append(vertex)
        length = sum(edge.calc_length() for edge in edges)
        if length < .05:
            continue
        points = np.array([list(v.co) for v in vertices])
        closed = len(vertices) > 2 and all(len(v.link_edges) == 2 for v in vertices)
        area = None
        if closed:
            ordered = [first]
            edge = next(iter(first.link_edges))
            for _ in range(len(vertices) - 1):
                vertex = edge.other_vert(ordered[-1])
                ordered.append(vertex)
                edge = next(item for item in vertex.link_edges if item != edge)
            uv = np.array([list(v.co) for v in ordered])[:, dimensions]
            area = float(abs(uv[:, 0] @ np.roll(uv[:, 1], -1) - uv[:, 1] @ np.roll(uv[:, 0], -1)) * .5)
        components.append({"length_mm": length, "closed": closed, "unsigned_area_mm2": area,
                           "bounds_mm": bounds(points), "endpoints": sum(len(v.link_edges) == 1 for v in vertices)})
    bm.free()
    return sorted(components, key=lambda row: row["length_mm"], reverse=True)


def grid_probes(surface, axis, u_range, v_range, shape=(39, 39), sign=1, clip=None):
    transverse = [i for i in range(3) if i != axis]
    u = np.linspace(*u_range, shape[1]) * surface.span[transverse[0]] + surface.low[transverse[0]]
    v = np.linspace(*v_range, shape[0]) * surface.span[transverse[1]] + surface.low[transverse[1]]
    max_pairs = 8
    layers = np.full((*shape, 2 * max_pairs), np.nan, dtype=np.float32)
    counts = np.zeros(shape, dtype=np.int32)
    paired = np.zeros(shape, dtype=np.uint8)
    for j, v_at in enumerate(v):
        for i, u_at in enumerate(u):
            hits = surface.line(axis, (u_at, v_at), sign=sign, limit=clip)
            counts[j, i] = len(hits)
            layers[j, i, :min(len(hits), 2 * max_pairs)] = [h[1][axis] for h in hits[:2 * max_pairs]]
            paired[j, i] = (len(hits) <= 2 * max_pairs and len(hits) % 2 == 0 and
                            all(h[2] * (-1 if k % 2 == 0 else 1) > 1e-4 for k, h in enumerate(hits)))
    return u, v, layers, counts, paired


def stats(a):
    a = np.asarray(a)
    a = a[np.isfinite(a)]
    return None if not a.size else dict(zip(("min", "p10", "p50", "p90", "max"),
                                            np.quantile(a, [0, .10, .50, .90, 1]).tolist()))


def first_gap(layers, counts, paired):
    return np.where((counts >= 4) & paired.astype(bool), np.abs(layers[..., 2] - layers[..., 1]), np.nan)


def connected_regions(mask):
    visited = np.zeros(mask.shape, dtype=bool)
    for y, x in np.argwhere(mask):
        if visited[y, x]:
            continue
        work = deque([(y, x)])
        visited[y, x] = True
        group = []
        while work:
            cy, cx = work.popleft()
            group.append((cy, cx))
            for dy, dx in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                a, b = cy + dy, cx + dx
                if 0 <= a < mask.shape[0] and 0 <= b < mask.shape[1] and mask[a, b] and not visited[a, b]:
                    work.append((a, b))
                    visited[a, b] = True
        yield np.array(group)


def regional_stats(mask, u, v, values=None):
    output = []
    for group in connected_regions(mask):
        if len(group) < 4:
            continue
        iv, iu = group.T
        output.append({"samples": len(group),
                       "u_extent_mm": [float(u[iu.min()]), float(u[iu.max()])],
                       "v_extent_mm": [float(v[iv.min()]), float(v[iv.max()])],
                       "touches_edge": bool(np.any(iv == 0) or np.any(iu == 0) or
                                            np.any(iv == len(v) - 1) or np.any(iu == len(u) - 1)),
                       "values_mm": None if values is None else stats(values[iv, iu])})
    return sorted(output, key=lambda region: region["samples"], reverse=True)


def largest_rectangle(mask, u, v):
    # Find a complete grid-sample rectangle within the labelled region.
    best = None
    for a in range(len(v)):
        row = mask[a].copy()
        for b in range(a, len(v)):
            row &= mask[b]
            spans = np.flatnonzero(np.diff(np.r_[False, row, False]))
            for first, end in zip(spans[::2], spans[1::2]):
                size = (end - first) * (b - a + 1)
                if best is None or size > best[0]:
                    best = size, first, end - 1, a, b
    if best is None:
        return None
    _, first, last, a, b = best
    return {"u_mm": [float(u[first]), float(u[last])], "v_mm": [float(v[a]), float(v[b])],
            "width_mm": float(u[last] - u[first]), "depth_mm": float(v[b] - v[a])}


def collect_grid(surface, store, data, name, axis, u_range, v_range, shape=(39, 39), sign=1, clip=None):
    u, v, layers, count, paired = grid_probes(surface, axis, u_range, v_range, shape, sign, clip)
    for field, values in (("u", u), ("v", v), ("hits", layers), ("count", count), ("paired", paired)):
        store[f"{name}_{field}"] = values
    first = np.where((count >= 2) & paired.astype(bool), np.abs(layers[..., 1] - layers[..., 0]), np.nan)
    last = np.full(first.shape, np.nan)
    for i in range(2, layers.shape[2] + 1, 2):
        mask = (count == i) & paired.astype(bool)
        last[mask] = np.abs(layers[..., i - 1] - layers[..., i - 2])[mask]
    gap = first_gap(layers, count, paired)
    data[name] = {"axis": AXES[axis], "sign": sign, "grid": list(shape), "clip_axis_mm": clip,
                  "ray_count": int(count.size), "hit_count_histogram": dict(zip(*[x.tolist() for x in np.unique(count, return_counts=True)])),
                  "balanced_hit_rays": int((paired.astype(bool) & (count > 0)).sum()),
                  "first_material_mm": stats(first), "last_material_mm": stats(last),
                  "first_air_mm": stats(gap), "first_hit_axis_mm": stats(layers[..., 0]),
                  "air_regions_gt_0_1_mm": regional_stats(gap > .1, u, v, gap)}
    return u, v, layers, count, paired


def cover_probes(surface, store, out):
    collect_grid(surface, store, out, "back_wall", 1, (.20, .80), (.15, .90), sign=-1)
    collect_grid(surface, store, out, "side_wall", 0, (.20, .88), (.13, .88))
    collect_grid(surface, store, out, "neck_throat", 2, (.28, .72), (.19, .73), sign=-1)


def throne_probes(surface, store, out):
    u, v, layers, _, _ = collect_grid(surface, store, out, "seat", 2, (.075, .925), (.055, .85), (61, 61), sign=-1)
    height = layers[..., 0]
    center = height[20:36, 24:37]
    level = float(np.nanmedian(center))
    tolerance = float(max(surface.span[2] * .014, .5))
    # Restrict to the only level contiguous with the observed central seat.
    floor = np.abs(height - level) <= tolerance
    islands = list(connected_regions(floor))
    origin = np.array([27, 30])
    if islands:
        chosen = min(islands, key=lambda group: np.square(group - origin).sum(axis=1).min())
        floor[:] = False
        floor[tuple(chosen.T)] = True
    out["seat"].update({"center_floor_mm": level, "support_band_tolerance_mm": tolerance,
                        "largest_open_floor_rectangle_mm": largest_rectangle(floor, u, v),
                        "floor_regions": regional_stats(floor, u, v, height)})
    store["seat_floor"] = floor
    collect_grid(surface, store, out, "rim_and_panel", 1, (.22, .78), (.48, .99), sign=-1)
    collect_grid(surface, store, out, "plinth_underside", 2, (.06, .94), (.06, .94), sign=1)


def shield_probes(surface, store, out):
    u, v, layers, count, paired = collect_grid(surface, store, out, "strap", 1, (.10, .90), (.32, .90), (71, 65), sign=-1)
    gap = first_gap(layers, count, paired)
    out["strap"]["rectangles_by_depth_mm"] = {}
    for clearance in (.5, 1, 2, 3, 4, 5):
        out["strap"]["rectangles_by_depth_mm"][str(clearance)] = {
            side: largest_rectangle((gap >= clearance) & mask[None, :], u, v)
            for side, mask in (("low_x", u < np.mean(u)), ("high_x", u > np.mean(u)))
        }
    collect_grid(surface, store, out, "panel", 1, (.37, .63), (.20, .92), sign=1)


def horse_probes(surface, store, out):
    collect_grid(surface, store, out, "saddle", 2, (.23, .77), (.50, .80), (49, 51), sign=-1)
    collect_grid(surface, store, out, "belly", 2, (.08, .92), (.07, .93), (61, 49), sign=1)
    for sign in (-1, 1):
        name = "stirrup_high_x" if sign == -1 else "stirrup_low_x"
        # Keep the independently cast side probe local. Limit lies inside the outer attachment envelope.
        stop = surface.coordinate(0, .75 if sign == -1 else .25)
        u, v, layers, count, paired = collect_grid(surface, store, out, name, 0, (.31, .69), (.14, .49),
                                                    (65, 61), sign, stop)
        air = count == 0
        out[name]["projected_air_regions"] = regional_stats(air, u, v)
        out[name]["window_candidates"] = [
            region for region in out[name]["projected_air_regions"] if not region["touches_edge"]]
        u_focus, v_focus, _, focus_count, _ = collect_grid(
            surface, store, out, name + "_face", 0, (.40, .64), (.16, .43), (69, 73), sign,
            surface.coordinate(0, .92 if sign == -1 else .08))
        out[name + "_face"]["projected_air_regions"] = regional_stats(focus_count == 0, u_focus, v_focus)


def ground_probes(surface, store, out, name):
    u, v, layers, count, paired = collect_grid(surface, store, out, name, 2, (.015, .985), (.015, .985), (71, 61))
    z = layers[..., 0]
    low = surface.low[2]
    contacts = {}
    for dz in (.15, .3, .5, 1, 1.5):
        mask = z <= low + dz
        contacts[str(dz)] = {"samples": int(mask.sum()), "regions": regional_stats(mask, u, v)}
    u_grid, v_grid = np.meshgrid(u, v)
    middle = np.isfinite(z) & (z <= low + 2.2) & (np.abs(u_grid - u.mean()) <= .37 * surface.span[0]) & (
        np.abs(v_grid - v.mean()) <= .37 * surface.span[1])
    hom = np.array([u_grid[middle], v_grid[middle], np.ones(np.count_nonzero(middle))]).T
    if len(hom) >= 4:
        fit = np.linalg.lstsq(hom, z[middle], rcond=None)[0]
        out[name]["base_plane_proxy"] = {"samples": len(hom), "linear_coefficients_abc": fit.tolist(),
                                         "absolute_residual_mm": stats(np.abs(hom @ fit - z[middle]))}
    out[name]["sample_pitch_xy_mm"] = [float(u[1] - u[0]), float(v[1] - v[0])]
    out[name]["contacts_in_z_above_lowest_mm"] = contacts


def detail_probes(surface, name):
    store, out = {}, {}
    if name in BODY:
        collect_grid(surface, store, out, "lower_body_front", 1, (.24, .76), (.015, .54), (55, 47))
        collect_grid(surface, store, out, "lower_body_cross", 0, (.12, .90), (.015, .57), (61, 43))
        collect_grid(surface, store, out, "upper_air", 1, (.06, .94), (.36, .78), (55, 61))
        for side, u in (("high_x", (.79, .998)), ("low_x", (.002, .21))):
            collect_grid(surface, store, out, "hand_" + side, 1, u, (.28, .79), (75, 47))
        ground_probes(surface, store, out, "sole")
    elif name.endswith(("cloak", "cope")):
        cover_probes(surface, store, out)
    elif name.endswith("throne"):
        throne_probes(surface, store, out)
    elif name.endswith("shield"):
        shield_probes(surface, store, out)
    elif name == "knight_horse":
        horse_probes(surface, store, out)
        ground_probes(surface, store, out, "hooves")
    elif name == "pawn_body":
        ground_probes(surface, store, out, "base")
    elif name in ("king_scabbard", "king_sheathed"):
        collect_grid(surface, store, out, "mouth_axial_from_low", 2, (.18, .82), (.17, .83), (37, 41))
        collect_grid(surface, store, out, "long_axis_core", 1, (.30, .70), (.015, .965), (65, 35))
    elif name == "bishop_book":
        collect_grid(surface, store, out, "cover_and_spine", 1, (.10, .90), (.10, .90))
    else:
        collect_grid(surface, store, out, "grip_axis_normal", 1, (.32, .68), (.015, .76), (67, 37))
    return store, out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assets", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--asset", action="append")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    dest = args.output / "measurements"
    dest.mkdir(parents=True, exist_ok=True)
    for name, row in catalog(args.assets).items():
        if args.asset and name not in args.asset:
            continue
        objects = open_blend(Path(row["master_file"]))
        if any(obj.modifiers or (obj.data.shape_keys and len(obj.data.shape_keys.key_blocks) > 1) for obj in objects):
            raise RuntimeError(f"Expected an undeformed rest master: {name}")
        print("MEASURE", name, flush=True)
        surface = Surface(objects)
        samples, summary = detail_probes(surface, name)
        sections = {}
        desired = (SIDE_SLICES, SIDE_SLICES, VERTICAL_SLICES)
        if name == "knight_horse":
            desired = (SIDE_SLICES + (.075, .925), SIDE_SLICES + (.520,), VERTICAL_SLICES + (.275,))
        for axis, cuts in enumerate(desired):
            for fraction in cuts:
                ident = AXES[axis] + f"{round(fraction * 1000):03d}"
                level, segments = surface.section(axis, fraction)
                samples[ident] = segments
                sections[ident] = {"axis": AXES[axis], "fraction": fraction, "level_mm": level, "segments": len(segments),
                                   "curves": stitched_section(segments, axis),
                                   "bounds_mm": bounds(segments.reshape(-1, 3)) if len(segments) else None}
        write_json(dest / (name + ".json"), {"bounds_mm": bounds(surface.vertices), "sections": sections, "rays": summary})
        np.savez_compressed(dest / (name + ".npz"), **samples)
        del surface, samples


if __name__ == "__main__":
    main()
