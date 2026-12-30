import 'dart:math' as math;
import 'dart:typed_data';
import 'dart:ui' as ui;

import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';
import 'package:flutter/scheduler.dart';
import 'package:flutter/services.dart';
import 'package:flutter_tts/flutter_tts.dart';

import '../../../core/theme.dart';
import '../../../widgets/map_control_rail.dart';
import '../domain/map_color.dart';
import '../domain/campus_atlas.dart';
import 'upper_plan.dart';
import '../domain/sheet_map.dart';
import '../domain/walk_directions.dart';

enum SheetProjection { flat, tilted, solid }

double wrapDegrees(double degrees) {
  final turns = (degrees + 180) / 360;
  var wrapped = (turns - turns.floorToDouble()) * 360 - 180;
  if (wrapped >= 180) wrapped = -180;
  return wrapped;
}

double blockHeightFor(String kind, SheetProjection projection) {
  final height = sheetBlockHeight(kind);
  if (projection == SheetProjection.solid) return height * 3.4;
  return height;
}

Offset projectFloorPoint({
  required double px,
  required double py,
  required double z,
  required double imageWidth,
  required double imageHeight,
  required SheetProjection projection,
  required double yaw,
  required double pitch,
  required double scale,
  required double panX,
  required double panY,
}) {
  final x = px - imageWidth / 2;
  final y = py - imageHeight / 2;
  if (projection == SheetProjection.flat) {
    return Offset(x * scale + panX, y * scale + panY);
  }
  final cosY = math.cos(yaw);
  final sinY = math.sin(yaw);
  final xr = x * cosY - y * sinY;
  final yr = x * sinY + y * cosY;
  final y2 = yr * math.cos(pitch) - z * math.sin(pitch);
  if (projection != SheetProjection.solid) {
    return Offset(xr * scale + panX, y2 * scale + panY);
  }
  final z2 = yr * math.sin(pitch) + z * math.cos(pitch);
  final span = math.sqrt(imageWidth * imageWidth + imageHeight * imageHeight);
  final camera = span * 1.15;
  final depth = math.max(camera - z2, camera * 0.12);
  final factor = camera / depth * scale;
  return Offset(xr * factor + panX, y2 * factor + panY);
}

double floorDepth({
  required double px,
  required double py,
  required double z,
  required double imageWidth,
  required double imageHeight,
  required double yaw,
  required double pitch,
}) {
  final x = px - imageWidth / 2;
  final y = py - imageHeight / 2;
  final yr = x * math.sin(yaw) + y * math.cos(yaw);
  return yr * math.sin(pitch) + z * math.cos(pitch);
}

class NavigationModeScreen extends StatefulWidget {
  const NavigationModeScreen({super.key, this.destinationId});
  final String? destinationId;

  @override
  State<NavigationModeScreen> createState() => _NavigationModeScreenState();
}

