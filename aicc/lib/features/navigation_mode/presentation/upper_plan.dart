import 'dart:math' as math;
import 'dart:ui' as ui;

import 'package:flutter/material.dart';

import '../domain/sheet_map.dart';

/// A schematic in the same reference frame as upperSheet. Render walls once.
/// Dynamic names, paths and directions are projected by the map painter.
Future<ui.Image> drawUpperPlan(GroundSheet sheet, int level) async {
  final recorder = ui.PictureRecorder();
  final canvas = Canvas(recorder);
  canvas.drawColor(const Color(0xffedf2f7), BlendMode.src);
  const ratio = 1.5;
  canvas.scale(ratio / 1.05);
  canvas.translate(-105, -340);
  const room = Color(0xffd8e7fb),
      office = Color(0xffe5def9),
      lab = Color(0xffbbe8e2),
      stairs = Color(0xffffdeb1),
      hall = Color(0xffd6e8ed);
  final outline = Paint()
    ..style = PaintingStyle.stroke
    ..strokeWidth = 1.6
    ..color = const Color(0xff8095ae);
  void box(num x, num y, num w, num h, Color fill, {double degrees = 0}) {
    canvas.save();
    canvas.translate(x.toDouble(), y.toDouble());
    canvas.rotate(degrees * math.pi / 180);
    final r = RRect.fromRectAndRadius(
      Rect.fromLTWH(0, 0, w.toDouble(), h.toDouble()),
      const Radius.circular(2),
    );
    canvas.drawRRect(r, Paint()..color = fill);
    canvas.drawRRect(r, outline);
    if (fill == stairs) {
      for (var i = 1; i < 8; i++) {
        final dy = h * i / 8;
        canvas.drawLine(Offset(3, dy), Offset(w - 3.0, dy), outline);
      }
    }
    canvas.restore();
  }

  void title(
    String text,
    num x,
    num y, {
    double size = 22,
    double degrees = 0,
  }) {
    final tp = TextPainter(
      text: TextSpan(
        text: text,
        style: TextStyle(
          color: const Color(0xff385675),
          fontWeight: FontWeight.bold,
          fontSize: size,
          letterSpacing: 1.4,
        ),
      ),
      textDirection: TextDirection.ltr,
    )..layout();
    canvas.save();
    canvas.translate(x.toDouble(), y.toDouble());
    canvas.rotate(degrees * math.pi / 180);
    tp.paint(canvas, Offset.zero);
    canvas.restore();
    tp.dispose();
  }

  // A white continuous circulation spine with a quiet blue-grey casing.
  for (final width in [32.0, 28.0]) {
    final pen = Paint()
      ..strokeWidth = width
      ..strokeCap = StrokeCap.round
      ..color = width > 30 ? const Color(0xffc4d2e2) : Colors.white;
    for (final edge in sheet.edges) {
      Offset at(SheetPoint p) => Offset(p.x * 1.05 + 105, p.y * 1.05 + 340);
      canvas.drawLine(at(edge.points.first), at(edge.points.last), pen);
    }
  }
  box(468, 510, 66, 137, lab, degrees: 30);
  box(562, 469, 158, 79, lab, degrees: 30);
  box(488, 425, 35, 39, stairs, degrees: 30);
  box(470, 458, 43, 38, hall, degrees: 30);
  box(717, 565, 34, 32, stairs, degrees: 30);
  box(691, 611, 45, 52, hall, degrees: 30);
  box(732, 652, 40, 51, office, degrees: 30);
  box(1038, 815, 39, 30, hall, degrees: 30);
  box(1017, 844, 28, 35, stairs, degrees: 30);
  for (var i = 0; i < 5; i++) {
    box(748 + 62 * i, 585 + 36 * i, 70, 60, room, degrees: 30);
    if (i < 4) box(784 + 62 * i, 675 + 36 * i, 70, 58, room, degrees: 30);
    box(853, 970 + 72 * i, 62, 70, room);
    box(917, 970 + 72 * i, 62, 70, room);
  }
  box(880, 857, 91, 49, const Color(0xffc6e6d6));
  box(853, 938, 32, 29, office);
  box(887, 938, 32, 29, office);
  box(935, 938, 35, 29, stairs);
  box(854, 1332, 48, 32, stairs);
  box(908, 1332, 58, 47, hall);
  box(1118, 799, 137, 111, level == 1 ? lab : hall, degrees: 30);
  box(1218, 937, 55, 32, stairs);
  box(1275, 923, 67, 46, hall);
  for (var i = 0; i < 4; i++) {
    box(1209, 998 + i * 85, 66, 83, room);
    box(1301, 998 + i * 85, 66, 83, room);
  }
  box(1303, 1339, 46, 32, stairs);
  const xs = [496, 534, 587, 619, 650, 703, 742];
  for (int i = 0; i < 6; i++) {
    box(xs[i], 1323, xs[i + 1] - xs[i] - 1, 58, office);
  }
  box(385, 1408, 71, 58, hall);
  box(458, 1408, 91, 50, hall);
  box(551, 1408, 37, 47, office);
  box(650, 1408, 36, 46, stairs);
  box(688, 1408, 151, 62, lab);
  for (int i = 0; i < 8; i++) {
    box(231 + i * 27, 1180 + i * 15.6, 30, 36, office, degrees: 30);
  }
  box(183, 1256, 34, 46, stairs, degrees: 30);
  box(224, 1254, 89, 127, hall, degrees: 30);
  box(303, 1300, 89, 127, hall, degrees: 30);
  title(
    level == 1 ? '01   FIRST FLOOR' : '02   SECOND FLOOR',
    147,
    365,
    size: 28,
  );
  title('D', 354, 487, size: 38);
  title('BLOCK C', 820, 531, degrees: 30);
  title('BLOCK B', 731, 1223, degrees: -90);
  title('BLOCK A', 550, 1272);
  title('LIBRARY', 297, 1145, degrees: 30);
  title('EAST WING', 1117, 1260, degrees: -90);
  title('Schematic · Check entrances on site', 930, 1490, size: 17);
  final picture = recorder.endRecording();
  try {
    return await picture.toImage(
      (sheet.pageWidth * ratio).round(),
      (sheet.pageHeight * ratio).round(),
    );
  } finally {
    picture.dispose();
  }
}
