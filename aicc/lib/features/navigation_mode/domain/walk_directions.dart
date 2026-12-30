import 'dart:math' as math;

import 'campus_atlas.dart';
import 'sheet_map.dart';

enum WalkManeuver { straight, left, right, turnAround, stairs, arrive }

/// Each instruction points to a position in exactly one floor's coordinates.
class WalkStep {
  const WalkStep(
    this.level,
    this.point,
    this.maneuver,
    this.action,
    this.detail, {
    this.meters,
  });

  final int level;
  final SheetPoint point;
  final WalkManeuver maneuver;
  final String action;
  final String detail;
  final int? meters;

  String get instruction =>
      meters == null ? action : '$action · about $meters m';

  String get speech => detail.isEmpty ? action : '$action. $detail';
}

String voiceScript(List<WalkStep> steps) =>
    [for (var i = 0; i < steps.length; i++) 'Step ${i + 1}. ${steps[i].speech}']
        .join(' ');

/// Adjacent 21-by-24-foot classrooms sit about 50 sheet points apart.
const double metersPerSheetPoint = 0.14;

String walkDistance(double points) {
  final meters = points * metersPerSheetPoint;
  if (meters < 6) return 'a few steps';
  final rounded = meters >= 20 ? (meters / 5).round() * 5 : meters.round();
  final unit = rounded == 1 ? 'meter' : 'meters';
  return 'about $rounded $unit';
}

/// Mirror the web planner's headings and thresholds. Keep the original
/// polyline for drawing, even when skipping small bends for announcements.
List<WalkStep> campusDirections(CampusRoute route) {
  final steps = <WalkStep>[];
  for (var i = 0; i < route.legs.length; i++) {
    final leg = route.legs[i];
    final points = leg.path.points;
    final level = leg.level;
    var anchor = points.first;
    var last = anchor;
    double? previous;
    var distance = 0.0;
    var maneuver = WalkManeuver.straight;
    var action = 'Continue';
    void finish() {
      if (distance == 0) return;
      final meters = math.max(1, (distance * metersPerSheetPoint).round());
      steps.add(
        WalkStep(
          level,
          anchor,
          maneuver,
          action,
          'Walk about $meters m.',
          meters: meters,
        ),
      );
    }

    for (var j = 1; j < points.length; j++) {
      final p = points[j];
      final dx = p.x - last.x, dy = p.y - last.y;
      final length = math.sqrt(dx * dx + dy * dy);
      if (length == 0 || (length < 24 && j < points.length - 1)) continue;
      final heading = math.atan2(dy, dx);
      if (previous != null) {
        final turn = ((heading - previous) * 180 / math.pi + 180) % 360 - 180;
        if (turn.abs() >= 35) {
          finish();
          distance = 0;
          anchor = last;
          (maneuver, action) = turn.abs() > 155
              ? (WalkManeuver.turnAround, 'Turn around')
              : turn > 0
              ? (WalkManeuver.right, 'Turn right')
              : (WalkManeuver.left, 'Turn left');
        }
      }
      distance += length;
      previous = heading;
      last = p;
    }
    finish();

    if (i + 1 < route.legs.length) {
      final next = route.legs[i + 1].level;
      final direction = next > level ? 'up' : 'down';
      final name = leg.to.name.split(' · ').first;
      steps.add(
        WalkStep(
          level,
          points.last,
          WalkManeuver.stairs,
          'Take $name $direction to ${levelNames[next]} floor',
          i + 2 < route.legs.length ? 'Stay in this stairwell.' : '',
        ),
      );
    } else {
      steps.add(
        WalkStep(
          level,
          points.last,
          WalkManeuver.arrive,
          'Arrive at ${leg.to.name.split(" · ").first}',
          '',
        ),
      );
    }
  }
  return steps;
}