class _NavigationModeScreenState extends State<NavigationModeScreen>
    with SingleTickerProviderStateMixin {
  CampusAtlas? _atlas;
  int _level = 0;
  final _plans = <int, ui.Image>{};
  GroundSheet? get _sheet => _atlas?.floors[_level];
  ui.Image? get _floor => _plans[_level];
  (String, String, bool)? _routeKey;
  CampusRoute? _cached;
  List<WalkStep> _steps = const [];
  int? _selectedStep;

  int get _currentStep =>
      _selectedStep ?? _steps.indexWhere((s) => s.level == _level);

  void _goToStep(int index) {
    setState(() {
      final level = _steps[index].level;
      if (_level != level) _showLevel(level);
      _selectedStep = index;
      _fitted = false;
    });
  }

  CampusRoute? get _trip {
    final a = _fromId, b = _toId;
    if (a == null || b == null || _atlas == null) return null;
    final key = (a, b, _accessible);
    if (_routeKey != key) {
      _cached = _atlas!.route(a, b, stepFree: _accessible);
      _steps = _cached == null ? const [] : campusDirections(_cached!);
      _selectedStep = null;
      _routeKey = key;
    }
    return _cached;
  }

  void _showLevel(int level) {
    _stopFling();
    _level = level;
    _selectedStep = null;
    _labelHits.clear();
    _fitted = false;
    _moved = false;
  }

  Object? _error;
  SheetProjection _projection = SheetProjection.flat;
  bool _accessible = false;
  bool? _showNodesOverride;
  bool _showNetwork = true;
  final _labelHits = <String, Rect>{};
  bool _showColor = true;
  double _yaw = -28 * math.pi / 180;
  double _pitch = 52 * math.pi / 180;
  double _scale = 1;
  double _panX = 0;
  double _panY = 0;
  bool _fitted = false;
  bool _fitQueued = false;
  Size? _fittedSize;
  SheetProjection? _fittedProjection;
  String? _fromId;
  String? _toId;
  String? _selectedId;
  bool _moved = false;
  double _originScale = 1;
  double _originPanX = 0;
  double _originPanY = 0;
  double _originYaw = 0;
  double _originPitch = 0;
  Offset _originFocal = Offset.zero;
  int _pointers = 0;
  bool _orbiting = false;
  late final Ticker _flingTicker;
  Offset _flingVelocity = Offset.zero;
  Duration _flingClock = Duration.zero;
  final ValueNotifier<bool> _speaking = ValueNotifier(false);
  FlutterTts? _tts;
  bool _closed = false;

  @override
  void initState() {
    super.initState();
    _flingTicker = createTicker(_stepFling);
    _load();
  }

  @override
  void dispose() {
    _closed = true;
    _flingTicker.dispose();
    for (final image in _plans.values) {
      image.dispose();
    }
    _tts?.stop();
    _speaking.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    try {
      final sheet = await GroundSheet.load();
      if (!mounted) return;
      final atlas = CampusAtlas(sheet);
      setState(() {
        _atlas = atlas;
        if (atlas.find(widget.destinationId) != null) {
          _toId = widget.destinationId;
          _level = atlas.levels[_toId]!;
        }
      });
      final data = await rootBundle.load(GroundSheet.floorAsset);
      final bytes = data.buffer.asUint8List(
        data.offsetInBytes,
        data.lengthInBytes,
      );
      final codec = await ui.instantiateImageCodec(bytes);
      final frame = await codec.getNextFrame();
      codec.dispose();
      if (!mounted) {
        frame.image.dispose();
        return;
      }
      setState(() {
        _plans[0] = frame.image;
        _fitted = false;
      });
      for (int i = 1; i < atlas.floors.length; i++) {
        final image = await drawUpperPlan(atlas.floors[i], i);
        if (!mounted) {
          image.dispose();
          return;
        }
        setState(() => _plans[i] = image);
      }
    } catch (error) {
      if (!mounted) return;
      setState(() => _error = error);
    }
  }

  void _scheduleFit(Size size) {
    if (_sheet == null || _floor == null) return;
    if (_fitted && _fittedSize == size && _fittedProjection == _projection) {
      return;
    }
    if (_fitQueued) return;
    _fitQueued = true;
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _fitQueued = false;
      if (!mounted || _floor == null) return;
      _fit(size);
    });
  }

  void _stopFling() {
    if (_flingTicker.isActive) _flingTicker.stop();
    _flingVelocity = Offset.zero;
  }

  void _stepFling(Duration elapsed) {
    final dt = (elapsed - _flingClock).inMicroseconds / 1000000;
    _flingClock = elapsed;
    if (dt <= 0) return;
    final step = math.min(dt, 0.032);
    final remaining = _flingVelocity * math.exp(-2.4 * step);
    setState(() {
      _panX += _flingVelocity.dx * step;
      _panY += _flingVelocity.dy * step;
      _flingVelocity = remaining;
    });
    if (_flingVelocity.distance < 40) _stopFling();
  }

  void _zoomAt(Offset local, double factor) {
    _stopFling();
    final next = (_scale * factor).clamp(0.08, 14.0);
    final applied = next / _scale;
    setState(() {
      _panX = local.dx - (local.dx - _panX) * applied;
      _panY = local.dy - (local.dy - _panY) * applied;
      _scale = next;
    });
  }

  void _fit(Size size, {bool wholeFloor = false}) {
    final image = _floor;
    if (image == null || size.width <= 0 || size.height <= 0) return;
    _stopFling();
    _scale = 1;
    _panX = 0;
    _panY = 0;
    final active = wholeFloor ? null : _trip?.at(_level);
    final sheet = _sheet!;
    final focus = active == null
        ? null
        : [
            for (final p in active.path.points)
              Offset(
                p.x / sheet.pageWidth * image.width,
                p.y / sheet.pageHeight * image.height,
              ),
            _toPixel(active.from),
            _toPixel(active.to),
          ];
    final corners =
        focus ??
        (_level == 0 && sheet.nodes.isNotEmpty
            ? [for (final node in sheet.nodes) _toPixel(node)]
            : [
                Offset.zero,
                Offset(image.width.toDouble(), 0),
                Offset(image.width.toDouble(), image.height.toDouble()),
                Offset(0, image.height.toDouble()),
              ]);
    // Include raised endpoints so a fitted 3D route keeps its labels in view.
    List<Offset> projectBounds() => [
      for (final corner in corners) _project(corner.dx, corner.dy, 0),
      if (active != null && _projection != SheetProjection.flat)
        for (final node in [active.from, active.to])
          _project(
            _toPixel(node).dx,
            _toPixel(node).dy,
            blockHeightFor(node.kind, _projection) + 8,
          ),
    ];
    final projected = projectBounds();
    final minX = projected.map((p) => p.dx).reduce(math.min);
    final maxX = projected.map((p) => p.dx).reduce(math.max);
    final minY = projected.map((p) => p.dy).reduce(math.min);
    final maxY = projected.map((p) => p.dy).reduce(math.max);
    final width = math.max(1.0, maxX - minX);
    final height = math.max(1.0, maxY - minY);
    final padding = active == null ? 32.0 : 96.0;
    _scale = math
        .min(
          (size.width - padding - 48) / width,
          (size.height - padding) / height,
        )
        .clamp(.05, active == null ? 2.0 : 2.4);
    final fitted = projectBounds();
    final left = fitted.map((p) => p.dx).reduce(math.min);
    final right = fitted.map((p) => p.dx).reduce(math.max);
    final top = fitted.map((p) => p.dy).reduce(math.min);
    final bottom = fitted.map((p) => p.dy).reduce(math.max);
    setState(() {
      _panX = (size.width - 48) / 2 - (left + right) / 2;
      _panY = size.height / 2 - (top + bottom) / 2;
      _fitted = true;
      _fittedSize = size;
      _fittedProjection = _projection;
    });
  }

  Offset _toPixel(SheetNode node) {
    final image = _floor!;
    final sheet = _sheet!;
    return Offset(
      node.x / sheet.pageWidth * image.width,
      node.y / sheet.pageHeight * image.height,
    );
  }

  Offset _project(double px, double py, double z) {
    final image = _floor!;
    return projectFloorPoint(
      px: px,
      py: py,
      z: z,
      imageWidth: image.width.toDouble(),
      imageHeight: image.height.toDouble(),
      projection: _projection,
      yaw: _yaw,
      pitch: _pitch,
      scale: _scale,
      panX: _panX,
      panY: _panY,
    );
  }

  SheetNode? _nodeAt(Offset local) {
    final sheet = _sheet;
    if (sheet == null || _floor == null) return null;
    for (final entry in _labelHits.entries) {
      if (entry.value.contains(local)) return sheet.nodeById(entry.key);
    }
    SheetNode? best;
    var bestDistance = double.infinity;
    for (final node in sheet.nodes) {
      final pixel = _toPixel(node);
      final Offset center;
      var radius = 16.0;
      if (_projection == SheetProjection.flat) {
        center = _project(pixel.dx, pixel.dy, 0);
        radius = math.max(16, 9 * _scale);
      } else {
        final width = sheetBlockWidth(node.kind);
        final depth = width * 0.72;
        final height = blockHeightFor(node.kind, _projection);
        final top = [
          _project(pixel.dx - width / 2, pixel.dy - depth / 2, height),
          _project(pixel.dx + width / 2, pixel.dy - depth / 2, height),
          _project(pixel.dx + width / 2, pixel.dy + depth / 2, height),
          _project(pixel.dx - width / 2, pixel.dy + depth / 2, height),
        ];
        center = Offset(
          top.map((point) => point.dx).reduce((a, b) => a + b) / 4,
          top.map((point) => point.dy).reduce((a, b) => a + b) / 4,
        );
        radius = 14;
        for (final point in top) {
          radius = math.max(radius, (point - center).distance + 4);
        }
      }
      final distance = (center - local).distance;
      if (distance <= radius && distance < bestDistance) {
        bestDistance = distance;
        best = node;
      }
    }
    return best;
  }

  void _choose(SheetNode node) {
    // A completed route keeps its origin when another map label is tapped.
    if (_fromId == node.id || _toId == node.id) return;
    _setPlace(node.id, origin: _fromId == null);
  }

  void _setPlace(String id, {required bool origin}) {
    _stopVoice();
    setState(() {
      _selectedId = id;
      if (origin) {
        _fromId = id;
        if (_toId == id) _toId = null;
      } else {
        _toId = id;
        if (_fromId == id) _fromId = null;
      }
      _showLevel(_atlas!.levels[_fromId ?? id]!);
    });
  }

  void _previewTrip() {
    _stopVoice();
    setState(() {
      _fromId = 'gf_gate_02';
      _toId = 'f2_computer';
      _selectedId = null;
      _showLevel(0);
    });
  }

  Future<void> _pickPlace({required bool origin}) async {
    final sheet = _sheet;
    if (sheet == null) return;
    final picked = await showDialog<String>(
      context: context,
      builder: (context) => _PlacePickerDialog(
        title: origin ? 'Current location' : 'Destination',
        nodes: _atlas!.nodes,
        selectedId: origin ? _fromId : _toId,
      ),
    );
    if (picked == null || !mounted) return;
    _setPlace(picked, origin: origin);
  }

  Widget _placeField({
    required Key key,
    required String label,
    required SheetNode? node,
    required VoidCallback onTap,
  }) {
    final palette = context.palette;
    final sheet = _sheet;
    final text = node == null || sheet == null
        ? 'Select'
        : placeLabel(node, _atlas!.nodes);
    return Material(
      color: palette.card,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(AppRadius.control),
        side: BorderSide(color: palette.line),
      ),
      child: InkWell(
        key: key,
        borderRadius: BorderRadius.circular(AppRadius.control),
        onTap: _sheet == null ? null : onTap,
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
          child: Row(
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      label,
                      style: AppTextStyles.muted.copyWith(fontSize: 11),
                    ),
                    Text(
                      text,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: AppTextStyles.label.copyWith(
                        color: node == null ? palette.muted : palette.ink,
                        fontWeight: node == null
                            ? FontWeight.w500
                            : FontWeight.w700,
                      ),
                    ),
                  ],
                ),
              ),
              Icon(Icons.arrow_drop_down, color: palette.muted),
            ],
          ),
        ),
      ),
    );
  }

  void _clearRoute() {
    _stopVoice();
    setState(() {
      _fitted = false;
      _routeKey = null;
      _cached = null;
      _selectedStep = null;
      _steps = const [];
      _fromId = null;
      _toId = null;
      _selectedId = null;
    });
  }

  Future<void> _toggleVoice() async {
    if (_speaking.value) {
      await _stopVoice();
      return;
    }
    if (_trip == null || _steps.isEmpty) return;
    await _playVoice(_steps);
  }

  Future<void> _playVoice(List<WalkStep> steps) async {
    try {
      final tts = _tts ??= FlutterTts();
      await tts.awaitSpeakCompletion(true);
      await tts.setLanguage('en-US');
      await tts.setSpeechRate(0.46);
      await tts.setVolume(1);
      if (_closed) return;
      _speaking.value = true;
      await tts.stop();
      await tts.speak(voiceScript(steps));
    } catch (_) {
      // This device has no speech engine available.
    } finally {
      if (!_closed) _speaking.value = false;
    }
  }

  Future<void> _stopVoice() async {
    try {
      await _tts?.stop();
    } catch (_) {
      // Stopping speech is optional when the engine is unavailable.
    }
    if (!_closed) _speaking.value = false;
  }

  Future<void> _openDirections() async {
    final sheet = _sheet;
    final from = _atlas?.find(_fromId);
    final to = _atlas?.find(_toId);
    final route = _trip;
    if (sheet == null || from == null || to == null || route == null) {
      return;
    }
    await showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      showDragHandle: true,
      builder: (context) {
        return _DirectionsSheet(
          title:
              '${placeLabel(from, _atlas!.nodes)} to ${placeLabel(to, _atlas!.nodes)}',
          summary:
              '${_steps.length} steps · ≈ ${(route.length * metersPerSheetPoint).round()} m walking${route.legs.length > 1 ? " excluding stairs" : ""}',
          steps: _steps,
          currentStep: _currentStep,
          onStep: (index) {
            Navigator.of(context).pop();
            _goToStep(index);
          },
          speaking: _speaking,
          onVoice: _toggleVoice,
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    final palette = context.palette;
    final controls = _controls();
    final status = _status(palette);
    return Scaffold(
      resizeToAvoidBottomInset: false,
      appBar: AppBar(
        title: const Text('Navigation Mode'),
        actions: [
          IconButton(
            tooltip: 'Find a destination',
            onPressed: _atlas == null ? null : () => _pickPlace(origin: false),
            icon: const Icon(Icons.search_rounded),
          ),
          IconButton(
            tooltip: 'Fit floor',
            onPressed: _floor == null || _fittedSize == null
                ? null
                : () => _fit(_fittedSize!, wholeFloor: true),
            icon: const Icon(Icons.center_focus_strong),
          ),
        ],
      ),
      body: SafeArea(
        child: LayoutBuilder(
          builder: (context, bounds) {
            final wide =
                bounds.maxWidth >= 760 ||
                (bounds.maxHeight < 470 && bounds.maxWidth >= 550);
            if (wide) {
              return Row(
                children: [
                  SizedBox(
                    width: math.min(360, math.max(288, bounds.maxWidth * .4)),
                    child: ListView(children: [controls, status]),
                  ),
                  Expanded(child: _stage()),
                ],
              );
            }
            final compact =
                bounds.maxHeight < 535 ||
                MediaQuery.textScalerOf(context).scale(14) > 18;
            return Column(
              children: [
                if (!compact) controls,
                Expanded(child: _stage()),
                if (compact)
                  SizedBox(
                    height: bounds.maxHeight * .53,
                    child: ListView(children: [controls, status]),
                  )
                else
                  status,
              ],
            );
          },
        ),
      ),
    );
  }

  Widget _controls() => Column(
    children: [
      Padding(
        padding: const EdgeInsets.fromLTRB(12, 8, 12, 4),
        child: SegmentedButton<SheetProjection>(
          showSelectedIcon: false,
          segments: const [
            ButtonSegment(
              value: SheetProjection.flat,
              label: Text('2D'),
              icon: Icon(Icons.map_outlined),
            ),
            ButtonSegment(
              value: SheetProjection.tilted,
              label: Text('2.5D'),
              icon: Icon(Icons.layers_outlined),
            ),
            ButtonSegment(
              value: SheetProjection.solid,
              label: Text('3D'),
              icon: Icon(Icons.threed_rotation),
            ),
          ],
          selected: {_projection},
          onSelectionChanged: (next) {
            setState(() {
              _projection = next.first;
              _fitted = false;
              if (_projection == SheetProjection.tilted) {
                _yaw = (wrapDegrees(_yaw * 180 / math.pi) * math.pi / 180)
                    .clamp(-80 * math.pi / 180, 80 * math.pi / 180);
                _pitch = _pitch.clamp(20 * math.pi / 180, 75 * math.pi / 180);
              }
            });
          },
        ),
      ),
      Padding(
        padding: const EdgeInsets.symmetric(horizontal: 12),
        child: Row(
          children: [
            for (int i = 0; i < levelNames.length; i++)
              Expanded(
                child: TextButton(
                  key: ValueKey('floor-$i'),
                  style: TextButton.styleFrom(
                    minimumSize: const Size(0, 36),
                    padding: EdgeInsets.zero,
                    backgroundColor: _level == i
                        ? AppColors.primary.withValues(alpha: .12)
                        : null,
                  ),
                  onPressed: _atlas == null
                      ? null
                      : () => setState(() => _showLevel(i)),
                  child: Text(
                    '${levelNames[i]}${_trip?.at(i) != null ? " •" : ""}',
                    style: TextStyle(
                      fontWeight: _level == i
                          ? FontWeight.w800
                          : FontWeight.w500,
                    ),
                  ),
                ),
              ),
            IconButton(
              tooltip: 'Reverse route',
              icon: const Icon(Icons.swap_horiz_rounded),
              onPressed: _fromId == null && _toId == null
                  ? null
                  : () {
                      _stopVoice();
                      setState(() {
                        final old = _fromId;
                        _fromId = _toId;
                        _toId = old;
                        _showLevel(_atlas!.levels[_fromId ?? _toId]!);
                      });
                    },
            ),
          ],
        ),
      ),
      Padding(
        padding: const EdgeInsets.fromLTRB(12, 4, 12, 4),
        child: Row(
          children: [
            Expanded(
              child: _placeField(
                key: const Key('nav-from'),
                label: 'Current location',
                node: _atlas?.find(_fromId),
                onTap: () => _pickPlace(origin: true),
              ),
            ),
            const SizedBox(width: 8),
            Expanded(
              child: _placeField(
                key: const Key('nav-to'),
                label: 'Destination',
                node: _atlas?.find(_toId),
                onTap: () => _pickPlace(origin: false),
              ),
            ),
          ],
        ),
      ),
      if (_projection != SheetProjection.flat) _orbitBars(),
    ],
  );

  Widget _orbitBars() {
    final solid = _projection == SheetProjection.solid;
    final tiltMin = solid ? 2.0 : 20.0;
    final tiltMax = solid ? 88.0 : 75.0;
    final turnMin = solid ? -180.0 : -80.0;
    final turnMax = solid ? 180.0 : 80.0;
    final tilt = (_pitch * 180 / math.pi).clamp(tiltMin, tiltMax);
    final turn =
        (solid ? wrapDegrees(_yaw * 180 / math.pi) : _yaw * 180 / math.pi)
            .clamp(turnMin, turnMax);
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 8),
      child: Row(
        children: [
          Text('Tilt', style: AppTextStyles.label),
          Expanded(
            child: Slider(
              key: const Key('nav-tilt'),
              min: tiltMin,
              max: tiltMax,
              value: tilt,
              onChanged: (value) {
                setState(() => _pitch = value * math.pi / 180);
              },
            ),
          ),
          Text('Turn', style: AppTextStyles.label),
          Expanded(
            child: Slider(
              key: const Key('nav-turn'),
              min: turnMin,
              max: turnMax,
              value: turn,
              onChanged: (value) {
                setState(() => _yaw = value * math.pi / 180);
              },
            ),
          ),
        ],
      ),
    );
  }

  void _rememberGesture(Offset focal) {
    _stopFling();
    _moved = false;
    _orbiting = false;
    _originScale = _scale;
    _originPanX = _panX;
    _originPanY = _panY;
    _originYaw = _yaw;
    _originPitch = _pitch;
    _originFocal = focal;
  }

  Widget _stage() {
    if (_error != null) {
      return const Center(child: Text('The campus map could not be opened.'));
    }
    final sheet = _sheet;
    final floor = _floor;
    if (sheet == null || floor == null) {
      return const Center(child: CircularProgressIndicator());
    }
    return LayoutBuilder(
      builder: (context, constraints) {
        final size = Size(constraints.maxWidth, constraints.maxHeight);
        _scheduleFit(size);
        return Stack(
          children: [
            Listener(
              onPointerSignal: (event) {
                if (event is PointerScrollEvent) {
                  _zoomAt(
                    event.localPosition,
                    event.scrollDelta.dy < 0 ? 1.12 : 1 / 1.12,
                  );
                } else if (event is PointerScaleEvent) {
                  _zoomAt(event.localPosition, event.scale);
                }
              },
              onPointerPanZoomStart: (event) {
                _rememberGesture(event.localPosition);
                _moved = true;
              },
              onPointerPanZoomUpdate: (event) {
                final next = (_originScale * event.scale).clamp(0.08, 14.0);
                final worldX = (_originFocal.dx - _originPanX) / _originScale;
                final worldY = (_originFocal.dy - _originPanY) / _originScale;
                final focal = _originFocal + event.localPan;
                setState(() {
                  _scale = next;
                  _panX = focal.dx - worldX * next;
                  _panY = focal.dy - worldY * next;
                });
              },
              child: GestureDetector(
                key: const Key('nav-map'),
                behavior: HitTestBehavior.opaque,
                onScaleStart: (details) {
                  _rememberGesture(details.localFocalPoint);
                  _pointers = details.pointerCount;
                },
                onScaleUpdate: (details) {
                  if (details.pointerCount != _pointers) {
                    _rememberGesture(details.localFocalPoint);
                    _pointers = details.pointerCount;
                  }
                  final focal = details.localFocalPoint;
                  final delta = focal - _originFocal;
                  if (_projection == SheetProjection.solid &&
                      details.pointerCount < 2) {
                    if (delta.distance > 6) {
                      _moved = true;
                      _orbiting = true;
                    }
                    setState(() {
                      _yaw = _originYaw - delta.dx * 0.012;
                      _pitch = (_originPitch + delta.dy * 0.008).clamp(
                        2 * math.pi / 180,
                        88 * math.pi / 180,
                      );
                    });
                    return;
                  }
                  if (delta.distance > 6 || (details.scale - 1).abs() > 0.02) {
                    _moved = true;
                  }
                  final next = (_originScale * details.scale).clamp(0.08, 14.0);
                  final worldX = (_originFocal.dx - _originPanX) / _originScale;
                  final worldY = (_originFocal.dy - _originPanY) / _originScale;
                  setState(() {
                    _scale = next;
                    _panX = focal.dx - worldX * next;
                    _panY = focal.dy - worldY * next;
                  });
                },
                onScaleEnd: (details) {
                  if (_orbiting) {
                    _orbiting = false;
                    return;
                  }
                  final velocity = details.velocity.pixelsPerSecond;
                  if (!_moved || velocity.distance < 180) return;
                  _flingVelocity = velocity;
                  _flingClock = Duration.zero;
                  _flingTicker.start();
                },
                onTapDown: (_) {
                  _stopFling();
                  _moved = false;
                },
                onTapUp: (details) {
                  if (_moved) return;
                  final node = _nodeAt(details.localPosition);
                  if (node != null) _choose(node);
                },
                child: CustomPaint(
                  painter: _SheetPainter(
                    labelHits: _labelHits,
                    sheet: sheet,
                    floor: floor,
                    projection: _projection,
                    yaw: _yaw,
                    pitch: _pitch,
                    scale: _scale,
                    panX: _panX,
                    panY: _panY,
                    route: _trip?.at(_level)?.path,
                    step: _trip != null && _currentStep >= 0
                        ? _steps[_currentStep]
                        : null,
                    fromId: _trip?.at(_level)?.from.id ?? _fromId,
                    toId: _trip?.at(_level)?.to.id ?? _toId,
                    selectedId: _selectedId,
                    showNodes: _nodesVisible,
                    showNetwork: _showNetwork,
                    avoidStairs: _accessible,
                    showColor: _showColor,
                  ),
                  child: const SizedBox.expand(),
                ),
              ),
            ),
            Positioned(
              right: 10,
              top: 8,
              bottom: 8,
              child: SingleChildScrollView(
                clipBehavior: Clip.hardEdge,
                child: MapControlRail(
                  compact: size.height < 320,
                  recenterLabel: _trip?.at(_level) == null
                      ? 'Fit floor map'
                      : 'Fit route',
                  onRecenter: () => _fit(size),
                  onZoomIn: () =>
                      _zoomAt(Offset(size.width / 2, size.height / 2), 1.25),
                  onZoomOut: () => _zoomAt(
                    Offset(size.width / 2, size.height / 2),
                    1 / 1.25,
                  ),
                  accessible: _accessible,
                  onAccessible: () {
                    _stopVoice();
                    setState(() {
                      _accessible = !_accessible;
                      _showLevel(_atlas!.levels[_fromId] ?? _level);
                    });
                  },
                  layers: [
                    MapLayerChoice(
                      id: 'flat',
                      label: '2D',
                      selected: _projection == SheetProjection.flat,
                    ),
                    MapLayerChoice(
                      id: 'tilted',
                      label: '2.5D',
                      selected: _projection == SheetProjection.tilted,
                    ),
                    MapLayerChoice(
                      id: 'solid',
                      label: '3D',
                      selected: _projection == SheetProjection.solid,
                    ),
                    MapLayerChoice(
                      id: 'nodes',
                      label: 'Places & labels',
                      selected: _nodesVisible,
                    ),
                    MapLayerChoice(
                      id: 'paths',
                      label: 'Pathways',
                      selected: _showNetwork,
                    ),
                    MapLayerChoice(
                      id: 'color',
                      label: 'Color',
                      selected: _showColor,
                    ),
                  ],
                  onLayer: _chooseLayer,
                ),
              ),
            ),
          ],
        );
      },
    );
  }

  bool get _nodesVisible => _showNodesOverride ?? true;

  void _chooseLayer(String id) {
    setState(() {
      final next = switch (id) {
        'flat' => SheetProjection.flat,
        'tilted' => SheetProjection.tilted,
        'solid' => SheetProjection.solid,
        _ => null,
      };
      if (next != null) {
        _projection = next;
        _fitted = false;
        if (_projection == SheetProjection.tilted) {
          _yaw = (wrapDegrees(_yaw * 180 / math.pi) * math.pi / 180).clamp(
            -80 * math.pi / 180,
            80 * math.pi / 180,
          );
          _pitch = _pitch.clamp(20 * math.pi / 180, 75 * math.pi / 180);
        }
        return;
      }
      if (id == 'nodes') {
        _showNodesOverride = !_nodesVisible;
      } else if (id == 'paths') {
        _showNetwork = !_showNetwork;
      } else if (id == 'color') {
        _showColor = !_showColor;
      }
    });
  }

  Widget _floorProgress(CampusRoute route, int index) {
    final next = index + 1 < route.legs.length ? route.legs[index + 1] : null;
    final current = index < 0 ? null : route.legs[index];
    final dest = next ?? route.legs.first;
    final label = current == null
        ? 'Return to ${levelNames[dest.level]}'
        : next == null
        ? 'Destination floor · Back to start'
        : '${current.path.length == 0 ? "Stay on stairs" : "Take stairs"} ${next.level > _level ? "up" : "down"} to ${levelNames[next.level]}';
    return SizedBox(
      width: double.infinity,
      child: TextButton.icon(
        key: const Key('next-floor'),
        style: TextButton.styleFrom(
          backgroundColor: AppColors.primary.withValues(alpha: .08),
          minimumSize: const Size(0, 38),
          padding: const EdgeInsets.symmetric(horizontal: 8),
        ),
        onPressed: () => setState(() => _showLevel(dest.level)),
        icon: Icon(
          next == null ? Icons.flag_rounded : Icons.stairs_rounded,
          size: 19,
        ),
        label: Text(label, maxLines: 1, overflow: TextOverflow.ellipsis),
      ),
    );
  }

  Widget _guidance(int index) {
    final step = _steps[index];
    return Material(
      color: const Color(0xff105c54),
      borderRadius: BorderRadius.circular(14),
      child: IconTheme(
        data: const IconThemeData(color: Colors.white),
        child: Row(
          children: [
            IconButton(
              tooltip: 'Previous step',
              disabledColor: Colors.white38,
              color: Colors.white,
              onPressed: index == 0 ? null : () => _goToStep(index - 1),
              icon: const Icon(Icons.chevron_left),
            ),
            Expanded(
              child: InkWell(
                onTap: _openDirections,
                child: Padding(
                  padding: const EdgeInsets.symmetric(vertical: 7),
                  child: Row(
                    children: [
                      Icon(maneuverIcon(step.maneuver), color: Colors.white),
                      const SizedBox(width: 8),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              'Step ${index + 1} of ${_steps.length} · ${levelNames[step.level]}',
                              key: const Key('nav-step'),
                              style: const TextStyle(
                                fontSize: 12,
                                color: Color(0xffbde8dd),
                              ),
                            ),
                            Text(
                              step.instruction,
                              maxLines: 3,
                              overflow: TextOverflow.ellipsis,
                              style: const TextStyle(
                                fontSize: 14,
                                color: Colors.white,
                                fontWeight: FontWeight.w700,
                              ),
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ),
            IconButton(
              tooltip: 'Next step',
              disabledColor: Colors.white38,
              color: Colors.white,
              onPressed: index + 1 == _steps.length
                  ? null
                  : () => _goToStep(index + 1),
              icon: const Icon(Icons.chevron_right),
            ),
          ],
        ),
      ),
    );
  }

  Widget _status(AppPalette palette) {
    final from = _atlas?.find(_fromId);
    final to = _atlas?.find(_toId);
    final route = _trip;
    final index = route?.legs.indexWhere((leg) => leg.level == _level) ?? -1;
    final detail = from == null && to != null
        ? 'To ${placeLabel(to, _atlas!.nodes)}. Choose your start.'
        : from == null
        ? 'Choose where you are and where you want to go.'
        : to == null
        ? 'From ${placeLabel(from, _atlas!.nodes)}. Choose a destination.'
        : '${placeLabel(from, _atlas!.nodes)} to ${placeLabel(to, _atlas!.nodes)}';
    final baseText = from == null || to == null
        ? 'Tap the map or search by name across all three floors.'
        : route == null
        ? (_accessible
              ? 'No verified step-free path between these places.'
              : 'These places are not on the same pathway.')
        : route.legs.length > 1
        ? 'Via ${route.legs.first.to.name.split(" · ").first} · ≈ ${(route.length * metersPerSheetPoint).round()} m walking'
        : _accessible
        ? 'Avoids mapped stairs · ${walkDistance(route.length)}'
        : 'Shortest path · ${walkDistance(route.length)}';
    final routeText = route != null && route.legs.any((leg) => leg.level > 0)
        ? '$baseText · Verify on site'
        : baseText;
    return Material(
      color: palette.card,
      child: Padding(
        padding: const EdgeInsets.fromLTRB(12, 5, 12, 6),
        child: Column(
          children: [
            Row(
              children: [
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      if (route == null)
                        Text(detail, style: AppTextStyles.label),
                      Text(
                        routeText,
                        key: const Key('nav-route'),
                        style: AppTextStyles.body.copyWith(
                          color: palette.muted,
                          fontSize: 13,
                        ),
                      ),
                    ],
                  ),
                ),
                if (from != null || to != null)
                  TextButton(
                    onPressed: _clearRoute,
                    child: const Text('Clear'),
                  ),
              ],
            ),
            if (from == null &&
                to == null &&
                !_accessible &&
                _atlas?.find('gf_gate_02') != null &&
                _atlas?.find('f2_computer') != null)
              FilledButton.tonalIcon(
                key: const Key('nav-preview'),
                icon: const Icon(Icons.route_outlined),
                label: const Text('Try Gate 3 → Senior computer lab'),
                onPressed: _previewTrip,
              ),
            if (route != null && _currentStep >= 0) _guidance(_currentStep),
            if (route != null && (route.legs.length > 1 || index < 0))
              _floorProgress(route, index),
            if (route != null) ...[
              Row(
                children: [
                  Expanded(
                    flex: 3,
                    child: OutlinedButton.icon(
                      style: OutlinedButton.styleFrom(
                        padding: const EdgeInsets.symmetric(horizontal: 6),
                      ),
                      key: const Key('nav-directions'),
                      onPressed: _openDirections,
                      icon: const Icon(Icons.directions_outlined),
                      label: const Text('Directions'),
                    ),
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    flex: 2,
                    child: ValueListenableBuilder<bool>(
                      valueListenable: _speaking,
                      builder: (context, speaking, _) {
                        return OutlinedButton.icon(
                          style: OutlinedButton.styleFrom(
                            padding: const EdgeInsets.symmetric(horizontal: 6),
                          ),
                          key: const Key('nav-voice'),
                          onPressed: _toggleVoice,
                          icon: Icon(
                            speaking
                                ? Icons.stop_circle_outlined
                                : Icons.volume_up_outlined,
                          ),
                          label: Text(speaking ? 'Stop' : 'Voice'),
                        );
                      },
                    ),
                  ),
                ],
              ),
            ],
          ],
        ),
      ),
    );
  }
}

