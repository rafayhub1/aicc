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
  static const stairs = ['01', '02', '04', '05', '08', '09', '10', '11', '12'];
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
      final legs = <FloorLeg>[first];
      // A transition is an edge between adjacent landings. Never skip a
      // missing floor, even if the upper and lower stair IDs match.
      final delta = (end - start).sign;
      for (var f = start + delta; f != end; f += delta) {
        final id = stairId(f, core);
        final landing = walk(f, id, id);
        if (landing != null) legs.add(landing);
      }
      if (legs.length != (end - start).abs()) continue;
      legs.add(last);
      final candidate = CampusRoute(legs);
      if (best == null || candidate.length < best.length) best = candidate;
    }
    return best;
  }
}

/// The first and second sheets use the same local frame after registering
/// the block corners. Distances are in sheet points, not GPS coordinates.
GroundSheet upperSheet(int level) {
  if (level != 1 && level != 2) throw ArgumentError.value(level);
  final nodes = <Map<String, dynamic>>[];
  final edges = <Map<String, dynamic>>[];
  final links = <Map<String, dynamic>>[];
  final vertices = <String, SheetPoint>{};
  SheetPoint local(num x, num y) =>
      SheetPoint((x - 105) / 1.05, (y - 340) / 1.05);
  void point(String key, num x, num y) {
    assert(!vertices.containsKey(key));
    vertices[key] = local(x, y);
  }

  void corridor(String sequence) {
    final ids = sequence.split(' ');
    for (var i = 1; i < ids.length; i++) {
      final a = ids[i - 1], b = ids[i];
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

  // Place the selectable endpoint at its entrance. Junctions remain distinct
  // so the path never cuts through one room on the way to another.
  void place(
    String at,
    String name,
    String zone,
    String kind, {
    String? id,
    (num, num)? door,
  }) {
    final v = vertices[at]!, p = door == null ? v : local(door.$1, door.$2);
    final key = 'f${level}_${id ?? at}';
    nodes.add({
      'id': key,
      'name': '$name · L$level',
      'zone': zone,
      'kind': kind,
      'sheet_x': p.x,
      'sheet_y': p.y,
    });
    links.add({
      'room': key,
      'vertex': at,
      'length': math.sqrt(math.pow(v.x - p.x, 2) + math.pow(v.y - p.y, 2)),
    });
  }

  void stairs(String core, String at, String name) => place(
    at,
    '$name stairs',
    name.toLowerCase().replaceAll(' ', '_'),
    'stairs',
    id: 'stairs_$core',
  );

  point('d', 525, 452);
  point('turn', 546, 459);
  point('inside', 515, 509);
  point('corner', 495, 546);
  point('chem', 475, 616);
  point('elbow', 517, 559);
  point('art', 594, 594);
  point('south', 653, 628);
  point('bend', 640, 650);
  point('junction', 637, 674);
  point('c', 731, 565);
  point('north', 1094, 775);
  point('courtyard', 875, 811);
  point('east', 1014, 893);
  point('cEnd', 1054, 844);
  point('hall', 1001, 925);
  point('staff', 707, 713);
  point('cWash', 675, 696);
  point('cWashEast', 1072, 810);
  for (int i = 1; i <= 5; i++) {
    point('cn$i', 785 + 62 * (i - 1), 596 + 36 * (i - 1));
    if (i <= 4) point('cs$i', 736 + 63 * (i - 1), 730 + 36 * (i - 1));
  }
  corridor('chem corner inside turn d');
  corridor('corner elbow art south bend junction');
  corridor('turn c cn1 cn2 cn3 cn4 cn5 north cWashEast cEnd east hall');
  corridor('junction cWash staff cs1 cs2 cs3 courtyard cs4 east');
  point('westTurn', 840, 875);
  point('westB', 840, 925);
  point('b', 955, 925);
  point('westRoom', 880, 925);
  point('eastRoom', 915, 925);
  point('eastB', 992, 960);
  corridor('courtyard westTurn westB westRoom eastRoom b hall eastB');
  stairs('01', 'd', 'Block D');
  stairs('02', 'c', 'Block C');
  stairs('04', 'east', 'East wing');
  stairs('05', 'b', 'Block B');
  place('chem', 'Chemistry lab', 'block_d', 'lab', door: (461, 608));
  place(
    'art',
    level == 1 ? 'Art room' : 'Physics lab',
    'block_d',
    level == 1 ? 'room' : 'lab',
    door: (601, 580),
  );
  place('inside', 'Block D washrooms', 'block_d', 'toilet', door: (489, 504));
  place(
    'staff',
    'Block C staff room',
    'block_c',
    'staff_room',
    door: (713, 704),
  );
  place(
    'cWash',
    'Block C west washrooms',
    'block_c',
    'toilet',
    door: (686, 675),
  );
  place(
    'cWashEast',
    'Block C east washrooms',
    'block_c',
    'toilet',
    door: (1056, 805),
  );
  place(
    'westRoom',
    'Block B north room 1',
    'block_b',
    'room',
    door: (880, 937),
  );
  place(
    'eastRoom',
    'Block B north room 2',
    'block_b',
    'room',
    door: (915, 937),
  );
  place('westTurn', 'Courtyard passage', 'block_b', 'corridor');
  for (int i = 1; i <= 5; i++) {
    place(
      'cn$i',
      'Classroom C north $i',
      'block_c',
      'classroom',
      door: (777 + 62 * (i - 1), 610 + 36 * (i - 1)),
    );
    if (i <= 4) {
      place(
        'cs$i',
        'Classroom C south $i',
        'block_c',
        'classroom',
        door: (744 + 63 * (i - 1), 718 + 36 * (i - 1)),
      );
    }
    final y = [0, 979, 1049, 1122, 1194, 1267][i];
    point('bw$i', 840, y);
    point('be$i', 992, y);
    place(
      'bw$i',
      'Classroom B west $i',
      'block_b',
      'classroom',
      door: (852, y),
    );
    place(
      'be$i',
      'Classroom B east $i',
      'block_b',
      'classroom',
      door: (980, y),
    );
  }

  // The deck connects to the east wing through a short angled passage.
  point('deck', 1045, 910);
  point('eastLab', 1117, 951);
  point('deckEnd', 1150, 972);
  point('passage', 1176, 985);
  point('annexNorth', 1247, 985);
  point('annex', 1288, 985);
  point('annexSouth', 1288, 1353);
  corridor('hall deck eastLab deckEnd passage annexNorth annex');
  place('deck', level == 1 ? 'East veranda' : 'East deck', 'east_wing', 'deck');
  place(
    'eastLab',
    level == 1 ? 'East wing lab' : 'Examination hall',
    'east_wing',
    level == 1 ? 'lab' : 'hall',
    door: (1129, 939),
  );
  stairs('11', 'annexNorth', 'East wing north');
  stairs('12', 'annexSouth', 'East wing south');
  place(
    'annex',
    'East wing washrooms',
    'east_wing',
    'toilet',
    door: (1293, 971),
  );
  for (int i = 1; i <= 4; i++) {
    final y = 1068 + (i - 1) * 84;
    point('ec$i', 1288, y);
    place(
      'ec$i',
      'East wing west $i',
      'east_wing',
      'classroom',
      id: 'ew$i',
      door: (1276, y),
    );
    place(
      'ec$i',
      'East wing east $i',
      'east_wing',
      'classroom',
      id: 'ee$i',
      door: (1300, y),
    );
  }
  corridor('annex ec1 ec2 ec3 ec4 annexSouth');
  point('a1', 840, 1351);
  point('bottom', 840, 1395);
  point('eastCorner', 992, 1395);
  point('computer', 830, 1395);
  point('a2', 668, 1395);
  point('aWest', 542, 1395);
  point('toilet', 923, 1395);
  point('lib', 414, 1364);
  point('books', 414, 1397);
  point('labOffice', 697, 1395);
  point('reading', 273, 1267);
  point('hallEast', 339, 1306);
  point('libraryStair', 195, 1242);
  corridor('westB bw1 bw2 bw3 bw4 bw5 a1 bottom');
  corridor('eastB be1 be2 be3 be4 be5 eastCorner toilet bottom');
  for (int i = 1; i <= 6; i++) {
    final x = [0, 510, 551, 594, 625, 685, 711][i];
    point('office$i', x, 1395);
    place(
      'office$i',
      'Block A office $i',
      'block_a',
      'office',
      door: (x, 1382),
    );
  }
  corridor(
    'bottom computer office6 labOffice office5 a2 office4 office3 office2 aWest office1 lib books',
  );
  for (int i = 1; i <= 8; i++) {
    final x = 215 + 27 * (i - 1), y = 1234 + 15.6 * (i - 1);
    point('libraryOffice$i', x, y);
    place(
      'libraryOffice$i',
      'Library office $i',
      'library',
      'office',
      door: (x + 10, y - 17),
    );
  }
  corridor(
    'libraryStair libraryOffice1 libraryOffice2 libraryOffice3 reading libraryOffice4 libraryOffice5 hallEast libraryOffice6 libraryOffice7 libraryOffice8 lib',
  );
  stairs('08', 'a1', 'Block A east');
  stairs('09', 'a2', 'Block A west');
  stairs('10', 'libraryStair', 'Library');
  place('toilet', 'Block B washrooms', 'block_b', 'toilet', door: (923, 1381));
  place('books', 'Books area', 'library', 'library', door: (414, 1407));
  place('reading', 'Library hall 1', 'library', 'hall', door: (265, 1281));
  place('hallEast', 'Library hall 2', 'library', 'hall', door: (334, 1321));
  place('lib', 'Library wing', 'library', 'library');
  place('aWest', 'Sitting area', 'block_a', 'room', door: (542, 1407));
  place(
    'labOffice',
    'Computer lab entrance west',
    'block_a',
    'lab',
    door: (697, 1407),
  );
  place(
    'computer',
    level == 1 ? 'Junior computer lab' : 'Senior computer lab',
    'block_a',
    'lab',
    door: (830, 1407),
  );
  return GroundSheet.parse({
    'coordinate_space': {
      'page_size': [1280, 1170],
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
