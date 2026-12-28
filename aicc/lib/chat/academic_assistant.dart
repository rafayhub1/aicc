import '../core/academics.dart';
import '../models/chat_message.dart';
import '../models/course.dart';
import '../models/student.dart';
import '../services/api_service.dart';

/// Only the semester and personal goal are remembered. Always read current
/// records again, even when a student resumes a conversation from history.
class AcademicAssistant {
  AcademicAssistant(this.api);
  final ApiService api;
  static final _counts = RegExp(
    r'^(?:(?:i |i’ve |i have )?(?:attended|made|was present for) )?(\d{1,4})\s*(?:/|out of|of)\s*(\d{1,4})(?: classes| lectures)?[.!?]?$',
  );
  static final _code = RegExp(r'\b[a-z]{2,5}[- ]?\d{3,4}\b');
  static final _term = RegExp(r'\bsem(?:ester)?\s*(\d+)\b');
  static final _goal = RegExp(
    r'\b(?:goal|target|aim)(?: for)?(?: is| of| to)?\s*(\d{1,3})\s*%?',
  );
  static final _below = RegExp(r'\b(?:below|under|less than)\s*(\d{1,3})');
  static final _memory = RegExp(r'^academic:(\d+):(\d+)$');
  static final _policy = RegExp(
    r'\b(policy|rules?|minimum|required|calculated|exemption|leave|deadline|withdraw|probation|scholarship|how is my (?:c?gpa|attendance) calculated)\b',
  );
  static final _follow = RegExp(
    r"^(?:and |what about |how about |which |show |compare |any |can i |what should i |how can i |how do i |do i |am i |is (?:it|that) |the |make |give me )*(?:my |a |ones? |courses? |are |is |was |at |the |in |for |it |that |do |them )*(?:below|under|above|highest|lowest|worst|best|risk|safe|short|improve|focus|plan|average|goal|target|last semester|previous semester|current semester|this semester|skip|miss|enough|next|do next|behind)\b",
  );