class _SheetPainter extends CustomPainter {
  const _SheetPainter({
    required this.labelHits,
    required this.sheet,
    required this.floor,
    required this.projection,
    required this.yaw,
    required this.pitch,
    required this.scale,
    required this.panX,
    required this.panY,
    required this.route,
    required this.step,
    required this.fromId,
    required this.toId,
    required this.selectedId,
    required this.showNodes,
    required this.showNetwork,
    required this.avoidStairs,
    required this.showColor,
  });

  final Map<String, Rect> labelHits;
  final GroundSheet sheet;
  final ui.Image floor;
  final SheetProjection projection;
  final double yaw;
  final double pitch;
  final double scale;
  final double panX;
  final double panY;
  final SheetRoute? route;
  final WalkStep? step;
  final String? fromId;
  final String? toId;
  final String? selectedId;
  final bool showNodes;
  final bool showNetwork;
  final bool avoidStairs;
  final bool showColor;

  @override
  void paint(Canvas canvas, Size size) {
    canvas.drawRect(
      Offset.zero & size,
      Paint()..color = const Color(0xffedf2f7),
    );
    canvas.save();
    canvas.clipRect(Offset.zero & size);
    if (projection == SheetProjection.solid) {
      _drawPerspectiveGround(canvas);
    } else {
      _drawGround(canvas);
    }
    if (showNetwork) {
      for (final edge in sheet.edges) {
        if (avoidStairs && edge.stairs) continue;
        _stroke(
          canvas,
          edge.points,
          edge.stairs ? const Color(0xFFB45309) : const Color(0x99468aa5),
          projection == SheetProjection.solid ? 6 : 2.2,
          projection == SheetProjection.solid ? 10 : 2,
        );
      }
    }
    final shown = [
      for (final node in sheet.nodes)
        if (showNodes || node.id == fromId || node.id == toId) node,
    ];
    if (projection == SheetProjection.flat) {
      for (final node in shown) {
        _drawMarker(canvas, node);
      }
    } else {
      shown.sort((a, b) => _nodeDepth(a).compareTo(_nodeDepth(b)));
      for (final node in shown) {
        _drawBlock(canvas, node);
      }
    }
    // Keep guidance legible above solid blocks, doors and unrelated markers.
    final line = route?.points;
    final z = projection == SheetProjection.solid ? 28.0 : 6.0;
    final reserved = <Rect>[];
    if (line != null && line.length > 1) {
      _stroke(canvas, line, Colors.white, 11, z);
      _stroke(canvas, line, const Color(0xFF1956C1), 7.5, z);
      _arrows(canvas, line, z, reserved, size);
    }
    _drawDoors(canvas);
    final point = step?.point;
    if (point != null) {
      final pixel = _sheetPixel(point);
      final at = _project(pixel.dx, pixel.dy, z);
      reserved.add(Rect.fromCircle(center: at, radius: 13));
      canvas.drawCircle(at, 12, Paint()..color = const Color(0x44105c54));
      canvas.drawCircle(at, 8, Paint()..color = Colors.white);
      canvas.drawCircle(at, 6, Paint()..color = const Color(0xff105c54));
    }
    _labels(canvas, size, shown, reserved);
    canvas.restore();
  }

