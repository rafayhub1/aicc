import 'dart:math' as math;

import 'sheet_map.dart';

const levelNames = ['Ground', 'First', 'Second'];

class FloorLeg {
  const FloorLeg(this.level, this.from, this.to, this.path);
  final int level;
  final SheetNode from;
  final SheetNode to;
  final SheetRoute path;
}

class CampusRoute {
  CampusRoute(this.legs);
  final List<FloorLeg> legs;
  double get length => legs.fold<double>(0, (s, leg) => s + leg.path.length);
  FloorLeg? at(int level) {
    for (final leg in legs) {
      if (leg.level == level) return leg;
    }
    return null;
  }
}

/// A floor change follows one continuous stairwell. We never infer an elevator
/// or invent a link to a different block. Horizontal legs use the sheet A*.
class CampusAtlas {
  CampusAtlas(GroundSheet ground)
    : floors = [ground, upperSheet(1), upperSheet(2)];
  final List<GroundSheet> floors;
  late final nodes = [for (final floor in floors) ...floor.nodes];
  late final Map<String, int> levels = {
    for (int i = 0; i < floors.length; i++)
      for (final n in floors[i].nodes) n.id: i,
  };

  SheetNode? find(String? id) {
    final i = levels[id];
    return i == null ? null : floors[i].nodeById(id!);
  }

  // Aligned stair cores on sheets 4, 5 and 6. Unconfirmed cores are excluded.
  static const stairs = ['01', '02', '04', '05', '08', '09'];
  String stairId(int floor, String core) =>
      floor == 0 ? 'gf_stairs_$core' : 'f${floor}_stairs_$core';

  CampusRoute? route(String origin, String target, {bool stepFree = false}) {
    final start = levels[origin], end = levels[target];
    if (start == null || end == null) return null;
    FloorLeg? walk(int floor, String a, String b) {
      final path = floors[floor].shortest(a, b, avoidStairs: stepFree);
      if (path == null) return null;
      return FloorLeg(floor, find(a)!, find(b)!, path);
    }

    if (start == end) {
      final leg = walk(start, origin, target);
      return leg == null ? null : CampusRoute([leg]);
    }
    if (stepFree) return null;
    CampusRoute? best;
    for (final core in stairs) {
      final first = walk(start, origin, stairId(start, core));
      if (first == null) continue;
      final last = walk(end, stairId(end, core), target);
      if (last == null) continue;
      final candidate = CampusRoute([first, last]);
      if (best == null || candidate.length < best.length) best = candidate;
    }
    return best;
  }
}

