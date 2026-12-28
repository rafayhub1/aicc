import 'package:aicc/chat/chat_engine.dart';
import 'package:aicc/models/chat_message.dart';
import 'package:aicc/models/course.dart';
import 'package:aicc/models/student.dart';
import 'package:aicc/services/api_service.dart';
import 'package:flutter_test/flutter_test.dart';

class Records implements ApiService {
  final sent = <String>[];
  double database = 77;
  @override
  Future<List<Course>> getCourses(String studentId, {int? semester}) async {
    expect(studentId, 'a');
    Course course(String name, String code, double score) => Course(
      id: code,
      courseName: name,
      courseCode: code,
      attendancePercent: score,
      semester: semester!,
    );
    return switch (semester) {
      3 => [
        course('Computer Networks', 'CSC303', 93),
        course('Database Systems', 'CSC302', database),
      ],
      2 => [course('Linear Algebra', 'MTH204', 87)],
      _ => <Course>[],
    };
  }

  @override
  Future<AssistantAnswer> askAssistant(
    String text,
    List<({String role, String content})> history,
  ) async {
    sent.addAll(history.map((m) => m.content));
    return const AssistantAnswer('Library answer', ['library']);
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

void main() {
  const student = Student(
    id: 'a',
    name: 'Test Student',
    registrationNumber: 'TEST',
    department: 'CS',
    semester: 3,
    section: 'B',
    cgpaOverall: 3.5,
  );
  late Records api;
  late ChatEngine engine;
  final history = <ChatMessage>[];
  Future<ChatReply> ask(String text) async {
    final reply = await engine.respond(
      text: text,
      student: student,
      history: history,
    );
    void save(String role, String body, String? source) => history.add(
      ChatMessage(
        id: history.length.toString(),
        sessionId: 's',
        userId: 'u',
        role: role,
        content: body,
        source: source,
        createdAt: DateTime.now(),
      ),
    );
    save('user', text, null);
    save('assistant', reply.text, reply.source);
    return reply;
  }

  setUp(() {
    history.clear();
    api = Records();
    engine = ChatEngine(
      api: api,
      placesLoader: () async => [],
      facultyLoader: () async => [],
    );
  });
  test(
    'goal and course focus are scoped to a chat and records are refreshed',
    () async {
      expect((await ask('What is my attendance?')).text, contains('85.0%'));
      expect(
        (await ask('Which ones are below 80%?')).text,
        isNot(contains('CSC303')),
      );
      expect((await ask('Which is lowest?')).text, contains('CSC302'));
      expect((await ask('What about CSC303?')).text, contains('93.0%'));
      expect((await ask('Set my target to 90%')).text, contains('90%'));
      api.database = 86;
      expect(
        (await ask('Which ones are below my goal?')).text,
        contains('86.0%'),
      );
      expect(
        (await ask('Make a study plan')).text,
        contains('Database Systems'),
      );
      expect((await ask('What is my goal?')).text, contains('90%'));
      history.clear();
      expect((await ask('What is my goal?')).text, contains('80%'));
    },
  );
  test('semester, CGPA and missing information use distinct replies', () async {
    expect((await ask('What is my semester?')).text, contains('semester 3'));
    expect((await ask('my CGPA')).text, contains('3.50'));
    expect((await ask('my class schedule')).text, contains('can’t verify'));
    expect((await ask('my attendance')).text, contains('Semester 3'));
    expect((await ask('Compare semesters')).text, contains('87.0%'));
    expect(
      (await ask('What about last semester?')).text,
      contains('Linear Algebra'),
    );
    expect((await ask('Which is lowest?')).text, contains('MTH204'));
    expect((await ask('What about semester 1?')).text, contains('no courses'));
    expect(
      (await ask('Show my courses for semester 3')).text,
      contains('Database Systems'),
    );
    expect(
      (await ask('How many classes can I miss?')).text,
      contains('counts'),
    );
    expect((await ask('CSC999')).text, contains('couldn’t find'));
  });
  test('only prior handbook pairs go to the handbook service', () async {
    await ask('my attendance');
    await ask('my CGPA');
    await ask('where is the library?');
    await ask('what about Sundays?');
    expect(api.sent, ['where is the library?', 'Library answer']);
    expect((await ask('What is the attendance policy?')).source, 'rag');
  });
  test(
    'upper floor place opens a route, and no student means no academic lookup',
    () async {
      expect(
        (await ask('take me to senior computer lab')).action?.url,
        'aicc:map/f2_computer',
      );
      expect(
        (await engine.respond(text: 'my attendance', student: null)).source,
        'signin',
      );
    },
  );
  test(
    'attendance planning asks for raw counts and handles boundary cases',
    () async {
      expect(
        (await ask('How many classes can I miss?')).text,
        contains('counts'),
      );
      expect((await ask('17 out of 20')).text, contains('1 consecutive'));
      expect(
        (await ask('I attended 15 out of 20')).text,
        contains('next 5 classes'),
      );
      expect((await ask('21/20')).text, contains('check those counts'));
      await ask('Set my target to 100%');
      expect((await ask('9/10')).text, contains('exactly 100%'));
      expect((await ask('10/10')).text, contains('0 consecutive'));
    },
  );
  test(
    'advice about one course remembers it, even if another is lower',
    () async {
      await ask('How is my attendance for CSC303?');
      final advice = await ask('How do I improve it?');
      expect(advice.text, contains('Computer Networks'));
      expect(advice.text, isNot(contains('Database Systems')));
    },
  );
}
