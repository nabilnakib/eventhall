import 'dart:convert';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:http/http.dart' as http;

/// Override with --dart-define=API_URL=... (Android emulator: http://10.0.2.2:8000/api/v1).
const apiUrl = String.fromEnvironment('API_URL', defaultValue: 'http://localhost:8000/api/v1');
const _timeout = Duration(seconds: 10);

class Space {
  Space.fromJson(Map<String, dynamic> j)
      : name = j['name'] as String,
        description = j['description'] as String,
        seated = j['seated_capacity'] as int?,
        standing = j['standing_capacity'] as int?;
  final String name, description;
  final int? seated, standing;
}

class ApiException implements Exception {
  ApiException(this.message);
  final String message;
}

class Repository {
  Future<List<Space>> spaces() async {
    final r = await http.get(Uri.parse('$apiUrl/spaces')).timeout(_timeout);
    if (r.statusCode != 200) throw ApiException('Could not load spaces.');
    return (jsonDecode(r.body) as List).map((e) => Space.fromJson(e as Map<String, dynamic>)).toList();
  }

  /// Returns the request reference.
  Future<String> sendInquiry(Map<String, Object> data) async {
    final r = await http
        .post(Uri.parse('$apiUrl/inquiries'), headers: {'Content-Type': 'application/json'}, body: jsonEncode(data))
        .timeout(_timeout);
    final body = jsonDecode(r.body) as Map<String, dynamic>;
    if (r.statusCode == 201) return body['reference'] as String;
    final detail = body['detail'];
    throw ApiException(detail is String
        ? detail
        : ((detail as List).first['msg'] as String).replaceFirst('Value error, ', ''));
  }
}

final repositoryProvider = Provider((ref) => Repository());
final spacesProvider = FutureProvider.autoDispose((ref) => ref.watch(repositoryProvider).spaces());
