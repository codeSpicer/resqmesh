import 'package:shared_preferences/shared_preferences.dart';

import '../config.dart';

/// Persists the server URL, API key and sender id using shared_preferences.
class SettingsService {
  static const _kServerUrl = 'server_url';
  static const _kApiKey = 'api_key';
  static const _kSenderId = 'sender_id';

  String serverUrl = '';
  String apiKey = AppConfig.defaultApiKey;
  String senderId = AppConfig.defaultSenderId;

  Future<void> load() async {
    final prefs = await SharedPreferences.getInstance();
    serverUrl = prefs.getString(_kServerUrl) ?? '';
    apiKey = prefs.getString(_kApiKey) ?? AppConfig.defaultApiKey;
    senderId = prefs.getString(_kSenderId) ?? AppConfig.defaultSenderId;
  }

  Future<void> save({
    required String serverUrl,
    required String apiKey,
    required String senderId,
  }) async {
    // Normalize: trim and drop a trailing slash so paths concatenate cleanly.
    this.serverUrl = serverUrl.trim().replaceAll(RegExp(r'/+$'), '');
    this.apiKey = apiKey.trim();
    this.senderId = senderId.trim().isEmpty ? AppConfig.defaultSenderId : senderId.trim();

    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_kServerUrl, this.serverUrl);
    await prefs.setString(_kApiKey, this.apiKey);
    await prefs.setString(_kSenderId, this.senderId);
  }
}
