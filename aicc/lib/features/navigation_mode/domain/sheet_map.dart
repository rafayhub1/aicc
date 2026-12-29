import 'dart:collection';
import 'dart:convert';
import 'dart:math' as math;

import 'package:flutter/services.dart';

import '../data/sheet_draft_store.dart';

class SheetPoint {
  const SheetPoint(this.x, this.y);

  final double x;
  final double y;
}

class SheetNode {
  const SheetNode({
    required this.id,
    required this.name,
    required this.kind,
    required this.zone,
    required this.x,
    required this.y,
    this.size,
  });

  final String id;
  final String name;
  final String kind;
  final String zone;
  final double x;
  final double y;
  final String? size;
}

class SheetEdge {
  const SheetEdge({
    required this.a,
    required this.b,
    required this.length,
    required this.points,
    this.stairs = false,
  });

  final String a;
  final String b;
  final double length;
  final List<SheetPoint> points;
  final bool stairs;
}

class SheetEntry {
  const SheetEntry({
    required this.id,
    required this.room,
    required this.x,
    required this.y,
  });

  final String id;
  final String room;
  final double x;
  final double y;
}

class SheetLink {
  const SheetLink({required this.vertex, required this.length});

  final String vertex;
  final double length;
}

class SheetRoute {
  const SheetRoute({required this.length, required this.points});

  final double length;
  final List<SheetPoint> points;
}

class _Hop {
  const _Hop(this.to, this.length, this.points, this.stairs);

  final String to;
  final double length;
  final List<SheetPoint> points;
  final bool stairs;
}

class GroundSheet {
  GroundSheet._({
    required this.pageWidth,
    required this.pageHeight,
    required this.nodes,
    required this.edges,
    required this.entries,
    required this._entriesByRoom,
    required this._links,
    required this._graph,
    required this._positions,
  });

  final double pageWidth;
  final double pageHeight;
  final List<SheetNode> nodes;
  final List<SheetEdge> edges;
  final List<SheetEntry> entries;
  final Map<String, List<SheetEntry>> _entriesByRoom;
  final Map<String, SheetLink> _links;
  final Map<String, List<_Hop>> _graph;
  final Map<String, SheetPoint> _positions;

  static const asset = 'assets/navigation/nodes.json';
  static const floorAsset = 'assets/navigation/floor.png';

  static Future<GroundSheet> load() async {
    final saved = await SheetDraftStore.read();
    if (saved != null) {
      try {
        return GroundSheet.parse(saved);
      } catch (_) {}
    }
    final raw = jsonDecode(await rootBundle.loadString(asset));
    if (raw is! Map<String, dynamic>) {
      throw const FormatException('Ground sheet is not an object.');
    }
    return GroundSheet.parse(raw);
  }

  factory GroundSheet.parse(Map<String, dynamic> raw) {
    final space = raw['coordinate_space'];
    if (space is! Map<String, dynamic>) {
      throw const FormatException('Ground sheet has no coordinate space.');
    }
    final page = space['page_size'];
    if (page is! List || page.length < 2) {
      throw const FormatException('Ground sheet page size is missing.');
    }
    final nodes = <SheetNode>[];
    final nodeList = raw['nodes'];
    if (nodeList is! List) {
      throw const FormatException('Ground sheet nodes are missing.');
    }
    for (final item in nodeList) {
      if (item is! Map<String, dynamic>) continue;
      nodes.add(
        SheetNode(
          id: item['id'] as String,
          name: item['name'] as String,
          kind: item['kind'] as String,
          zone: item['zone'] as String,
          x: (item['sheet_x'] as num).toDouble(),
          y: (item['sheet_y'] as num).toDouble(),
          size: item['size'] is String ? item['size'] as String : null,
        ),
      );
    }
    final pathways = raw['pathways'];
    if (pathways is! Map<String, dynamic>) {
      throw const FormatException('Ground sheet pathways are missing.');
    }
    final edges = <SheetEdge>[];
    final graph = <String, List<_Hop>>{};
    final edgeList = pathways['edges'];
    if (edgeList is! List) {
      throw const FormatException('Ground sheet edges are missing.');
    }
    for (final item in edgeList) {
      if (item is! Map<String, dynamic>) continue;
      final points = _points(item['points']);
      final length = (item['length'] as num).toDouble();
      final a = item['a'] as String;
      final b = item['b'] as String;
      final stairs = _stairs(item['stairs'], points, nodes);
      edges.add(
        SheetEdge(a: a, b: b, length: length, points: points, stairs: stairs),
      );
    }
    final positions = <String, SheetPoint>{};
    final vertexList = pathways['vertices'];
    if (vertexList is List) {
      for (final item in vertexList) {
        if (item is! Map<String, dynamic>) continue;
        positions[item['id'] as String] = SheetPoint(
          (item['sheet_x'] as num).toDouble(),
          (item['sheet_y'] as num).toDouble(),
        );
      }
    }
    final links = <String, SheetLink>{};
    final linkList = pathways['links'];
    if (linkList is! List) {
      throw const FormatException('Ground sheet links are missing.');
    }
    for (final item in linkList) {
      if (item is! Map<String, dynamic>) continue;
      links[item['room'] as String] = SheetLink(
        vertex: item['vertex'] as String,
        length: (item['length'] as num).toDouble(),
      );
    }
    final entries = <SheetEntry>[];
    final entriesByRoom = <String, List<SheetEntry>>{};
    final entryList = raw['entries'];
    if (entryList is List) {
      for (final item in entryList) {
        if (item is! Map) continue;
        final id = item['id'];
        final room = item['room'];
        final x = item['sheet_x'];
        final y = item['sheet_y'];
        if (id is! String || room is! String || x is! num || y is! num) {
          continue;
        }
        final entry = SheetEntry(
          id: id,
          room: room,
          x: x.toDouble(),
          y: y.toDouble(),
        );
        entries.add(entry);
        entriesByRoom.putIfAbsent(room, () => []).add(entry);
      }
    }
    // Split each corridor at every projected entrance. Two doors sharing a
    // passage can walk directly between them without visiting an endpoint.
    _splitAtEntrances(edges, entries, graph, positions, links);
    return GroundSheet._(
      pageWidth: (page[0] as num).toDouble(),
      pageHeight: (page[1] as num).toDouble(),
      nodes: nodes,
      edges: edges,
      entries: entries,
      entriesByRoom: entriesByRoom,
      links: links,
      graph: graph,
      positions: positions,
    );
  }

