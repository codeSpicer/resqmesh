import 'package:flutter/material.dart';

import '../config.dart';
import '../models/outbox_message.dart';
import '../services/outbox_service.dart';
import '../services/settings_service.dart';
import '../theme.dart';
import 'settings_screen.dart';

class ComposeScreen extends StatefulWidget {
  const ComposeScreen({
    super.key,
    required this.outbox,
    required this.settings,
  });

  final OutboxService outbox;
  final SettingsService settings;

  @override
  State<ComposeScreen> createState() => _ComposeScreenState();
}

class _ComposeScreenState extends State<ComposeScreen> {
  final _controller = TextEditingController();

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  Future<void> _send() async {
    final text = _controller.text.trim();
    if (text.length < AppConfig.minMessageLength) {
      _snack('Enter at least ${AppConfig.minMessageLength} characters.');
      return;
    }
    if (text.length > AppConfig.maxMessageLength) {
      _snack('Message is too long (max ${AppConfig.maxMessageLength}).');
      return;
    }
    FocusScope.of(context).unfocus();
    _controller.clear();
    final msg = await widget.outbox.submit(text);
    if (!mounted) return;
    if (msg.status == MessageStatus.delivered) {
      _snack('Delivered • ${msg.serverPriority}');
    } else {
      _snack('Server unreachable — queued locally, will retry.');
    }
  }

  void _snack(String text) {
    ScaffoldMessenger.of(context)
      ..hideCurrentSnackBar()
      ..showSnackBar(SnackBar(content: Text(text)));
  }

  @override
  Widget build(BuildContext context) {
    final serverConfigured = widget.settings.serverUrl.isNotEmpty;
    return Scaffold(
      appBar: AppBar(
        title: const Text('ResQMesh', style: TextStyle(fontWeight: FontWeight.bold)),
        actions: [
          IconButton(
            tooltip: 'Settings',
            icon: const Icon(Icons.settings_outlined),
            onPressed: () async {
              await Navigator.of(context).push(
                MaterialPageRoute(
                  builder: (_) => SettingsScreen(settings: widget.settings),
                ),
              );
              setState(() {});
            },
          ),
        ],
      ),
      body: AnimatedBuilder(
        animation: widget.outbox,
        builder: (context, _) {
          final msgs = widget.outbox.messages;
          return ListView(
            padding: const EdgeInsets.all(18),
            children: [
              if (!serverConfigured) _setupBanner(context),
              _header(),
              const SizedBox(height: 14),
              TextField(
                controller: _controller,
                maxLines: 5,
                maxLength: AppConfig.maxMessageLength,
                textCapitalization: TextCapitalization.sentences,
                decoration: const InputDecoration(
                  labelText: 'Describe the emergency',
                  hintText: 'Example: Two people are trapped on the second floor.',
                  alignLabelWithHint: true,
                ),
              ),
              const SizedBox(height: 6),
              FilledButton.icon(
                onPressed: _send,
                icon: const Icon(Icons.send),
                label: const Text('Send emergency report'),
                style: FilledButton.styleFrom(
                  minimumSize: const Size.fromHeight(52),
                ),
              ),
              const SizedBox(height: 10),
              Row(
                children: [
                  const Icon(Icons.info_outline, size: 14, color: Colors.black45),
                  const SizedBox(width: 6),
                  Expanded(
                    child: Text(
                      'Sends over HTTP to the server. No Bluetooth or mesh relay — '
                      'the server assigns priority.',
                      style: const TextStyle(fontSize: 11, color: Colors.black45),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 20),
              Row(
                children: [
                  Text('Outbox',
                      style: Theme.of(context).textTheme.titleMedium),
                  const SizedBox(width: 8),
                  if (widget.outbox.queuedCount > 0)
                    Chip(
                      label: Text('${widget.outbox.queuedCount} queued'),
                      visualDensity: VisualDensity.compact,
                    ),
                ],
              ),
              const SizedBox(height: 8),
              if (msgs.isEmpty)
                const Padding(
                  padding: EdgeInsets.symmetric(vertical: 24),
                  child: Center(
                    child: Text('No messages yet.',
                        style: TextStyle(color: Colors.black45)),
                  ),
                )
              else
                ...msgs.map((m) => _MessageTile(m)),
            ],
          );
        },
      ),
    );
  }

  Widget _header() {
    return Container(
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: const Color(0xfff4edff),
        borderRadius: BorderRadius.circular(18),
      ),
      child: const Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('A safer way to send a message',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
          SizedBox(height: 6),
          Text('Write what is happening. The server triages it and shows it live '
              'on the responder dashboard.'),
        ],
      ),
    );
  }

  Widget _setupBanner(BuildContext context) {
    return Container(
      margin: const EdgeInsets.only(bottom: 14),
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: const Color(0xfffff4e5),
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: const Color(0xfff0d3a8)),
      ),
      child: Row(
        children: [
          const Icon(Icons.wifi_off, color: Color(0xffb5772a)),
          const SizedBox(width: 10),
          const Expanded(
            child: Text('Set the server URL to start sending.',
                style: TextStyle(color: Color(0xff8a5a1c))),
          ),
          TextButton(
            onPressed: () async {
              await Navigator.of(context).push(
                MaterialPageRoute(
                  builder: (_) => SettingsScreen(settings: widget.settings),
                ),
              );
              setState(() {});
            },
            child: const Text('Set up'),
          ),
        ],
      ),
    );
  }
}

