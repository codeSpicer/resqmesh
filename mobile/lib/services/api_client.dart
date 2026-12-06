import 'dart:async';
import 'dart:convert';

import 'package:http/http.dart' as http;

import '../models/outbox_message.dart';

/// Raised with a human-readable message for any send failure.
class SendException implements Exception {
  SendException(this.message);
  final String message;
  @override
  String toString() => message;
}

/// Result of posting a message: the server's classification.
class SendResult {
  SendResult({required this.id, required this.priority, required this.keywords});
  final String id;
  final String priority;
  final List<String> keywords;
}

/// Talks to the ResQMesh backend over HTTP.
class ApiClient {
  ApiClient({required this.baseUrl, required this.apiKey});

  final String baseUrl;
  final String apiKey;

  /// Hits /api/health. Returns null on success, or an error message.
  Future<String?> testConnection() async {
    if (baseUrl.isEmpty) return 'Server URL is empty. Enter it in Settings.';
    try {
      final res = await http
          .get(Uri.parse('$baseUrl/api/health'))
          .timeout(const Duration(seconds: 8));
      if (res.statusCode == 200) return null;
      if (res.statusCode == 401) return 'Server reachable but API key rejected.';
      return 'Server responded with ${res.statusCode}.';
    } on TimeoutException {
      return 'Timed out. Is the server running and on the same network?';
    } catch (e) {
      return 'Cannot reach $baseUrl. Check the URL and network.';
    }
  }

  /// Posts a message. Returns SendResult on success, throws SendException.
  Future<SendResult> send(OutboxMessage msg) async {
    if (baseUrl.isEmpty) {
      throw SendException('Set the server URL in Settings first.');
    }
    final uri = Uri.parse('$baseUrl/api/messages/receive');
    try {
      final res = await http
          .post(
            uri,
            headers: {
              'Content-Type': 'application/json',
              'X-API-Key': apiKey,
            },
            body: jsonEncode({
              'message_id': msg.messageId,
              'message': msg.text,
              'sender_id': msg.senderId,
            }),
          )
          .timeout(const Duration(seconds: 10));

      if (res.statusCode == 200) {
        final body = jsonDecode(res.body) as Map<String, dynamic>;
        return SendResult(
          id: body['id'] as String? ?? '',
          priority: body['priority'] as String? ?? 'ROUTINE',
          keywords: (body['keywords'] as List<dynamic>? ?? const [])
              .map((e) => e.toString())
              .toList(),
        );
      }
      if (res.statusCode == 401) {
        throw SendException('Wrong API key (401). Fix it in Settings.');
      }
      if (res.statusCode == 422) {
        throw SendException('Message rejected: check it is 3-2000 characters.');
      }
      throw SendException('Server error (${res.statusCode}). Try again.');
    } on SendException {
      rethrow;
    } on TimeoutException {
      throw SendException('Timed out. Will retry when the server is back.');
    } on FormatException {
      throw SendException('Bad server URL. Check it in Settings.');
    } catch (_) {
      throw SendException('Cannot reach the server. Queued for retry.');
    }
  }
}
