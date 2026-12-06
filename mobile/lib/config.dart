/// App-wide defaults. The server URL is intentionally empty so the user must
/// set it in Settings (it differs per laptop/network). The API key defaults to
/// the demo key to match the backend's default.
class AppConfig {
  static const String defaultApiKey = 'demo-key';
  static const String defaultSenderId = 'PHONE-A';
  static const int maxMessageLength = 2000;
  static const int minMessageLength = 3;
}
