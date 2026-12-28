import '../models/place.dart';
import '../services/place_search.dart';
import 'knowledge_base.dart';

enum ChatIntentKind {
  greeting,
  faq,
  feeChallan,
  rollSlip,
  academics,
  faculty,
  navigation,
  unknown,
}

class ClassifiedIntent {
  const ClassifiedIntent(this.kind, {this.faqAnswer, this.placeId});

  final ChatIntentKind kind;
  final String? faqAnswer;
  final String? placeId;
}

const suggestedQuestions = [
  'Show my fee challan',
  'Open my roll number slip',
  'What is my attendance?',
  'Where is the library?',
  'Navigate to the cafe',
  'Where is Dr. Hamza Qureshi?',
  'What is the attendance policy?',
];

ClassifiedIntent classifyIntent(
  String raw, {
  List<CampusPlace> places = const [],
}) {
  final text = raw.trim().toLowerCase().replaceAll(RegExp(r'\s+'), ' ');
  if (text.isEmpty) {
    return const ClassifiedIntent(ChatIntentKind.unknown);
  }

  if (_isGreeting(text)) {
    return const ClassifiedIntent(ChatIntentKind.greeting);
  }

  if (_containsAny(text, [
    'fee challan',
    'challan',
    'fee voucher',
    'show my fee',
  ])) {
    return const ClassifiedIntent(ChatIntentKind.feeChallan);
  }
  if (_containsAny(text, [
    'roll slip',
    'roll number slip',
    'roll-number',
    'admit card',
  ])) {
    return const ClassifiedIntent(ChatIntentKind.rollSlip);
  }

  if (_isFaculty(text)) {
    return const ClassifiedIntent(ChatIntentKind.faculty);
  }

  if (_isAcademics(text) && !_isPolicy(text)) {
    return const ClassifiedIntent(ChatIntentKind.academics);
  }

  final place = matchPlace(text, places);
  if (place != null) {
    return ClassifiedIntent(ChatIntentKind.navigation, placeId: place.id);
  }

  final faq = matchKnowledge(text);
  if (faq != null) return ClassifiedIntent(ChatIntentKind.faq, faqAnswer: faq);

  if (_isAcademics(text) && !_isPolicy(text)) {
    return const ClassifiedIntent(ChatIntentKind.academics);
  }

  return const ClassifiedIntent(ChatIntentKind.unknown);
}

bool _isGreeting(String text) {
  var cleaned = text
      .replaceAll(RegExp("[!?,.']"), '')
      .replaceAll(RegExp(r'\s+'), ' ')
      .trim();
  for (final extra in const [' there', ' aicc']) {
    if (cleaned.endsWith(extra)) {
      cleaned = cleaned.substring(0, cleaned.length - extra.length).trim();
    }
  }
  const greetings = {
    'hi',
    'hii',
    'hiii',
    'hey',
    'heyy',
    'hello',
    'helloo',
    'helo',
    'yo',
    'howdy',
    'salam',
    'salaam',
    'aoa',
    'assalam',
    'assalamualaikum',
    'assalamu alaikum',
    'assalam o alaikum',
    'asalamualaikum',
    'good morning',
    'good afternoon',
    'good evening',
    'good night',
  };
  return greetings.contains(cleaned);
}

bool _isPolicy(String text) {
  return _containsAny(text, [
    'policy',
    'rule',
    'required',
    'minimum',
    'calculated',
    'deadline',
  ]);
}

bool _isFaculty(String text) {
  return _containsAny(text, [
    'teacher',
    'faculty',
    'professor',
    'instructor',
    'sir ',
    'madam',
    'dr ',
    'dr.',
    'who teaches',
    'consultation',
  ]);
}

bool _isAcademics(String text) {
  final personal = _containsAny(text, [
    'my attendance',
    'my course',
    'my courses',
    'my subject',
    'my subjects',
    'my cgpa',
    'my gpa',
    'my class',
    'my semester',
    'mera cgpa',
    'meri cgpa',
    'mera gpa',
    'meri gpa',
    'meri hazri',
    'mera hazri',
    'meri attendance',
    'mera attendance',
    'میری حاضری',
    'میرا سی جی پی',
  ]);
  if (!personal) return false;
  return !_containsAny(text, [
    'chahiye',
    'zaroori',
    'policy',
    'required',
    'minimum',
    'چاہیے',
    'ضروری',
  ]);
}

bool _containsAny(String text, List<String> needles) {
  for (final needle in needles) {
    if (text.contains(needle)) return true;
  }
  return false;
}
