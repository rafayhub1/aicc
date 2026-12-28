import 'academic_assistant.dart';
import '../core/formatters.dart';
import '../models/chat_message.dart';
import '../models/faculty.dart';
import '../models/place.dart';
import '../models/student.dart';
import '../models/student_document.dart';
import '../services/api_service.dart';
import '../services/faculty_search.dart';
import 'intent.dart';
import 'knowledge_base.dart';

class ChatAction {
  const ChatAction({required this.label, required this.url});

  final String label;
  final String url;
}

class ChatReply {
  const ChatReply(
    this.text, {
    this.action,
    this.placeIds = const [],
    this.source,
  });

  final String text;
  final ChatAction? action;
  final List<String> placeIds;
  final String? source;
}

class ChatEngine {
  ChatEngine({
    required this.api,
    required this.facultyLoader,
    required this.placesLoader,
  });

  final ApiService api;
  final Future<List<Faculty>> Function() facultyLoader;
  final Future<List<CampusPlace>> Function() placesLoader;

  Future<ChatReply> respond({
    required String text,
    required Student? student,
    List<ChatMessage> history = const [],
  }) async {
    final quick = classifyIntent(text);
    final academic = await AcademicAssistant(api).reply(
      text,
      student,
      history,
      personal: quick.kind == ChatIntentKind.academics,
    );
    if (academic != null) {
      return ChatReply(academic.text, source: academic.source);
    }
    final q = text.trim().toLowerCase();
    const destinations = {
      'senior computer lab': 'f2_computer',
      'junior computer lab': 'f1_computer',
      'art room': 'f1_art',
      'second floor physics lab': 'f2_art',
    };
    for (final entry in destinations.entries) {
      if (q.contains(entry.key) &&
          (q == entry.key ||
              RegExp(
                r'\b(where|navigate|take me|find|directions|reach|route|kahan)\b',
              ).hasMatch(q))) {
        final level = entry.value.startsWith('f2') ? 'second' : 'first';
        return ChatReply(
          'The ${entry.key} is on the $level floor. Choose your starting point to see the route. Upper-floor paths are provisional.',
          source: 'router',
          action: ChatAction(
            label: 'Show route',
            url: 'aicc:map/${entry.value}',
          ),
        );
      }
    }
    final places =
        quick.kind == ChatIntentKind.unknown || quick.kind == ChatIntentKind.faq
        ? await placesLoader()
        : <CampusPlace>[];
    final intent = classifyIntent(text, places: places);
    switch (intent.kind) {
      case ChatIntentKind.greeting:
        final name = student == null ? 'there' : firstName(student.name);
        final offer =
            _greetingOffers[text.trim().length % _greetingOffers.length];
        return ChatReply('Hello $name. $offer');
      case ChatIntentKind.faq:
      case ChatIntentKind.unknown:
        return _groundedReply(text, intent, history);
      case ChatIntentKind.feeChallan:
        return _documentReply(
          student: student,
          docType: 'fee_challan',
          readyLabel: 'View fee challan',
          noun: 'fee challan',
        );
      case ChatIntentKind.rollSlip:
        return _documentReply(
          student: student,
          docType: 'roll_number_slip',
          readyLabel: 'View roll number slip',
          noun: 'roll number slip',
        );
      case ChatIntentKind.academics:
        return _groundedReply(text, intent, history);
      case ChatIntentKind.faculty:
        return _facultyReply(text);
      case ChatIntentKind.navigation:
        return _navigationReply(intent.placeId, places);
    }
  }

  ChatReply _navigationReply(String? placeId, List<CampusPlace> places) {
    CampusPlace? place;
    for (final item in places) {
      if (item.id == placeId) place = item;
    }
    if (place == null) {
      return const ChatReply(
        'I could not find that place on the campus map.',
        source: 'router',
      );
    }
    final where = place.placeLabel.isEmpty
        ? ''
        : ' It is at ${place.placeLabel}.';
    return ChatReply(
      'Here is ${place.name}.$where',
      placeIds: [place.id],
      source: 'router',
    );
  }

