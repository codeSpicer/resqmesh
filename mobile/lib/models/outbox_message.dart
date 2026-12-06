/// A message in the local outbox, with a real delivery state.
enum MessageStatus { queued, sending, delivered, failed }

String statusLabel(MessageStatus status) {
  switch (status) {
    case MessageStatus.queued:
      return 'Queued';
    case MessageStatus.sending:
      return 'Sending';
    case MessageStatus.delivered:
      return 'Delivered';
    case MessageStatus.failed:
      return 'Failed';
  }
}

class OutboxMessage {
  OutboxMessage({
    required this.messageId,
    required this.text,
    required this.senderId,
    required this.createdAt,
    this.status = MessageStatus.queued,
    this.serverId,
    this.serverPriority,
    this.serverKeywords = const [],
    this.error,
  });

  final String messageId;
  final String text;
  final String senderId;
  final DateTime createdAt;

  MessageStatus status;
  String? serverId;
  String? serverPriority;
  List<String> serverKeywords;
  String? error;

  Map<String, dynamic> toJson() => {
        'message_id': messageId,
        'text': text,
        'sender_id': senderId,
        'created_at': createdAt.toIso8601String(),
        'status': status.name,
        'server_id': serverId,
        'server_priority': serverPriority,
        'server_keywords': serverKeywords,
        'error': error,
      };

  factory OutboxMessage.fromJson(Map<String, dynamic> json) {
    final statusName = json['status'] as String? ?? 'queued';
    // A message left "sending" across a restart should be retried.
    final status = statusName == 'sending'
        ? MessageStatus.queued
        : MessageStatus.values.firstWhere(
            (s) => s.name == statusName,
            orElse: () => MessageStatus.queued,
          );
    return OutboxMessage(
      messageId: json['message_id'] as String,
      text: json['text'] as String,
      senderId: json['sender_id'] as String? ?? 'PHONE-A',
      createdAt: DateTime.tryParse(json['created_at'] as String? ?? '') ?? DateTime.now(),
      status: status,
      serverId: json['server_id'] as String?,
      serverPriority: json['server_priority'] as String?,
      serverKeywords: (json['server_keywords'] as List<dynamic>? ?? const [])
          .map((e) => e.toString())
          .toList(),
      error: json['error'] as String?,
    );
  }
}
