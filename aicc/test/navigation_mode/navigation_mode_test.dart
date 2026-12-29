import 'package:aicc/features/navigation_mode/domain/campus_atlas.dart';
import 'package:aicc/core/theme.dart';
import 'package:aicc/features/navigation_mode/domain/sheet_map.dart';
import 'package:aicc/features/navigation_mode/presentation/navigation_mode_screen.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  SharedPreferences.setMockInitialValues({});

  test('chemistry lab to the principal room follows the pathway', () async {
    final sheet = await GroundSheet.load();
    final route = sheet.shortest('gf_lab_02', 'gf_office_09');
    expect(route, isNotNull);
    // The old 170 m path started behind the building. Verify the
    // actual chemistry door and the principal office entrance.
    expect(route!.length, closeTo(1190.04, .01));
    expect(route.points.first.x, closeTo(1006.67, 0.01));
    expect(route.points.last.y, closeTo(1562.10, 0.01));
  });

  test(
    'every mapped stop is reachable and stairs align across levels',
    () async {
      final atlas = CampusAtlas(await GroundSheet.load());
      expect(atlas.levels.length, atlas.nodes.length);
      for (final node in atlas.nodes) {
        if (node.id == 'gf_gate_02') continue;
        final route = atlas.route('gf_gate_02', node.id);
        expect(route, isNotNull, reason: node.id);
        if (atlas.levels[node.id] != 0) {
          expect(route!.legs.map((leg) => leg.level), [
            0,
            1,
            if (atlas.levels[node.id] == 2) 2,
          ]);
          if (route.legs.length == 3) {
            expect(route.legs[1].from.id, route.legs[1].to.id);
            expect(route.legs[1].path.length, 0);
          }
          expect(
            route.legs.first.to.id.split('_').last,
            route.legs.last.from.id.split('_').last,
          );
        }
      }
      expect(atlas.route('f1_computer', 'f2_computer', stepFree: true), isNull);
      expect(
        atlas.route('f2_computer', 'gf_gate_02')!.length,
        closeTo(atlas.route('gf_gate_02', 'f2_computer')!.length, .01),
      );
    },
  );

  test(
    'Block B follows the east passage and crosses only at the ends',
    () async {
      final ground = await GroundSheet.load();
      final east = ground.shortest('gf_classroom_10', 'gf_classroom_19')!;
      expect(east.points.every((p) => p.x > 1490), isTrue);
      expect(east.length, lessThan(320));
      final across = ground.shortest('gf_classroom_14', 'gf_classroom_15')!;
      expect(across.points.any((p) => p.y < 1100 || p.y > 1500), isTrue);
      expect(across.length, greaterThan(450));
    },
  );

  testWidgets('phone opens a lab, routes from Gate 3 and reverses floors', (
    tester,
  ) async {
    tester.view.devicePixelRatio = 1;
    tester.view.physicalSize = const Size(360, 720);
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    await tester.pumpWidget(
      MaterialApp(
        theme: buildLightTheme(),
        home: const NavigationModeScreen(destinationId: 'f2_computer'),
      ),
    );
    for (var i = 0; i < 16; i++) {
      await tester.runAsync(
        () => Future<void>.delayed(const Duration(milliseconds: 180)),
      );
      await tester.pump();
      if (find.byKey(const Key('nav-map')).evaluate().isNotEmpty) break;
    }
    expect(find.textContaining('Senior computer lab'), findsWidgets);
    await tester.tap(find.byKey(const Key('nav-from')));
    await tester.pumpAndSettle();
    await tester.enterText(find.byKey(const Key('nav-place-search')), 'Gate 3');
    await tester.pump();
    await tester.tap(find.byKey(const ValueKey('place-gf_gate_02')));
    await tester.pumpAndSettle();
    expect(find.textContaining('Via '), findsOneWidget);
    await tester.tap(find.byKey(const Key('next-floor')));
    await tester.pumpAndSettle();
    expect(find.textContaining('Stay on stairs'), findsOneWidget);
    await tester.tap(find.byKey(const Key('next-floor')));
    await tester.pumpAndSettle();
    expect(find.textContaining('Destination floor'), findsOneWidget);
    await tester.tap(find.byTooltip('Reverse route'));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('nav-directions')), findsOneWidget);
    await tester.tap(find.byKey(const Key('nav-directions')));
    await tester.pumpAndSettle();
    await tester.scrollUntilVisible(
      find.textContaining('stairs down').first,
      140,
      scrollable: find
          .descendant(
            of: find.byType(ListView),
            matching: find.byType(Scrollable),
          )
          .last,
    );
    expect(find.textContaining('stairs down'), findsWidgets);
  });

  testWidgets('Navigation Mode switches between 2D and 2.5D', (tester) async {
    await tester.pumpWidget(
      MaterialApp(theme: buildLightTheme(), home: const NavigationModeScreen()),
    );
    await tester.pump();
    await tester.pump(const Duration(seconds: 1));
    expect(find.text('Navigation Mode'), findsOneWidget);
    expect(
      find.text('Choose where you are and where you want to go.'),
      findsOneWidget,
    );
    expect(find.text('2D'), findsOneWidget);
    expect(find.text('2.5D'), findsOneWidget);
    expect(find.byKey(const Key('nav-tilt')), findsNothing);

    await tester.tap(find.text('2.5D'));
    await tester.pump();
    expect(find.byKey(const Key('nav-tilt')), findsOneWidget);
    expect(find.byKey(const Key('nav-turn')), findsOneWidget);

    await tester.tap(find.text('3D'));
    await tester.pump();
    expect(find.text('3D'), findsOneWidget);
    expect(find.byKey(const Key('nav-tilt')), findsOneWidget);
    expect(find.byKey(const Key('nav-turn')), findsOneWidget);

    await tester.tap(find.text('2D'));
    await tester.pump();
    expect(find.byKey(const Key('nav-tilt')), findsNothing);
  });

  testWidgets('a finger drag orbits the 3D map', (tester) async {
    await tester.pumpWidget(
      MaterialApp(theme: buildLightTheme(), home: const NavigationModeScreen()),
    );
    for (var attempt = 0; attempt < 8; attempt++) {
      await tester.runAsync(
        () => Future<void>.delayed(const Duration(milliseconds: 250)),
      );
      await tester.pump();
      if (find.byKey(const Key('nav-map')).evaluate().isNotEmpty) break;
    }
    expect(find.byKey(const Key('nav-map')), findsOneWidget);

    await tester.tap(find.text('3D'));
    await tester.pump();
    final beforeTurn = tester
        .widget<Slider>(find.byKey(const Key('nav-turn')))
        .value;
    final beforeTilt = tester
        .widget<Slider>(find.byKey(const Key('nav-tilt')))
        .value;

    await tester.drag(find.byKey(const Key('nav-map')), const Offset(140, -40));
    await tester.pump();

    final turn = tester.widget<Slider>(find.byKey(const Key('nav-turn'))).value;
    final tilt = tester.widget<Slider>(find.byKey(const Key('nav-tilt'))).value;
    expect((turn - beforeTurn).abs(), greaterThan(8));
    expect((tilt - beforeTilt).abs(), greaterThan(4));
  });

  testWidgets('search picks a current location and a destination', (
    tester,
  ) async {
    await tester.pumpWidget(
      MaterialApp(theme: buildLightTheme(), home: const NavigationModeScreen()),
    );
    await tester.runAsync(
      () => Future<void>.delayed(const Duration(milliseconds: 200)),
    );
    await tester.pump();
    await tester.pump(const Duration(seconds: 1));

    await tester.tap(find.byKey(const Key('nav-from')));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 400));
    expect(find.text('Search places'), findsOneWidget);
    expect(find.byType(TextField), findsOneWidget);
    await tester.enterText(find.byKey(const Key('nav-place-search')), 'chem');
    await tester.pump();
    expect(find.text('Chemistry lab'), findsOneWidget);
    await tester.tap(find.byKey(const ValueKey('place-gf_lab_02')));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 400));

    await tester.tap(find.byKey(const Key('nav-to')));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 400));
    await tester.enterText(
      find.byKey(const Key('nav-place-search')),
      'principal',
    );
    await tester.pump();
    await tester.tap(find.byKey(const ValueKey('place-gf_office_09')));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 400));

    expect(find.text('Shortest path · about 165 meters'), findsOneWidget);
  });
}