  void _drawGround(Canvas canvas) {
    final tilted = projection == SheetProjection.tilted;
    final cosY = tilted ? math.cos(yaw) : 1.0;
    final sinY = tilted ? math.sin(yaw) : 0.0;
    final cosP = tilted ? math.cos(pitch) : 1.0;
    canvas.save();
    canvas.transform(
      Float64List.fromList([
        cosY * scale,
        sinY * cosP * scale,
        0,
        0,
        -sinY * scale,
        cosY * cosP * scale,
        0,
        0,
        0,
        0,
        1,
        0,
        panX,
        panY,
        0,
        1,
      ]),
    );
    if (showColor && sheet.pageWidth > 2000) {
      paintCampusColors(
        canvas: canvas,
        sheet: sheet,
        imageWidth: floor.width.toDouble(),
        imageHeight: floor.height.toDouble(),
        map: (x, y) => Offset(x - floor.width / 2, y - floor.height / 2),
      );
    }
    canvas.drawImage(
      floor,
      Offset(-floor.width / 2, -floor.height / 2),
      Paint()
        ..filterQuality = FilterQuality.medium
        ..blendMode = showColor && sheet.pageWidth > 2000
            ? BlendMode.multiply
            : BlendMode.srcOver,
    );
    canvas.restore();
  }