  Future<ChatReply> _groundedReply(
    String text,
    ClassifiedIntent intent,
    List<ChatMessage> history,
  ) async {
    try {
      // Only completed handbook exchanges belong in the server context.
      // Omit personal questions, course records, contact details and document links.
      final turns = <({String role, String content})>[];
      for (var i = 1; i < history.length; i++) {
        final user = history[i - 1], answer = history[i];
        if (user.isUser &&
            !answer.isUser &&
            answer.source == 'rag' &&
            user.sessionId == answer.sessionId &&
            user.userId == answer.userId) {
          turns.add((role: 'user', content: user.content));
          turns.add((role: 'assistant', content: answer.content));
        }
      }
      final answer = await api.askAssistant(text, turns);
      if (answer.text.trim().isNotEmpty || answer.placeIds.isNotEmpty) {
        return ChatReply(
          answer.text.trim(),
          placeIds: answer.placeIds,
          source: 'rag',
        );
      }
    } catch (_) {}
    final local = intent.faqAnswer ?? matchKnowledge(text.toLowerCase());
    return ChatReply(
      local ?? 'I couldn’t reach the handbook. Try again shortly or ask about your record.',
      source: 'offline',
    );
  }

  Future<ChatReply> _documentReply({
    required Student? student,
    required String docType,
    required String readyLabel,
    required String noun,
  }) async {
    if (student == null) {
      return const ChatReply(
        'Sign in with a university registration number so I can look up your documents.',
      );
    }
    final documents = await api.getDocuments(student.id);
    StudentDocument? match;
    for (final document in documents) {
      if (document.docType == docType) {
        match = document;
        break;
      }
    }
    if (match == null) {
      return ChatReply('I could not find a $noun on your record yet.');
    }
    if (!match.isReady) {
      return ChatReply(
        'Your $noun is still pending. I will be able to open it once the office marks it ready.',
      );
    }
    return ChatReply(
      'Your $noun is ready.',
      action: ChatAction(
        label: readyLabel,
        url: match.resolvedUrl(api.baseUrl, student.id),
      ),
    );
  }

  Future<ChatReply> _facultyReply(String text) async {
    final people = await facultyLoader();
    if (people.isEmpty) {
      return const ChatReply(
        'Teacher records are not loaded yet. Ask again after the faculty list is added.',
      );
    }
    final tokens = _nameTokens(text);
    if (tokens.isEmpty) {
      final available = people
          .where((person) => person.currentStatus == 'In Office')
          .take(5)
          .toList();
      if (available.isEmpty) {
        return const ChatReply(
          'Tell me the teacher\'s name, for example "Where is Dr. Hamza Qureshi?"',
        );
      }
      final lines = available
          .map(
            (person) =>
                '• ${person.fullName} — ${person.officeRoom}, ${person.officeBuilding}',
          )
          .join('\n');
      return ChatReply(
        'These teachers are in their offices right now:\n$lines',
      );
    }

    final matches = filterFaculty(people, query: tokens.join(' '));
    if (matches.isEmpty) {
      return ChatReply(
        'I could not find a teacher matching "${tokens.join(' ')}". Try the full name from Teacher Tracking.',
      );
    }
    if (matches.length > 3) {
      final lines = matches
          .take(6)
          .map((person) => '• ${person.fullName} (${person.department})')
          .join('\n');
      return ChatReply(
        'I found several people. Which one do you mean?\n$lines',
      );
    }
    if (matches.length > 1) {
      final lines = matches.map(_facultySummary).join('\n\n');
      return ChatReply(lines);
    }
    return ChatReply(_facultySummary(matches.first));
  }

  String _facultySummary(Faculty person) {
    final days = person.daysOff.join(', ');
    return '${person.fullName} is ${person.currentStatus}. '
        '${person.designation}, ${departmentLabel(person.department)}. '
        'Subjects: ${person.subjects.join(', ')}. '
        'Classes: ${person.classSchedule}. '
        'Consultation: ${person.consultationHours}. '
        'Off: $days. '
        'Office: ${person.officeRoom}, ${person.officeBuilding}. '
        'Email ${person.email}, phone ${person.phone}.';
  }

  List<String> _nameTokens(String text) {
    const stop = {
      'where',
      'is',
      'the',
      'my',
      'a',
      'an',
      'teacher',
      'teachers',
      'faculty',
      'professor',
      'instructor',
      'sir',
      'madam',
      'miss',
      'ms',
      'mr',
      'dr',
      'dr.',
      'available',
      'availability',
      'office',
      'who',
      'teaches',
      'teach',
      'teaching',
      'class',
      'in',
      'of',
      'for',
      'me',
      'can',
      'you',
      'find',
      'show',
      'status',
      'what',
      'whats',
      'now',
      'right',
      'please',
      'tell',
      'about',
      'consultation',
      'hours',
    };
    return text
        .toLowerCase()
        .replaceAll(RegExp(r'[^a-z\s]'), ' ')
        .split(RegExp(r'\s+'))
        .where((token) => token.length > 2 && !stop.contains(token))
        .toList();
  }
}

const _greetingOffers = [
  'How may I be of assistance?',
  'What would you like to know?',
  'How can I help you?',
];
