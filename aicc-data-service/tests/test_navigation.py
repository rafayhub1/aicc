import unittest
from fastapi import HTTPException
from app.routers.navigation import PathRequest, find_path, floor_plan, locations


def path(a, b, step_free=False):
    return find_path(PathRequest(start_id=a, end_id=b, step_free=step_free))


class NavigationTests(unittest.TestCase):
    def test_all_destinations_connect_to_gate(self):
        data = floor_plan()
        self.assertEqual(data["floors"], ["Ground", "First", "Second"])
        self.assertEqual(len(data["geometry"]), 3)
        self.assertEqual(len(set(p["id"] for p in data["locations"])), 259)
        for place in data["locations"]:
            route = path("gf_gate_02", place["id"])
            self.assertEqual(route["legs"][-1]["to"], place["id"])
            self.assertEqual(route["route"][-1]["floor"], place["floor"])
            self.assertTrue(all(l["directions"] for l in route["legs"]))

    def test_stair_landings_are_shown_on_each_floor(self):
        up = path("gf_gate_02", "f2_computer")
        down = path("f2_computer", "gf_gate_02")
        self.assertEqual(up["horizontal_meters"], down["horizontal_meters"])
        self.assertEqual([leg["floor"] for leg in down["legs"]], [2, 1, 0])
        self.assertEqual(len(up["legs"][1]["points"]), 1)
        self.assertIn("down to First", down["legs"][0]["directions"][-1])
        self.assertIn("up to Second", up["legs"][1]["directions"][-1])
        for a, b in zip(up["legs"], up["legs"][1:]):
            self.assertEqual(a["to"].split("_")[-1], b["from"].split("_")[-1])

    def test_unknown_or_unavailable_routes_have_no_fake_segments(self):
        for args in [("bad-id", "gf_gate_02"), ("gf_gate_02", "f2_art", True)]:
            with self.assertRaises(HTTPException) as error:
                path(*args)
            self.assertEqual(error.exception.status_code, 404)
        self.assertEqual(path("f2_ee4", "f2_ee4")["horizontal_meters"], 0)
        self.assertGreater(path("f1_ee1", "f1_ee4", True)["horizontal_meters"], 0)

    def test_integer_ids_and_doorway_distance_match_flutter(self):
        ids = {p["id"]: p["number"] for p in locations()["locations"]}
        route = path(ids["gf_lab_02"], ids["gf_office_09"])
        self.assertAlmostEqual(route["horizontal_meters"], 166.6, places=1)
        self.assertAlmostEqual(route["route"][0]["x"], 1006.67, places=2)
        self.assertAlmostEqual(route["route"][-1]["y"], 1562.1, places=2)
