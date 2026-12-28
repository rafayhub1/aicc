import 'dart:ui' as ui;

import 'package:flutter/material.dart';

import '../domain/sheet_map.dart';

/// Draw our own schematic from corridor coordinates. The architectural
/// title blocks and the source drawings stay outside the distributed app.
Future<ui.Image> drawUpperPlan(GroundSheet sheet, int level) async {
  final recorder = ui.PictureRecorder();
  final canvas = Canvas(recorder);
  canvas.drawColor(const Color(0xfff2f5fa), BlendMode.src);
  void label(
    String text,
    double x,
    double y, {
    double size = 18,
    Color color = const Color(0xff24344f),
  }) {
    final painter = TextPainter(
      text: TextSpan(
        text: text,
        style: TextStyle(
          fontSize: size,
          color: color,
          fontWeight: FontWeight.w600,
        ),
      ),
      textDirection: TextDirection.ltr,
    )..layout();
    painter.paint(canvas, Offset(x, y));
    painter.dispose();
  }

  label(
    level == 1 ? '01   First floor' : '02   Second floor',
    42,
    36,
    size: 34,
  );
  label(
    'Corridor guide · verify on site',
    42,
    86,
    size: 20,
    color: const Color(0xff586b86),
  );
  final pen = Paint()..strokeCap = StrokeCap.round;
  for (final width in [42.0, 36.0, 4.0]) {
    pen.strokeWidth = width;
    pen.color = width == 42
        ? const Color(0xffc8d5e5)
        : width == 36
        ? Colors.white
        : const Color(0xff9eb4d1);
    for (final e in sheet.edges) {
      final a = e.points.first, b = e.points.last;
      canvas.drawLine(Offset(a.x, a.y), Offset(b.x, b.y), pen);
    }
  }
  label('D', 160, 169, size: 45);
  label('C', 701, 365, size: 42);
  label('B', 754, 712, size: 42);
  label('A', 443, 950, size: 42);
  label('Library', 90, 921, size: 27);
  for (final n in sheet.nodes) {
    final p = Offset(n.x, n.y);
    final stairs = n.kind == 'stairs';
    canvas.drawCircle(
      p,
      stairs ? 13 : 6,
      pen..color = stairs ? const Color(0xffb45309) : const Color(0xff3464ac),
    );
    if (stairs) {
      label('S', n.x - 6, n.y - 11, color: Colors.white, size: 16);
      continue;
    }
    final name = n.name.split(' · ').first;
    if (n.kind == 'classroom') {
      final west = name.contains('west'), east = name.contains('east');
      final north = name.contains('north');
      label(
        name.split(' ').last,
        n.x +
            (west
                ? -32
                : east
                ? 19
                : 0),
        n.y +
            (west || east
                ? (name.endsWith('1') || name.endsWith('3') ? -15 : -7)
                : north
                ? -42
                : 20),
        size: 15,
      );
    } else if (n.kind == 'lab' || name == 'Art room') {
      label(name, n.x - 140, n.y + (n.zone == 'block_a' ? 26 : -44), size: 20);
    }
  }
  label('S   Stairs', 46, 1082, size: 21, color: const Color(0xff994309));
  final picture = recorder.endRecording();
  try {
    return await picture.toImage(
      sheet.pageWidth.round(),
      sheet.pageHeight.round(),
    );
  } finally {
    picture.dispose();
  }
}