  SheetEntry? entryById(String id) {
    for (final entry in entries) {
      if (entry.id == id) return entry;
    }
    return null;
  }

  SheetNode? nodeById(String id) {
    for (final node in nodes) {
      if (node.id == id) return node;
    }
    return null;
  }

  SheetRoute? shortest(String fromId, String toId, {bool avoidStairs = false}) {
    final from = nodeById(fromId);
    final to = nodeById(toId);
    if (from == null || to == null) return null;
    if (fromId == toId) {
      return SheetRoute(length: 0, points: [SheetPoint(from.x, from.y)]);
    }
    if (avoidStairs &&
        [from.kind, to.kind].any((k) => k == 'stairs' || k == 'fire_escape')) {
      return null;
    }
    final starts = _access(from);
    final goals = _access(to);
    if (starts.isEmpty || goals.isEmpty) return null;

    // Multi-source A*: g includes the walk from the room. The scaled
    // straight-line estimate stays admissible even on rounded CAD edges.
    final cost = <String, double>{};
    final paths = <String, ({String parent, List<SheetPoint> points})>{};
    final queue = SplayTreeSet<({double score, double g, String id})>((a, b) {
      final order = a.score.compareTo(b.score);
      if (order != 0) return order;
      final tie = a.g.compareTo(b.g);
      return tie == 0 ? a.id.compareTo(b.id) : tie;
    });
    void enqueue(String id, double g) {
      if (g >= (cost[id] ?? double.infinity)) return;
      cost[id] = g;
      var h = double.infinity;
      for (final dest in goals.entries) {
        h = math.min(h, _scale * _straightLine(id, dest.key) + dest.value.cost);
      }
      queue.add((score: g + h, g: g, id: id));
    }

    for (final start in starts.entries) {
      enqueue(start.key, start.value.cost);
    }
    var best = double.infinity;
    String? end;
    while (queue.isNotEmpty) {
      final next = queue.first;
      queue.remove(next);
      if (next.score >= best) break;
      if (next.g != cost[next.id]) continue;
      final finish = goals[next.id];
      if (finish != null && next.g + finish.cost < best) {
        best = next.g + finish.cost;
        end = next.id;
      }
      for (final hop in _graph[next.id] ?? const <_Hop>[]) {
        if (avoidStairs && hop.stairs) continue;
        final g = next.g + hop.length;
        if (g >= (cost[hop.to] ?? double.infinity)) continue;
        paths[hop.to] = (parent: next.id, points: hop.points);
        enqueue(hop.to, g);
      }
    }
    if (end == null) return null;
    final parts = <List<SheetPoint>>[];
    var cursor = end;
    while (paths.containsKey(cursor)) {
      final part = paths[cursor]!;
      parts.add(part.points);
      cursor = part.parent;
    }
    final points = <SheetPoint>[starts[cursor]!.point];
    _pushPoint(points, _positions[cursor]!);
    for (final part in parts.reversed) {
      for (final p in part) {
        _pushPoint(points, p);
      }
    }
    _pushPoint(points, goals[end]!.point);
    return SheetRoute(length: (best * 100).round() / 100, points: points);
  }