  void _drawPerspectiveGround(Canvas canvas) {
    const columns = 12;
    const rows = 8;
    final cellWidth = floor.width / columns;
    final cellHeight = floor.height / rows;
    final tiles = <({Rect source, List<Offset> corners, double depth})>[];
    for (var row = 0; row < rows; row++) {
      for (var column = 0; column < columns; column++) {
        final left = column * cellWidth;
        final top = row * cellHeight;
        final right = left + cellWidth;
        final bottom = top + cellHeight;
        final corners = [
          _project(left, top, 0),
          _project(right, top, 0),
          _project(right, bottom, 0),
          _project(left, bottom, 0),
        ];
        tiles.add((
          source: Rect.fromLTWH(left, top, cellWidth, cellHeight),
          corners: corners,
          depth: _depth(left + cellWidth / 2, top + cellHeight / 2, 0),
        ));
      }
    }
    if (showColor && sheet.pageWidth > 2000) {
      paintCampusColors(
        canvas: canvas,
        sheet: sheet,
        imageWidth: floor.width.toDouble(),
        imageHeight: floor.height.toDouble(),
        map: (x, y) => _project(x, y, 0),
      );
    }
    tiles.sort((a, b) => a.depth.compareTo(b.depth));
    for (final tile in tiles) {
      final source = tile.source;
      final corner = tile.corners;
      _drawTriangle(
        canvas,
        source,
        source.topLeft,
        source.topRight,
        source.bottomRight,
        corner[0],
        corner[1],
        corner[2],
      );
      _drawTriangle(
        canvas,
        source,
        source.bottomRight,
        source.bottomLeft,
        source.topLeft,
        corner[2],
        corner[3],
        corner[0],
      );
    }
  }

