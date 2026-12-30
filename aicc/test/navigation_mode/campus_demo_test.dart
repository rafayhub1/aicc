import 'package:aicc/core/theme.dart';
import 'package:aicc/features/navigation_mode/domain/campus_atlas.dart';
import 'package:aicc/features/navigation_mode/domain/sheet_map.dart';
import 'package:aicc/features/navigation_mode/domain/walk_directions.dart';
import 'package:aicc/features/navigation_mode/presentation/navigation_mode_screen.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  SharedPreferences.setMockInitialValues({});

  test(
    'bundled Gate 3 path matches the HTML planner including stair landings',
    () async {
      final atlas = CampusAtlas(await GroundSheet.load());
      final route = atlas.route('gf_gate_02', 'f2_computer')!;
      final steps = campusDirections(route);
      expect(route.length * metersPerSheetPoint, closeTo(145.6, .1));
      expect(steps.map((s) => s.action), [
        'Continue',
        'Turn right',
        'Turn left',
        'Turn left',
        'Turn right',
        'Take East wing stairs up to First floor',
        'Take East wing stairs up to Second floor',
        'Continue',
        'Turn right',
        'Turn left',
        'Arrive at Senior computer lab',
      ]);
      expect(steps.map((s) => s.level), [0, 0, 0, 0, 0, 0, 1, 2, 2, 2, 2]);
      expect(steps.map((s) => s.meters), [
        11,
        16,
        3,
        20,
        2,
        null,
        null,
        67,
        20,
        2,
        null,
      ]);
      for (final step in steps) {
        expect(route.at(step.level)!.path.points, contains(step.point));
      }
      final reverse = campusDirections(
        atlas.route('f2_computer', 'gf_gate_02')!,
      );
      expect(
        reverse
            .where((s) => s.maneuver == WalkManeuver.stairs)
            .map((s) => s.level),
        [2, 1],
      );
      expect(reverse.last.action, 'Arrive at Gate 3');
      expect(atlas.route('gf_gate_02', 'f2_computer', stepFree: true), isNull);
    },
  );

  testWidgets(
    'native campus map follows the demo, switches levels and resets',
    (tester) async {
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = const Size(360, 720);
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      await tester.pumpWidget(
        MaterialApp(
          theme: buildLightTheme(),
          home: const NavigationModeScreen(),
        ),
      );
      for (var i = 0; i < 30; i++) {
        await tester.runAsync(
          () => Future<void>.delayed(const Duration(milliseconds: 140)),
        );
        await tester.pump();
        if (find.byKey(const Key('nav-map')).evaluate().isNotEmpty) break;
      }
      Future<void> tap(Finder target) async {
        await tester.ensureVisible(target);
        await tester.pumpAndSettle();
        await tester.tap(target);
        await tester.pumpAndSettle();
      }

      await tap(find.byKey(const Key('nav-preview')));
      expect(find.text('Step 1 of 11 · Ground'), findsOneWidget);
      await tap(find.byTooltip('Fit floor'));
      await tap(find.byKey(const Key('map-recenter')));
      await tap(find.byKey(const Key('nav-directions')));
      await tap(find.byKey(const Key('direction-1')));
      expect(find.text('Step 2 of 11 · Ground'), findsOneWidget);
      await tap(find.byKey(const Key('next-floor')));
      expect(find.text('Step 7 of 11 · First'), findsOneWidget);
      await tap(find.byTooltip('Next step'));
      expect(find.text('Step 8 of 11 · Second'), findsOneWidget);
      await tap(find.byTooltip('Previous step'));
      expect(find.text('Step 7 of 11 · First'), findsOneWidget);
      await tap(find.byKey(const Key('map-access')));
      expect(find.textContaining('No verified step-free'), findsOneWidget);
      await tap(find.byKey(const Key('map-access')));
      expect(find.text('Step 1 of 11 · Ground'), findsOneWidget);
      await tap(find.byKey(const Key('next-floor')));
      // At the intermediate landing, fitting a single point centers the
      // stair marker in the usable map area, left of the control rail.
      final map = find.byKey(const Key('nav-map'));
      await tester.tapAt(tester.getCenter(map) - const Offset(24, 0));
      await tester.pumpAndSettle();
      expect(find.text('Gate 3'), findsOneWidget);
      expect(find.textContaining('Senior computer lab'), findsNothing);
      expect(find.byKey(const Key('nav-step')), findsOneWidget);
      tester.view.physicalSize = const Size(760, 360);
      await tester.pumpAndSettle();
      expect(tester.getSize(map).width, greaterThan(380));
      await tap(find.text('Clear'));
      expect(find.byKey(const Key('nav-step')), findsNothing);
      expect(find.byKey(const Key('nav-preview')), findsOneWidget);
    },
  );
}