  late final double _scale = edges.fold<double>(1, (scale, e) {
    final d = _straightLine(e.a, e.b);
    return d > 0 ? math.min(scale, e.length / d) : scale;
  });

  Map<String, ({double cost, SheetPoint point})> _access(SheetNode node) {
    final options = <String, ({double cost, SheetPoint point})>{};
    void add(String key, SheetPoint point) {
      final link = _links[key];
      if (link == null || !_positions.containsKey(link.vertex)) return;
      if ((options[link.vertex]?.cost ?? double.infinity) > link.length) {
        options[link.vertex] = (cost: link.length, point: point);
      }
    }

    final doors = _entriesByRoom[node.id] ?? const <SheetEntry>[];
    if (doors.isEmpty) add(node.id, SheetPoint(node.x, node.y));
    for (final door in doors) {
      add('door:${door.id}', SheetPoint(door.x, door.y));
    }
    return options;
  }

  /// Serialize the same split edges and doorway links used by on-device A*.
  /// The export tool accepts only the bundled map, never a user's draft.
  Map<String, dynamic> exportNetwork() {
    return {
      'width': pageWidth,
      'height': pageHeight,
      'scale': _scale,
      'vertices': {
        for (final e in _positions.entries) e.key: [e.value.x, e.value.y],
      },
      'edges': [
        for (final e in _graph.entries)
          for (final hop in e.value)
            if (e.key.compareTo(hop.to) < 0)
              [
                e.key,
                hop.to,
                hop.length,
                hop.stairs,
                [
                  for (final p in hop.points) [p.x, p.y],
                ],
              ],
      ],
      'places': [
        for (final node in nodes)
          {
            'id': node.id,
            'name': node.name,
            'kind': node.kind,
            'zone': node.zone,
            'x': node.x,
            'y': node.y,
            'access': [
              for (final a in _access(node).entries)
                [a.key, a.value.cost, a.value.point.x, a.value.point.y],
            ],
          },
      ],
    };
  }

  double _straightLine(String fromId, String toId) {
    final from = _positions[fromId];
    final to = _positions[toId];
    if (from == null || to == null) return 0;
    return math.sqrt(math.pow(from.x - to.x, 2) + math.pow(from.y - to.y, 2));
  }
}

void _splitAtEntrances(
  List<SheetEdge> edges,
  List<SheetEntry> doors,
  Map<String, List<_Hop>> graph,
  Map<String, SheetPoint> positions,
  Map<String, SheetLink> links,
) {
  final cuts =
      <
        SheetEdge,
        List<({int segment, double along, SheetPoint point, String key})>
      >{};
  for (final door in doors) {
    SheetEdge? edge;
    var best = double.infinity;
    var segment = 0;
    var join = SheetPoint(door.x, door.y);
    for (final e in edges) {
      for (int i = 1; i < e.points.length; i++) {
        final hit = _closestOnSegment(
          door.x,
          door.y,
          e.points[i - 1],
          e.points[i],
        );
        if (hit.distance < best) {
          edge = e;
          segment = i;
          best = hit.distance;
          join = hit.point;
        }
      }
    }
    if (edge == null) continue;
    final key = 'door:${door.id}';
    final along = _polylineLength([edge.points[segment - 1], join]);
    positions[key] = join;
    links[key] = SheetLink(vertex: key, length: best);
    (cuts[edge] ??= []).add((
      segment: segment,
      along: along,
      point: join,
      key: key,
    ));
  }
  for (final edge in edges) {
    void both(String a, String b, List<SheetPoint> line, double cost) {
      _remember(graph, a, b, cost, line, edge.stairs);
      _remember(graph, b, a, cost, line.reversed.toList(), edge.stairs);
    }

    final splits = cuts[edge];
    if (splits == null) {
      both(edge.a, edge.b, edge.points, edge.length);
      continue;
    }
    splits.sort(
      (a, b) => a.segment != b.segment
          ? a.segment.compareTo(b.segment)
          : a.along.compareTo(b.along),
    );
    var id = edge.a;
    var segment = 1;
    var point = edge.points.first;
    for (final cut in splits) {
      final line = [
        point,
        ...edge.points.sublist(segment, cut.segment),
        cut.point,
      ];
      both(id, cut.key, line, _polylineLength(line));
      id = cut.key;
      segment = cut.segment;
      point = cut.point;
    }
    final line = [point, ...edge.points.sublist(segment)];
    both(id, edge.b, line, _polylineLength(line));
  }
}