  void _drawTriangle(
    Canvas canvas,
    Rect source,
    Offset s0,
    Offset s1,
    Offset s2,
    Offset d0,
    Offset d1,
    Offset d2,
  ) {
    final matrix = _triangleMatrix(s0, s1, s2, d0, d1, d2);
    if (matrix == null) return;
    canvas.save();
    canvas.clipPath(
      Path()
        ..moveTo(d0.dx, d0.dy)
        ..lineTo(d1.dx, d1.dy)
        ..lineTo(d2.dx, d2.dy)
        ..close(),
    );
    canvas.transform(matrix);
    canvas.drawImageRect(
      floor,
      source,
      source,
      Paint()
        ..filterQuality = FilterQuality.low
        ..blendMode = showColor && sheet.pageWidth > 2000
            ? BlendMode.multiply
            : BlendMode.srcOver,
    );
    canvas.restore();
  }

  Float64List? _triangleMatrix(
    Offset s0,
    Offset s1,
    Offset s2,
    Offset d0,
    Offset d1,
    Offset d2,
  ) {
    final denom =
        s0.dx * (s1.dy - s2.dy) +
        s1.dx * (s2.dy - s0.dy) +
        s2.dx * (s0.dy - s1.dy);
    if (denom.abs() < 1e-4) return null;
    double across(double a, double b, double c) {
      return (a * (s1.dy - s2.dy) + b * (s2.dy - s0.dy) + c * (s0.dy - s1.dy)) /
          denom;
    }

    double down(double a, double b, double c) {
      return (a * (s2.dx - s1.dx) + b * (s0.dx - s2.dx) + c * (s1.dx - s0.dx)) /
          denom;
    }

    final a = across(d0.dx, d1.dx, d2.dx);
    final c = down(d0.dx, d1.dx, d2.dx);
    final b = across(d0.dy, d1.dy, d2.dy);
    final d = down(d0.dy, d1.dy, d2.dy);
    final tx = d0.dx - a * s0.dx - c * s0.dy;
    final ty = d0.dy - b * s0.dx - d * s0.dy;
    return Float64List.fromList([
      a, b, 0, 0, //
      c, d, 0, 0, //
      0, 0, 1, 0, //
      tx, ty, 0, 1,
    ]);
  }

  void _stroke(
    Canvas canvas,
    List<SheetPoint> points,
    Color color,
    double width,
    double z,
  ) {
    if (points.length < 2) return;
    final path = Path();
    for (var i = 0; i < points.length; i++) {
      final pixel = _sheetPixel(points[i]);
      final screen = _project(pixel.dx, pixel.dy, z);
      if (i == 0) {
        path.moveTo(screen.dx, screen.dy);
      } else {
        path.lineTo(screen.dx, screen.dy);
      }
    }
    canvas.drawPath(
      path,
      Paint()
        ..color = color
        ..style = PaintingStyle.stroke
        ..strokeWidth = width
        ..strokeJoin = StrokeJoin.round
        ..strokeCap = StrokeCap.round,
    );
  }

  void _drawDoors(Canvas canvas) {
    for (final entry in sheet.entries) {
      if (entry.room != fromId && entry.room != toId) continue;
      final pixel = _sheetPixel(SheetPoint(entry.x, entry.y));
      final center = _project(
        pixel.dx,
        pixel.dy,
        projection == SheetProjection.solid ? 16 : 0,
      );
      canvas.drawCircle(center, 7, Paint()..color = Colors.white);
      canvas.drawCircle(center, 4.5, Paint()..color = const Color(0xFF0F766E));
    }
  }

  void _drawMarker(Canvas canvas, SheetNode node) {
    final center = _projectNode(node, 0);
    final here = node.id == selectedId || node.id == fromId || node.id == toId;
    final radius = here
        ? 8.5
        : scale < .7
        ? 3.0
        : 4.6;
    final color = sheetKindColor(node.kind);
    canvas.drawCircle(center, radius, Paint()..color = Colors.white);
    canvas.drawCircle(
      center,
      radius,
      Paint()
        ..color = node.id == toId
            ? const Color(0xFF1D4ED8)
            : node.id == fromId
            ? const Color(0xFF15803D)
            : color
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2.5,
    );
    canvas.drawCircle(center, radius - 2.2, Paint()..color = color);
  }

  void _drawBlock(Canvas canvas, SheetNode node) {
    final pixel = _sheetPixel(SheetPoint(node.x, node.y));
    final width = sheetBlockWidth(node.kind);
    final depth = width * 0.72;
    final height = blockHeightFor(node.kind, projection);
    final corners = [
      Offset(pixel.dx - width / 2, pixel.dy - depth / 2),
      Offset(pixel.dx + width / 2, pixel.dy - depth / 2),
      Offset(pixel.dx + width / 2, pixel.dy + depth / 2),
      Offset(pixel.dx - width / 2, pixel.dy + depth / 2),
    ];
    final ground = [
      for (final corner in corners) _project(corner.dx, corner.dy, 0),
    ];
    final top = [
      for (final corner in corners) _project(corner.dx, corner.dy, height),
    ];
    final color = sheetKindColor(node.kind);
    for (var i = 0; i < 4; i++) {
      final next = (i + 1) % 4;
      final face = Path()
        ..moveTo(ground[i].dx, ground[i].dy)
        ..lineTo(ground[next].dx, ground[next].dy)
        ..lineTo(top[next].dx, top[next].dy)
        ..lineTo(top[i].dx, top[i].dy)
        ..close();
      canvas.drawPath(
        face,
        Paint()..color = _shade(color, i.isEven ? 0.78 : 0.62),
      );
    }
    final roof = Path()..moveTo(top.first.dx, top.first.dy);
    for (final point in top.skip(1)) {
      roof.lineTo(point.dx, point.dy);
    }
    roof.close();
    canvas.drawPath(roof, Paint()..color = color);
    final mark = _project(pixel.dx, pixel.dy, height + 8);
    final here = node.id == selectedId || node.id == fromId || node.id == toId;
    canvas.drawCircle(mark, here ? 7 : 4.5, Paint()..color = Colors.white);
    canvas.drawCircle(
      mark,
      here ? 7 : 4.5,
      Paint()
        ..color = node.id == toId
            ? const Color(0xFF1D4ED8)
            : node.id == fromId
            ? const Color(0xFF15803D)
            : color
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2,
    );
  }

