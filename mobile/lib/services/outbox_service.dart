import 'dart:async';
import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:uuid/uuid.dart';

import '../models/outbox_message.dart';
import 'api_client.dart';
import 'settings_service.dart';

/// Owns the local outbox: persists messages, sends them, retries failures, and
/// exposes state to the UI. Delivery is confirmed only when the server returns
/// 200; otherwise the message stays queued and is retried on a timer.
class OutboxService extends ChangeNotifier {
  OutboxService(this._settings);

  final SettingsService _settings;
  static const _kOutbox = 'outbox_v1';
  static const _retryInterval = Duration(seconds: 10);

  final List<OutboxMessage> _messages = [];
  final Uuid _uuid = const Uuid();
  Timer? _retryTimer;
  bool _retrying = false;

  List<OutboxMessage> get messages => List.unmodifiable(_messages);
  int get queuedCount =>
      _messages.where((m) => m.status == MessageStatus.queued).length;

  ApiClient get _api => ApiClient(baseUrl: _settings.serverUrl, apiKey: _settings.apiKey);

  Future<void> init() async {
    await _load();
    _retryTimer = Timer.periodic(_retryInterval, (_) => retryQueued());
  }

  @override
  void dispose() {
    _retryTimer?.cancel();
    super.dispose();
  }

  /// Adds a message from the compose screen and tries to send immediately.
  Future<OutboxMessage> submit(String text) async {
    final msg = OutboxMessage(
      messageId: _uuid.v4(),
      text: text.trim(),
      senderId: _settings.senderId,
      createdAt: DateTime.now(),
    );
    _messages.insert(0, msg);
    await _persist();
    notifyListeners();
    await _sendOne(msg);
    return msg;
  }

  /// Re-attempts every queued message. Called on a timer and on app resume.
  Future<void> retryQueued() async {
    if (_retrying) return;
    final pending = _messages.where((m) => m.status == MessageStatus.queued).toList();
    if (pending.isEmpty) return;
    _retrying = true;
    try {
      for (final msg in pending) {
        await _sendOne(msg);
      }
    } finally {
      _retrying = false;
    }
  }

  Future<void> _sendOne(OutboxMessage msg) async {
    msg.status = MessageStatus.sending;
    msg.error = null;
    notifyListeners();
    try {
      final result = await _api.send(msg);
      msg
        ..status = MessageStatus.delivered
        ..serverId = result.id
        ..serverPriority = result.priority
        ..serverKeywords = result.keywords;
    } on SendException catch (e) {
      // Distinguish config errors (permanent for now) from network (retryable).
      // Wrong key / bad URL stay queued too, so fixing Settings + retry works.
      msg
        ..status = MessageStatus.queued
        ..error = e.message;
    } catch (_) {
      msg
        ..status = MessageStatus.queued
        ..error = 'Unknown error; will retry.';
    }
    await _persist();
    notifyListeners();
  }

  Future<void> _load() async {
    final prefs = await SharedPreferences.getInstance();
    final raw = prefs.getString(_kOutbox);
    if (raw == null) return;
    try {
      final list = jsonDecode(raw) as List<dynamic>;
      _messages
        ..clear()
        ..addAll(list.map((e) => OutboxMessage.fromJson(e as Map<String, dynamic>)));
      notifyListeners();
    } catch (_) {
      // Corrupt store; start fresh rather than crash.
    }
  }

  Future<void> _persist() async {
    final prefs = await SharedPreferences.getInstance();
    final raw = jsonEncode(_messages.map((m) => m.toJson()).toList());
    await prefs.setString(_kOutbox, raw);
  }
}