({SheetPoint point, double distance}) _closestOnSegment(
  double x,
  double y,
  SheetPoint a,
  SheetPoint b,
) {
  final dx = b.x - a.x;
  final dy = b.y - a.y;
  final length2 = dx * dx + dy * dy;
  final t = length2 < 1e-8
      ? 0.0
      : (((x - a.x) * dx + (y - a.y) * dy) / length2).clamp(0.0, 1.0);
  final point = SheetPoint(a.x + dx * t, a.y + dy * t);
  final offsetX = x - point.x;
  final offsetY = y - point.y;
  return (
    point: point,
    distance: math.sqrt(offsetX * offsetX + offsetY * offsetY),
  );
}

void _pushPoint(List<SheetPoint> line, SheetPoint point) {
  if (line.isNotEmpty) {
    final last = line.last;
    if (last.x == point.x && last.y == point.y) return;
  }
  line.add(point);
}

double _polylineLength(List<SheetPoint> points) {
  var length = 0.0;
  for (var i = 1; i < points.length; i++) {
    final dx = points[i].x - points[i - 1].x;
    final dy = points[i].y - points[i - 1].y;
    length += math.sqrt(dx * dx + dy * dy);
  }
  return length;
}

List<SheetPoint> _points(Object? raw) {
  if (raw is! List) return const [];
  final points = <SheetPoint>[];
  for (final item in raw) {
    if (item is! List || item.length < 2) continue;
    points.add(
      SheetPoint((item[0] as num).toDouble(), (item[1] as num).toDouble()),
    );
  }
  return points;
}

void _remember(
  Map<String, List<_Hop>> graph,
  String from,
  String to,
  double length,
  List<SheetPoint> points,
  bool stairs,
) {
  graph.putIfAbsent(from, () => []).add(_Hop(to, length, points, stairs));
}

bool _stairs(Object? flag, List<SheetPoint> points, List<SheetNode> nodes) {
  if (flag is bool) return flag;
  for (final node in nodes) {
    if (node.kind != 'stairs' && node.kind != 'fire_escape') continue;
    for (final point in points) {
      final dx = point.x - node.x;
      final dy = point.y - node.y;
      if (dx * dx + dy * dy <= 48 * 48) return true;
    }
  }
  return false;
}

Color sheetKindColor(String kind) {
  return switch (kind) {
    'classroom' => const Color(0xFF1D4ED8),
    'toilet' => const Color(0xFF0F766E),
    'canteen' => const Color(0xFFC2410C),
    'kitchen' => const Color(0xFFEA580C),
    'parking' => const Color(0xFF374151),
    'office' => const Color(0xFF7C3AED),
    'gate' => const Color(0xFFB45309),
    'guard_room' => const Color(0xFFA16207),
    'lab' => const Color(0xFF0369A1),
    'store' => const Color(0xFF57534E),
    'hall' => const Color(0xFF4338CA),
    'staff_room' => const Color(0xFF6D28D9),
    'corridor' => const Color(0xFF64748B),
    'lobby' => const Color(0xFF7E22CE),
    'courtyard' => const Color(0xFF15803D),
    'library' => const Color(0xFF1E3A8A),
    'medical' => const Color(0xFFBE123C),
    'stationery' => const Color(0xFF9F1239),
    'room' => const Color(0xFF334155),
    'landmark' => const Color(0xFF0E7490),
    'paved' => const Color(0xFF78716C),
    'playground' => const Color(0xFF166534),
    'stairs' => const Color(0xFF9A3412),
    'deck' => const Color(0xFF115E59),
    'fire_escape' => const Color(0xFFB91C1C),
    _ => const Color(0xFF111827),
  };
}

double sheetBlockHeight(String kind) {
  return switch (kind) {
    'classroom' || 'lab' => 34,
    'office' || 'staff_room' => 30,
    'hall' => 48,
    'lobby' => 58,
    'library' => 42,
    'canteen' => 28,
    'kitchen' => 24,
    'toilet' => 16,
    'stairs' => 14,
    'corridor' => 8,
    'courtyard' => 6,
    'paved' => 4,
    'parking' => 10,
    'gate' => 18,
    'playground' => 8,
    'landmark' => 12,
    'deck' => 10,
    'room' => 20,
    'store' || 'stationery' => 18,
    'medical' => 22,
    'guard_room' => 16,
    'fire_escape' => 20,
    _ => 20,
  };
}

double sheetBlockWidth(String kind) {
  if (kind == 'hall' || kind == 'library') return 34;
  if (kind == 'classroom' || kind == 'lab') return 26;
  return 18;
}