  void _arrows(
    Canvas canvas,
    List<SheetPoint> line,
    double z,
    List<Rect> reserved,
    Size size,
  ) {
    final path = Path();
    for (var i = 0; i < line.length; i++) {
      final p = _sheetPixel(line[i]);
      final at = _project(p.dx, p.dy, z);
      if (i == 0) {
        path.moveTo(at.dx, at.dy);
      } else {
        path.lineTo(at.dx, at.dy);
      }
    }
    final paint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2
      ..strokeCap = StrokeCap.round
      ..strokeJoin = StrokeJoin.round
      ..color = Colors.white;
    for (final metric in path.computeMetrics()) {
      final visible = (Offset.zero & size).inflate(8);
      for (double d = 0; d < metric.length; d += 9) {
        final point = metric.getTangentForOffset(d)?.position;
        if (point != null && visible.contains(point)) {
          reserved.add(Rect.fromCircle(center: point, radius: 6));
        }
      }
      final count = math.max(1, (metric.length / 51).round());
      for (int i = 0; i < count; i++) {
        if (metric.length < 23) break;
        final t = metric.getTangentForOffset(metric.length * (i + .5) / count);
        if (t == null) continue;
        canvas.save();
        canvas.translate(t.position.dx, t.position.dy);
        canvas.rotate(t.vector.direction);
        canvas.drawPath(
          Path()
            ..moveTo(-3, -2.5)
            ..lineTo(1, 0)
            ..lineTo(-3, 2.5),
          paint,
        );
        canvas.restore();
      }
    }
  }

  // Candidate labels are placed in screen space so zoom and tilt never
  // shrink text. Important stops win collisions. A label is also a tap target.
  void _labels(
    Canvas canvas,
    Size size,
    List<SheetNode> nodes,
    List<Rect> reserved,
  ) {
    labelHits.clear();
    final priority = [fromId, toId, selectedId];
    final order = [
      'stairs',
      'gate',
      'lab',
      'library',
      'hall',
      'office',
      'classroom',
    ];
    int rank(SheetNode n) {
      if (priority.contains(n.id)) return -10 + priority.indexOf(n.id);
      final i = order.indexOf(n.kind);
      return i < 0 ? 10 : i;
    }

    final sorted = [...nodes]
      ..sort((a, b) {
        final r = rank(a).compareTo(rank(b));
        return r == 0 ? a.id.compareTo(b.id) : r;
      });
    final used = <Rect>[
      Rect.fromLTWH(size.width - 66, 0, 66, math.min(316, size.height)),
    ];
    final viewport = (Offset.zero & size).deflate(3);
    for (final n in sorted) {
      final active = priority.contains(n.id);
      final anchor = _projectNode(
        n,
        projection == SheetProjection.flat
            ? 0
            : blockHeightFor(n.kind, projection) + 8,
      );
      if (!viewport.contains(anchor)) continue;
      final color = n.id == fromId
          ? const Color(0xff087458)
          : n.id == toId
          ? const Color(0xff1649b9)
          : sheetKindColor(n.kind);
      var text = placeLabel(n, sheet.nodes).split(' · L').first;
      if (!active && route != null && scale < .55) continue;
      if (!active &&
          scale < .64 &&
          !['stairs', 'lab', 'gate', 'library', 'hall'].contains(n.kind)) {
        continue;
      }
      if (!active && n.kind == 'classroom') {
        text = text.replaceFirst('Classroom ', '');
      }
      final tp = TextPainter(
        text: TextSpan(
          text: text,
          style: TextStyle(
            fontFamily: 'Roboto',
            color: active ? Colors.white : const Color(0xff1e344f),
            fontSize: active ? 12 : 11,
            fontWeight: FontWeight.w700,
          ),
        ),
        textDirection: TextDirection.ltr,
        maxLines: 1,
        ellipsis: '…',
      )..layout(maxWidth: math.max(40, math.min(size.width - 82, 200)));
      final width = tp.width + 14, height = tp.height + 7;
      final x = anchor.dx, y = anchor.dy;
      final gap = active ? 17.0 : 11.0;
      final offsets = [
        Offset(x - width / 2, y - height - gap),
        Offset(x - width / 2, y + gap),
        Offset(x + gap, y - height / 2),
        Offset(x - width - gap, y - height / 2),
        Offset(x - width - gap, y - height - gap),
        Offset(x + gap, y - height - gap),
        Offset(x - width - gap, y + gap),
        Offset(x + gap, y + gap),
      ];
      for (final pos in offsets) {
        if (size.width < width + 8 || size.height < height + 8) break;
        final r = Rect.fromLTWH(
          pos.dx.clamp(4.0, math.max(4.0, size.width - width - 70)),
          pos.dy.clamp(4.0, size.height - height - 4),
          width,
          height,
        );
        if (used.any((other) => r.inflate(2).overlaps(other)) ||
            r.inflate(4).contains(anchor) ||
            reserved.any(r.inflate(2).overlaps)) {
          continue;
        }
        used.add(r);
        labelHits[n.id] = r;
        final rr = RRect.fromRectAndRadius(r, const Radius.circular(6));
        canvas.drawRRect(
          rr.shift(const Offset(0, 1)),
          Paint()..color = const Color(0x230c2848),
        );
        canvas.drawRRect(
          rr,
          Paint()..color = active ? color : const Color(0xfaffffff),
        );
        canvas.drawRRect(
          rr,
          Paint()
            ..style = PaintingStyle.stroke
            ..color = active ? Colors.white : color.withValues(alpha: .48),
        );
        tp.paint(canvas, r.topLeft + const Offset(7, 3));
        break;
      }
      tp.dispose();
    }
  }

  Offset _projectNode(SheetNode node, double z) {
    final pixel = _sheetPixel(SheetPoint(node.x, node.y));
    return _project(pixel.dx, pixel.dy, z);
  }

  Offset _sheetPixel(SheetPoint point) {
    return Offset(
      point.x / sheet.pageWidth * floor.width,
      point.y / sheet.pageHeight * floor.height,
    );
  }

  double _nodeDepth(SheetNode node) {
    final pixel = _sheetPixel(SheetPoint(node.x, node.y));
    return _depth(pixel.dx, pixel.dy, 0);
  }

  double _depth(double px, double py, double z) {
    return floorDepth(
      px: px,
      py: py,
      z: z,
      imageWidth: floor.width.toDouble(),
      imageHeight: floor.height.toDouble(),
      yaw: yaw,
      pitch: pitch,
    );
  }

  Offset _project(double px, double py, double z) {
    return projectFloorPoint(
      px: px,
      py: py,
      z: z,
      imageWidth: floor.width.toDouble(),
      imageHeight: floor.height.toDouble(),
      projection: projection,
      yaw: yaw,
      pitch: pitch,
      scale: scale,
      panX: panX,
      panY: panY,
    );
  }

  Color _shade(Color color, double amount) {
    final argb = color.toARGB32();
    int mix(int channel) => (channel * amount).round().clamp(0, 255);
    return Color.fromARGB(
      255,
      mix((argb >> 16) & 255),
      mix((argb >> 8) & 255),
      mix(argb & 255),
    );
  }

  @override
  bool shouldRepaint(_SheetPainter oldDelegate) {
    return oldDelegate.route != route ||
        oldDelegate.step != step ||
        oldDelegate.projection != projection ||
        oldDelegate.yaw != yaw ||
        oldDelegate.pitch != pitch ||
        oldDelegate.scale != scale ||
        oldDelegate.panX != panX ||
        oldDelegate.panY != panY ||
        oldDelegate.fromId != fromId ||
        oldDelegate.toId != toId ||
        oldDelegate.selectedId != selectedId ||
        oldDelegate.showNodes != showNodes ||
        oldDelegate.showNetwork != showNetwork ||
        oldDelegate.avoidStairs != avoidStairs ||
        oldDelegate.showColor != showColor ||
        oldDelegate.floor != floor;
  }
}

