"""Read-only floor-aware adaptation of the uploaded navigation GraphData and A*.

The Flutter exporter supplies the exact paths split at doorway projections.
All coordinates are local sheet points on the named floor. Never draw a
straight line between points belonging to two different floors.
"""
import heapq
import json
import math
from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

router = APIRouter(prefix="/navigation", tags=["navigation"])
NAMES = ["Ground", "First", "Second"]


class PathRequest(BaseModel):
    start_id: int | str
    end_id: int | str
    step_free: bool = False


class GraphData:
    def __init__(self, floor):
        self.coords = floor["vertices"]
        self.scale = floor["scale"]
        self.adjacency = {key: [] for key in self.coords}
        for a, b, cost, stairs, points in floor["edges"]:
            self.adjacency[a].append((b, cost, stairs, points))
            self.adjacency[b].append((a, cost, stairs, points[::-1]))


@lru_cache(maxsize=1)
def campus():
    path = Path(__file__).resolve().parents[2] / "data" / "navigation.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    places = {}
    for level, floor in enumerate(data["floors"]):
        for place in floor["places"]:
            places[place["id"]] = dict(place, floor=level, number=len(places)+1)
    return [GraphData(f) for f in data["floors"]], places, data["stairs"]


def astar(graph, start, goal, step_free=False):
    """A* with multiple possible entrances and actual polyline weights."""
    if start["id"] == goal["id"]:
        return 0, [[start["x"], start["y"]]]
    if step_free and any(p["kind"] in {"stairs", "fire_escape"} for p in (start, goal)):
        return None
    goals = {key: (distance, [x, y]) for key, distance, x, y in goal["access"]}
    if not goals:
        return None
    open_heap, costs, previous = [], {}, {}

    def relax(key, cost, parent, points):
        if cost >= costs.get(key, math.inf):
            return
        costs[key] = cost
        previous[key] = (parent, points)
        h = min(graph.scale * math.dist(graph.coords[key], graph.coords[g]) + info[0]
                for g, info in goals.items())
        heapq.heappush(open_heap, (cost + h, cost, key))

    for key, distance, x, y in start["access"]:
        relax(key, distance, None, [[x, y], graph.coords[key]])
    best, end = math.inf, None
    while open_heap:
        estimate, cost, current = heapq.heappop(open_heap)
        if estimate >= best:
            break
        if cost != costs[current]:
            continue
        if current in goals and cost + goals[current][0] < best:
            best, end = cost + goals[current][0], current
        for neighbor, length, stairs, points in graph.adjacency[current]:
            if not step_free or not stairs:
                relax(neighbor, cost + length, current, points)
    if end is None:
        return None
    parts = [[goals[end][1]]]
    while end is not None:
        end, points = previous[end]
        parts.append(points)
    route = []
    for section in reversed(parts):
        for point in section:
            if not route or point != route[-1]:
                route.append(point)
    return round(best, 2), route


@router.get("/", include_in_schema=False)
def map_view():
    return FileResponse(Path(__file__).resolve().parents[2] / "templates" / "navigation.html")


@router.get("/plan")
def floor_plan():
    graphs, places, _ = campus()
    geometry = []
    for level, graph in enumerate(graphs):
        # Keep only connected corridors leading to mapped destinations.
        reached = set()
        stack = [link[0] for p in places.values() if p["floor"] == level for link in p["access"]]
        while stack:
            key = stack.pop()
            if key in reached:
                continue
            reached.add(key)
            stack.extend(edge[0] for edge in graph.adjacency[key])
        lines = [points for u in sorted(reached) for v, _, _, points in graph.adjacency[u] if u < v]
        for p in places.values():
            if p["floor"] == level:
                for vertex, _, x, y in p["access"]:
                    if graph.coords[vertex] != [x, y]:
                        lines.append([graph.coords[vertex], [x, y]])
        geometry.append(lines)
    return {**locations(), "geometry": geometry}


@router.get("/locations")
def locations():
    _, places, _ = campus()
    return {
        "floors": NAMES,
        "locations": [{k: v for k, v in p.items() if k != "access"}
                      for p in places.values()],
    }


def _instructions(points):
    # Sample longer vectors to avoid announcing tiny CAD bends.
    marks = [points[0]]
    for p in points[1:-1]:
        if math.dist(marks[-1], p) >= 24:
            marks.append(p)
    if marks[-1] != points[-1]:
        marks.append(points[-1])
    angle, steps = None, []
    for a, b in zip(marks, marks[1:]):
        heading = math.atan2(b[1] - a[1], b[0] - a[0])
        delta = 0 if angle is None else math.degrees(heading - angle)
        turn = (delta + 180) % 360 - 180
        if angle is None or abs(turn) >= 35:
            action = "Continue" if angle is None else ("Turn right" if turn > 0 else "Turn left")
            if abs(turn) > 155:
                action = "Turn around"
            steps.append({"action": action, "meters": 0.0})
        steps[-1]["meters"] += math.dist(a, b)*0.14
        angle = heading
    return [f"{step['action']} for about {max(1, round(step['meters']))} m" for step in steps]


@router.post("/path")
def find_path(request: PathRequest):
    graphs, places, cores = campus()
    numbers = {p["number"]: p for p in places.values()}

    def resolve(key):
        p = numbers.get(key) if isinstance(key, int) else places.get(key)
        if not p:
            raise HTTPException(404, "Location not found")
        return p

    a, b = resolve(request.start_id), resolve(request.end_id)
    start, end = a["floor"], b["floor"]
    best = None
    if start == end:
        result = astar(graphs[start], a, b, request.step_free)
        if result:
            best = [(a, b, result)]
    elif not request.step_free:
        delta = 1 if end > start else -1
        levels = list(range(start, end+delta, delta))
        # Only continuous stair cores can link two levels.
        for core in cores:
            landings = [places.get(("gf" if f == 0 else f"f{f}") + "_stairs_" + core)
                        for f in levels]
            if not all(landings):
                continue
            legs = []
            for level, landing in zip(levels, landings):
                src = a if level == start else landing
                dest = b if level == end else landing
                result = astar(graphs[level], src, dest)
                if not result:
                    break
                legs.append((src, dest, result))
            else:
                if best is None or sum(l[2][0] for l in legs) < sum(l[2][0] for l in best):
                    best = legs
    if not best:
        raise HTTPException(404, "No mapped path for this route preference")
    route, legs = [], []
    for i, (src, dest, (length, points)) in enumerate(best):
        level = src["floor"]
        route.extend({"floor": level, "x": x, "y": y} for x, y in points)
        directions = _instructions(points)
        if i+1 < len(best):
            to = best[i+1][0]["floor"]
            name = dest["name"].split(" · ")[0]
            directions.append(f"Take {name} {'up' if to > level else 'down'} to {NAMES[to]} floor")
        else:
            directions.append(f"Arrive at {dest['name']}")
        legs.append({"floor": level, "from": src["id"], "to": dest["id"],
                     "directions": directions, "points": points,
                     "horizontal_meters": round(length*0.14, 1)})
    return {"route": route, "legs": legs, "provisional": True,
            "horizontal_meters": round(sum(l[2][0] for l in best)*0.14, 1)}