/// Schematic centre lines traced from the first and second floor plans
/// (sheets 5 and 6). Coordinates use a common cropped view at 1.05 px/pt.
/// Room names without a number are deliberately not assigned official numbers.
GroundSheet upperSheet(int level) {
  assert(level == 1 || level == 2);
  final nodes = <Map<String, dynamic>>[];
  final links = <Map<String, dynamic>>[];
  final edges = <Map<String, dynamic>>[];
  final vertices = <String, SheetPoint>{};
  void point(String id, num x, num y) {
    vertices[id] = SheetPoint((x - 105) / 1.05, (y - 340) / 1.05);
  }

  void corridor(String sequence) {
    final route = sequence.split(' ');
    for (var i = 1; i < route.length; i++) {
      final a = route[i - 1], b = route[i];
      final u = vertices[a]!, v = vertices[b]!;
      edges.add({
        'a': a,
        'b': b,
        'stairs': false,
        'length': math.sqrt(math.pow(u.x - v.x, 2) + math.pow(u.y - v.y, 2)),
        'points': [
          [u.x, u.y],
          [v.x, v.y],
        ],
      });
    }
  }

  void place(
    String vertex,
    String name,
    String zone,
    String kind, {
    String? id,
  }) {
    final p = vertices[vertex]!;
    final key = 'f${level}_${id ?? vertex}';
    nodes.add({
      'id': key,
      'kind': kind,
      'zone': zone,
      'name': '$name · L$level',
      'sheet_x': p.x,
      'sheet_y': p.y,
    });
    links.add({'room': key, 'vertex': vertex, 'length': 0});
  }

  void stairs(String core, String at, String block) => place(
    at,
    '$block stairs',
    block.toLowerCase().replaceAll(' ', '_'),
    'stairs',
    id: 'stairs_$core',
  );

  // West laboratories and the two sides of Block C.
  point('d', 524, 448);
  point('turn', 546, 459);
  point('inside', 524, 497);
  point('corner', 506, 531);
  point('chem', 461, 606);
  point('art', 601, 582);
  point('south', 654, 613);
  point('bend', 640, 645);
  point('junction', 637, 674);
  point('c', 731, 565);
  point('north', 1104, 782);
  point('courtyard', 883, 812);
  point('east', 1014, 893);
  point('cEnd', 1060, 861);
  point('hall', 1001, 925);
  point('staff', 707, 713);
  for (int i = 1; i <= 5; i++) {
    point('cn$i', 810 + 62 * (i - 1), 610 + 36 * (i - 1));
    if (i <= 4) point('cs$i', 742 + 64 * (i - 1), 730 + 37 * (i - 1));
  }
  corridor('chem corner inside turn d');
  corridor('corner art south bend junction');
  corridor('turn c cn1 cn2 cn3 cn4 cn5 north cEnd east hall');
  corridor('junction staff cs1 cs2 cs3 courtyard cs4 east');
  point('westTurn', 840, 873);
  point('westB', 840, 925);
  point('b', 958, 925);
  point('westRoom', 880, 925);
  point('eastB', 992, 960);
  corridor('courtyard westTurn westB westRoom b hall eastB');
  stairs('01', 'd', 'Block D');
  stairs('02', 'c', 'Block C');
  stairs('04', 'east', 'East wing');
  stairs('05', 'b', 'Block B');
  place('chem', 'Chemistry lab', 'block_d', 'lab');
  place(
    'art',
    level == 1 ? 'Art room' : 'Physics lab',
    'block_d',
    level == 1 ? 'room' : 'lab',
  );
  place('inside', 'Lab incharge', 'block_d', 'office');
  place('staff', 'Staff room', 'block_c', 'staff_room');
  place('westRoom', 'Small rooms', 'block_b', 'room');
  place('westTurn', 'Courtyard passage', 'block_b', 'corridor');
  for (int i = 1; i <= 5; i++) {
    place('cn$i', 'Classroom C north $i', 'block_c', 'classroom');
    if (i <= 4) place('cs$i', 'Classroom C south $i', 'block_c', 'classroom');
    final y = [0, 1036, 1048, 1182, 1193, 1259][i];
    point('bw$i', 840, y);
    point('be$i', 992, y);
    place('bw$i', 'Classroom B west $i', 'block_b', 'classroom');
    place('be$i', 'Classroom B east $i', 'block_b', 'classroom');
  }
  point('a1', 840, 1351);
  point('bottom', 840, 1395);
  point('eastCorner', 992, 1395);
  point('computer', 782, 1395);
  point('a2', 668, 1395);
  point('aWest', 490, 1395);
  point('toilet', 923, 1395);
  point('lib', 398, 1348);
  point('books', 340, 1310);
  point('reading', 282, 1278);
  point('libraryStair', 205, 1230);
  corridor('westB bw1 bw2 bw3 bw4 bw5 a1 bottom');
  corridor('eastB be1 be2 be3 be4 be5 eastCorner toilet bottom');
  corridor('bottom computer a2 aWest lib books reading libraryStair');
  stairs('08', 'a1', 'Block A east');
  stairs('09', 'a2', 'Block A west');
  place('toilet', 'Washrooms', 'block_b', 'toilet');
  place('books', 'Library wing', 'library', 'library');
  place('reading', 'Hall entrance', 'library', 'hall');
  place('lib', 'Books area', 'block_a', 'library');
  place('aWest', 'Sitting area', 'block_a', 'room');
  place(
    'computer',
    level == 1 ? 'Junior computer lab' : 'Senior computer lab',
    'block_a',
    'lab',
  );
  return GroundSheet.parse({
    'coordinate_space': {
      'page_size': [1030, 1140],
    },
    'nodes': nodes,
    'pathways': {
      'vertices': [
        for (final v in vertices.entries)
          {'id': v.key, 'sheet_x': v.value.x, 'sheet_y': v.value.y},
      ],
      'links': links,
      'edges': edges,
    },
  });
}