int nodeLevel(SheetNode n) => n.id.startsWith('f1_')
    ? 1
    : n.id.startsWith('f2_')
    ? 2
    : 0;

String placeLabel(SheetNode node, List<SheetNode> nodes) {
  final sameName = nodes.where((other) => other.name == node.name).length;
  if (sameName == 1) return node.name;
  final zone = node.zone.replaceAll('_', ' ');
  final samePlace = nodes
      .where((other) => other.name == node.name && other.zone == node.zone)
      .length;
  if (samePlace == 1) return '${node.name} · $zone';
  final number = RegExp(r'(\d+)$').firstMatch(node.id);
  final index = number == null ? '' : ' ${int.parse(number.group(1)!)}';
  return '${node.name}$index · $zone';
}

class _PlacePickerDialog extends StatefulWidget {
  const _PlacePickerDialog({
    required this.title,
    required this.nodes,
    required this.selectedId,
  });

  final String title;
  final List<SheetNode> nodes;
  final String? selectedId;

  @override
  State<_PlacePickerDialog> createState() => _PlacePickerDialogState();
}

class _PlacePickerDialogState extends State<_PlacePickerDialog> {
  String _query = '';
  int? _filter;

  @override
  Widget build(BuildContext context) {
    final palette = context.palette;
    final matches =
        [
          for (final node in widget.nodes)
            if (_matches(node)) node,
        ]..sort(
          (a, b) => placeLabel(
            a,
            widget.nodes,
          ).toLowerCase().compareTo(placeLabel(b, widget.nodes).toLowerCase()),
        );
    return Dialog(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 440, maxHeight: 520),
        child: Padding(
          padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
          child: Column(
            children: [
              Text(
                widget.title,
                style: AppTextStyles.title.copyWith(fontSize: 18),
              ),
              const SizedBox(height: 12),
              TextField(
                key: const Key('nav-place-search'),
                autofocus: true,
                decoration: InputDecoration(
                  hintText: 'Search places',
                  prefixIcon: const Icon(Icons.search),
                  isDense: true,
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(AppRadius.control),
                  ),
                ),
                onChanged: (value) => setState(() => _query = value.trim()),
              ),
              SizedBox(
                height: 46,
                child: ListView(
                  scrollDirection: Axis.horizontal,
                  children: [
                    for (int i = -1; i < 3; i++)
                      Padding(
                        padding: const EdgeInsets.only(right: 5),
                        child: ChoiceChip(
                          key: ValueKey('filter-$i'),
                          visualDensity: VisualDensity.compact,
                          showCheckmark: false,
                          label: Text(i < 0 ? 'All' : levelNames[i]),
                          selected: (_filter ?? -1) == i,
                          onSelected: (_) =>
                              setState(() => _filter = i < 0 ? null : i),
                        ),
                      ),
                  ],
                ),
              ),
              Expanded(
                child: matches.isEmpty
                    ? Center(
                        child: Text(
                          'No places match that search.',
                          style: AppTextStyles.body.copyWith(
                            color: palette.muted,
                          ),
                        ),
                      )
                    : ListView.builder(
                        itemCount: matches.length,
                        itemBuilder: (context, index) {
                          final node = matches[index];
                          final floor = nodeLevel(node);
                          return ListTile(
                            key: ValueKey('place-${node.id}'),
                            selected: node.id == widget.selectedId,
                            title: Text(placeLabel(node, widget.nodes)),
                            subtitle: Text(
                              '${levelNames[floor]} floor · ${node.kind.replaceAll("_", " ")}',
                            ),
                            leading: CircleAvatar(
                              backgroundColor: sheetKindColor(node.kind)
                                  .withValues(alpha: .1),
                              child: Text(
                                ['G', '1', '2'][floor],
                                style: TextStyle(
                                  color: sheetKindColor(node.kind),
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                            ),
                            onTap: () => Navigator.pop(context, node.id),
                          );
                        },
                      ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  bool _matches(SheetNode node) {
    final f = nodeLevel(node);
    if (_filter != null && f != _filter) return false;
    if (_query.isEmpty) return true;
    final haystack =
        '${placeLabel(node, widget.nodes)} ${node.kind} ${node.zone} ${levelNames[f]} floor L$f ${node.id}'
            .toLowerCase()
            .replaceAll('_', ' ');
    return _query.toLowerCase().split(RegExp(r'\s+')).every(haystack.contains);
  }
}

class _DirectionsSheet extends StatelessWidget {
  const _DirectionsSheet({
    required this.title,
    required this.summary,
    required this.steps,
    required this.currentStep,
    required this.onStep,
    required this.speaking,
    required this.onVoice,
  });

  final String title;
  final String summary;
  final List<WalkStep> steps;
  final int currentStep;
  final ValueChanged<int> onStep;
  final ValueNotifier<bool> speaking;
  final Future<void> Function() onVoice;

  @override
  Widget build(BuildContext context) {
    final palette = context.palette;
    final screenHeight = MediaQuery.sizeOf(context).height;
    final height = screenHeight * (screenHeight < 480 ? .85 : .72);
    return SizedBox(
      height: height,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(20, 0, 20, 8),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                  style: AppTextStyles.title.copyWith(fontSize: 18),
                ),
                const SizedBox(height: 4),
                Text(
                  summary,
                  style: AppTextStyles.body.copyWith(color: palette.muted),
                ),
                const SizedBox(height: 12),
                ValueListenableBuilder<bool>(
                  valueListenable: speaking,
                  builder: (context, isSpeaking, _) {
                    return FilledButton.icon(
                      key: const Key('nav-sheet-voice'),
                      onPressed: onVoice,
                      icon: Icon(
                        isSpeaking
                            ? Icons.stop_circle_outlined
                            : Icons.volume_up_outlined,
                      ),
                      label: Text(
                        isSpeaking ? 'Stop voice' : 'Voice directions',
                      ),
                    );
                  },
                ),
              ],
            ),
          ),
          Expanded(
            child: ListView.separated(
              padding: const EdgeInsets.only(bottom: 16),
              itemCount: steps.length,
              separatorBuilder: (context, index) =>
                  Divider(height: 1, color: palette.line),
              itemBuilder: (context, index) {
                final step = steps[index];
                final first =
                    index == 0 || steps[index - 1].level != step.level;
                final landing =
                    step.maneuver == WalkManeuver.stairs && first && index > 0;
                return Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    if (first)
                      Padding(
                        padding: const EdgeInsets.fromLTRB(18, 14, 18, 6),
                        child: Text(
                          '${levelNames[step.level]} floor${landing ? " · Stair landing" : ""}',
                          style: AppTextStyles.label.copyWith(
                            color: AppColors.primary,
                          ),
                        ),
                      ),
                    ListTile(
                      key: ValueKey('direction-$index'),
                      selected: currentStep == index,
                      selectedTileColor: AppColors.primary.withValues(
                        alpha: .08,
                      ),
                      onTap: () => onStep(index),
                      trailing: Icon(
                        maneuverIcon(step.maneuver),
                        color: step.maneuver == WalkManeuver.stairs
                            ? const Color(0xffb96215)
                            : palette.muted,
                      ),
                      leading: CircleAvatar(
                        backgroundColor: AppColors.primary.withValues(
                          alpha: 0.1,
                        ),
                        child: Text('${index + 1}'),
                      ),
                      title: Text(step.action, style: AppTextStyles.label),
                      subtitle: step.detail.isEmpty
                          ? null
                          : Text(
                              step.detail,
                              style: AppTextStyles.body.copyWith(
                                color: palette.muted,
                                fontSize: 14,
                              ),
                            ),
                    ),
                  ],
                );
              },
            ),
          ),
        ],
      ),
    );
  }
}

IconData maneuverIcon(WalkManeuver maneuver) => switch (maneuver) {
  WalkManeuver.straight => Icons.straight,
  WalkManeuver.left => Icons.turn_left,
  WalkManeuver.right => Icons.turn_right,
  WalkManeuver.turnAround => Icons.u_turn_left,
  WalkManeuver.stairs => Icons.stairs_rounded,
  WalkManeuver.arrive => Icons.flag_outlined,
};
