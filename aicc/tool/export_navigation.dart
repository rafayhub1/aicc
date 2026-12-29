import 'dart:convert';
import 'dart:io';

import 'package:aicc/features/navigation_mode/domain/campus_atlas.dart';
import 'package:aicc/features/navigation_mode/domain/sheet_map.dart';
import 'package:flutter_test/flutter_test.dart';

/// Run from aicc with flutter test tool/export_navigation.dart
void main() {
  test('build the read-only navigation graph for the web service', () {
    final ground = GroundSheet.parse(
      jsonDecode(File(GroundSheet.asset).readAsStringSync())
          as Map<String, dynamic>,
    );
    final atlas = CampusAtlas(ground);
    final network = {
      'stairs': CampusAtlas.stairs,
      'floors': [for (final floor in atlas.floors) floor.exportNetwork()],
    };
    for (final node in atlas.nodes) {
      expect(atlas.route('gf_gate_02', node.id), isNotNull, reason: node.id);
    }
    final data = jsonEncode(network);
    File('../aicc-data-service/data/navigation.json')
        .writeAsStringSync('$data\n');
    print(atlas.floors.map((floor) => floor.nodes.length).toList());
  });
}