  Future<({String text, String source})?> reply(
    String raw,
    Student? student,
    List<ChatMessage> history, {
    required bool personal,
  }) async {
    final q = raw.trim().toLowerCase().replaceAll(RegExp(r'\s+'), ' ');
    bool has(String pattern) => RegExp(pattern).hasMatch(q);
    if (_policy.hasMatch(q) ||
        has(
          r'\b(library|hostels?|transcript|challan|roll number slip|teacher|directions|registrar|cafe)\b',
        )) {
      return null;
    }
    final last = history.reversed.where((m) => !m.isUser).firstOrNull;
    final continuing = _memory.hasMatch(last?.source ?? '');
    final goalMatch = _goal.firstMatch(q);
    final semesterMatch = _term.firstMatch(q);
    final code = _code.firstMatch(q)?[0]?.replaceAll(RegExp('[- ]'), '');
    final counts = _counts.firstMatch(q);
    final explicit =
        personal ||
        (counts != null && q.contains("attended")) ||
        has(r"\bhow many (classes|lectures) can i (miss|skip)\b") ||
        code != null ||
        goalMatch != null ||
        has(
          r'\b(my (?:section|timetable|schedule|results?|grades?|marks|study plan|academic progress|attendance|current semester|department)|study plan|attendance (?:for|in)|courses? (?:am i|do i)|am i (?:short|at risk)|which semester am i|my goal)\b',
        ) ||
        (semesterMatch != null && has(r'\b(attendance|courses?|subjects?)\b'));
    final follow =
        continuing &&
        (counts != null ||
            _follow.hasMatch(q) ||
            semesterMatch != null ||
            has(
              r'\b(at risk|study next|which ones|how am i doing|what should i do|which should i prioritize|how many (?:classes|lectures)|can i still|compare semesters|forget my goal|reset my goal)\b',
            ) ||
            q.startsWith('what about ') ||
            q.startsWith('how about '));
    if (!explicit && !follow) return null;
    if (student == null) {
      return (
        text: 'Sign in to see your own courses and attendance.',
        source: 'signin',
      );
    }

    final remembered = history.reversed
        .where((m) => !m.isUser)
        .map((m) => _memory.firstMatch(m.source ?? ''))
        .whereType<RegExpMatch>()
        .firstOrNull;
    var goal = int.tryParse(remembered?[2] ?? '') ?? 80;
    final current = student.semester;
    var term = continuing && !has(r'\b(this|current) semester\b')
        ? int.tryParse(remembered?[1] ?? '') ?? current
        : current;
    if (semesterMatch != null) term = int.tryParse(semesterMatch[1]!) ?? 0;
    if (has(r'\b(previous|last) semester\b')) term = current - 1;
    ({String text, String source}) say(String text) => (
      text: text,
      source: 'academic:${term.clamp(1, current < 1 ? 1 : current)}:$goal',
    );
    if (has(r'\b(reset|forget) my goal\b')) {
      goal = 80;
      return say(
        'I’ve cleared your custom target for this chat. I’ll use the handbook’s 80% benchmark.',
      );
    }
    if (goalMatch != null) {
      final value = int.parse(goalMatch[1]!);
      if (value < 80 || value > 100) {
        return say(
          'Choose an attendance target from 80% to 100%. The usual handbook requirement is 80% per course.',
        );
      }
      goal = value;
      return say(
        'I’ll use $goal% as your attendance target in this chat. The handbook benchmark is still 80%. Ask “Which ones are below my goal?”',
      );
    }
    if (has(r'\bmy goal\b') && !has(r'below|under|above|reach|behind')) {
      return say(
        'Your attendance target in this chat is $goal%. To change it, say “Set my target to 90%”.',
      );
    }
    if (has(
      r'\b(schedule|timetable|when|next class|marks?|grades?|results?|sgpa|semester gpa)\b',
    )) {
      return say(
        'AICC has your course list, attendance and overall CGPA. I can’t verify class times or individual grades here. Check your department timetable or result card.',
      );
    }
    // Use user-supplied counts only. A rounded percentage cannot recover
    // the number of lectures delivered or the number still scheduled.
    if (counts != null) {
      final attended = int.parse(counts[1]!);
      final total = int.parse(counts[2]!);
      if (total == 0 || attended > total) {
        return say(
          'Please check those counts. Use attended classes first, then the total, for example 17 out of 20.',
        );
      }
      final percent = (100 * attended / total).toStringAsFixed(1);
      final shortfall = goal * total - 100 * attended;
      final introduction =
          'Using your counts, $attended out of $total is $percent%.';
      if (shortfall <= 0) {
        final margin = (100 * attended) ~/ goal - total;
        return say(
          '$introduction You meet your $goal% target. If you missed the next class, you’d be at ${(100 * attended / (total + 1)).toStringAsFixed(1)}%.\n\nYour margin is $margin consecutive ${margin == 1 ? "absence" : "absences"} at equal class weight. Confirm the official count before making plans.',
        );
      }
      if (goal == 100) {
        return say(
          '$introduction Once you’ve missed a class you can’t return to exactly 100% by adding more classes. Try a lower target.',
        );
      }
      final needed = (shortfall / (100 - goal)).ceil();
      return say(
        '$introduction To reach $goal%, attend the next $needed ${needed == 1 ? "class" : "classes"} in a row. That assumes equal weighting and enough classes left. Confirm with your instructor.',
      );
    }
    if (has(r'\b(miss|skip|how many classes|how many lectures)\b')) {
      return say(
        'I need your class counts because the record only has percentages. How many classes did you attend out of the total? Try “17 out of 20”.',
      );
    }
    final cgpa = has(r'\bc?gpa\b|سی جی پی');
    final profile =
        'You’re in ${student.department}, semester $current, section ${student.section}.';
    final points =
        'Your overall CGPA is ${student.cgpaOverall.toStringAsFixed(2)}.';
    if (!has(
          r'attendance|courses?|subjects?|hazri|حاضری|plan|risk|below|under|compare|lowest|highest',
        ) &&
        code == null) {
      if (cgpa) return say(points);
      if (has(
        r'my (?:semester|section|class|current semester|department)|which semester am i',
      )) {
        return say(profile);
      }
    }
    if (term < 1 || term > current || term > 4) {
      term = current;
      return say(
        '$profile I can only check recorded semesters up to your current one.',
      );
    }
    final threshold = int.tryParse(_below.firstMatch(q)?[1] ?? '') ?? goal;
    if (threshold > 100) {
      return say('A percentage can’t exceed 100%. What cutoff should I use?');
    }
    Future<List<Course>> load(int n) async =>
        coursesForSemester(await api.getCourses(student.id, semester: n), n);
    final rows = await load(term);
    if (rows.isEmpty) {
      return say(
        'I found no courses for semester $term. Check your AICC record with the department.',
      );
    }
    rows.sort((a, b) => a.attendancePercent.compareTo(b.attendancePercent));
    String pct(double n) => '${n.toStringAsFixed(1)}%';
    String line(Course c) =>
        '${c.courseName} (${c.courseCode}) · ${pct(c.attendancePercent)}';
    final average = averageAttendance(rows)!;
    if (has(r'\bcompare\b')) {
      final other = term == current ? current - 1 : current;
      if (other < 1) return say('I only have one semester to compare so far.');
      final then = averageAttendance(await load(other));
      if (then == null) {
        return say(
          'Semester $term averages ${pct(average)}. I found no courses for semester $other.',
        );
      }
      final change = average - then;
      return say(
        'Semester $term averages ${pct(average)} and semester $other averages ${pct(then)}. The difference is ${change.abs().toStringAsFixed(1)} percentage points.',
      );
    }
    final focused = rows.where((c) {
      if (code != null) {
        return c.courseCode.toLowerCase().replaceAll(RegExp('[- ]'), '') ==
            code;
      }
      final name = c.courseName.toLowerCase();
      return name.isNotEmpty &&
          (q.contains(name) ||
              name
                  .split(' ')
                  .any(
                    (word) =>
                        word.length >= 5 &&
                        RegExp('\\b${RegExp.escape(word)}\\b').hasMatch(q),
                  ));
    }).toList();
    if (code != null && focused.isEmpty) {
      return say(
        'I couldn’t find ${code.toUpperCase()} in semester $term. Ask for my courses to check the code.',
      );
    }
    if (focused.isEmpty &&
        !explicit &&
        (q.startsWith('what about ') || q.startsWith('how about ')) &&
        !_follow.hasMatch(q) &&
        semesterMatch == null) {
      return null;
    }
    final advising = has(
      r'\b(plan|focus|improve|do next|study next|reach|prioritize|what should i do)\b',
    );
    if (continuing &&
        focused.isEmpty &&
        (advising || has(r'\b(it|that course|that one)\b')) &&
        semesterMatch == null &&
        !has(r'\b(all|semester|courses|subjects)\b')) {
      // A follow-up to a single course should stay on that course. Only
      // resolve its code against the fresh record, never reuse the old score.
      final previous = rows
          .where((c) => last!.content.contains('(${c.courseCode})'))
          .toList();
      if (previous.length == 1) focused.add(previous.single);
    }
    final list = focused.isEmpty ? rows : focused;
    final low = list.first;
    final gap = goal - low.attendancePercent;
    final advice = gap > 0
        ? '${gap.toStringAsFixed(1)} percentage points below your $goal% target.'
        : 'At or above your $goal% target.';
    if (advising) {
      final second = list.length > 1 ? list[1].courseName : low.courseName;
      return say(
        'Start with ${line(low)}. $advice\n\nToday • Spend 25 minutes reviewing the last lecture and write down two questions.\nTomorrow • Try one practice problem in $second without notes.\nNext class • Attend ${low.courseName} and ask the instructor about any missed work.\n\nI’m prioritizing by attendance. I don’t have your marks.',
      );
    }
    if (has(r'\b(highest|best)\b')) {
      return say('Highest in semester $term\n${line(list.last)}');
    }
    if (has(r'\b(lowest|worst)\b') || focused.length == 1) {
      return say('Semester $term · ${line(low)}\n$advice');
    }
    final filter = has(
      r'\b(below|under|less than|short|risk|safe|behind|enough)\b',
    );
    final shown = filter
        ? list.where((c) => c.attendancePercent < threshold).toList()
        : list;
    if (shown.isEmpty) {
      return say(
        'Every recorded course in semester $term is at or above $threshold%. Your lowest is ${line(low)}.',
      );
    }
    final summary = filter
        ? '${shown.length} of ${list.length} below $threshold%'
        : 'Average ${pct(average)}';
    final details = shown.map((c) => '• ${line(c)}').join('\n');
    final note = low.attendancePercent < 80
        ? '${low.courseName} is below the usual 80% requirement. Check your record with your instructor.'
        : 'Lowest attendance meets the usual 80% benchmark.';
    return say(
      '${cgpa ? "$points\n" : ""}Semester $term · $summary\n$details\n\n$note',
    );
  }
}