class _MessageTile extends StatelessWidget {
  const _MessageTile(this.msg);
  final OutboxMessage msg;

  @override
  Widget build(BuildContext context) {
    final delivered = msg.status == MessageStatus.delivered;
    final prio = msg.serverPriority ?? '';
    return Card(
      margin: const EdgeInsets.only(bottom: 10),
      child: Padding(
        padding: const EdgeInsets.all(13),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                _statusChip(),
                if (delivered && prio.isNotEmpty) ...[
                  const SizedBox(width: 8),
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                    decoration: BoxDecoration(
                      color: priorityBackground(prio),
                      borderRadius: BorderRadius.circular(20),
                    ),
                    child: Text(prio,
                        style: TextStyle(
                            fontSize: 10,
                            fontWeight: FontWeight.bold,
                            color: priorityColor(prio))),
                  ),
                ],
                const Spacer(),
                if (msg.serverId != null)
                  Text(msg.serverId!,
                      style: const TextStyle(fontSize: 10, color: Colors.black45)),
              ],
            ),
            const SizedBox(height: 8),
            Text(msg.text),
            if (delivered && msg.serverKeywords.isNotEmpty) ...[
              const SizedBox(height: 6),
              Text('matched: ${msg.serverKeywords.join(', ')}',
                  style: const TextStyle(fontSize: 11, color: Color(0xff8a6fb5))),
            ],
            if (msg.error != null) ...[
              const SizedBox(height: 6),
              Text(msg.error!,
                  style: const TextStyle(fontSize: 11, color: Color(0xffc0392b))),
            ],
          ],
        ),
      ),
    );
  }

  Widget _statusChip() {
    late final Color color;
    late final IconData icon;
    switch (msg.status) {
      case MessageStatus.queued:
        color = const Color(0xffc17f1d);
        icon = Icons.schedule;
        break;
      case MessageStatus.sending:
        color = const Color(0xff5b5bd6);
        icon = Icons.sync;
        break;
      case MessageStatus.delivered:
        color = const Color(0xff2e7d5b);
        icon = Icons.check_circle;
        break;
      case MessageStatus.failed:
        color = const Color(0xffc0392b);
        icon = Icons.error;
        break;
    }
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, size: 14, color: color),
        const SizedBox(width: 4),
        Text(statusLabel(msg.status),
            style: TextStyle(
                fontSize: 11, fontWeight: FontWeight.w600, color: color)),
      ],
    );
  }
}
