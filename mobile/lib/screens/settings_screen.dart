import 'package:flutter/material.dart';

import '../config.dart';
import '../services/api_client.dart';
import '../services/settings_service.dart';

class SettingsScreen extends StatefulWidget {
  const SettingsScreen({super.key, required this.settings});
  final SettingsService settings;

  @override
  State<SettingsScreen> createState() => _SettingsScreenState();
}

class _SettingsScreenState extends State<SettingsScreen> {
  late final TextEditingController _url;
  late final TextEditingController _key;
  late final TextEditingController _sender;
  bool _testing = false;
  String? _testResult;
  bool _testOk = false;

  @override
  void initState() {
    super.initState();
    _url = TextEditingController(text: widget.settings.serverUrl);
    _key = TextEditingController(text: widget.settings.apiKey);
    _sender = TextEditingController(text: widget.settings.senderId);
  }

  @override
  void dispose() {
    _url.dispose();
    _key.dispose();
    _sender.dispose();
    super.dispose();
  }

  Future<void> _test() async {
    setState(() {
      _testing = true;
      _testResult = null;
    });
    final api = ApiClient(
      baseUrl: _url.text.trim().replaceAll(RegExp(r'/+$'), ''),
      apiKey: _key.text.trim(),
    );
    final err = await api.testConnection();
    if (!mounted) return;
    setState(() {
      _testing = false;
      _testOk = err == null;
      _testResult = err ?? 'Connected successfully.';
    });
  }

  Future<void> _save() async {
    final url = _url.text.trim();
    if (url.isNotEmpty && !url.startsWith('http://') && !url.startsWith('https://')) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('URL must start with http:// or https://')),
      );
      return;
    }
    await widget.settings.save(
      serverUrl: url,
      apiKey: _key.text,
      senderId: _sender.text,
    );
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Settings saved.')),
    );
    Navigator.of(context).pop();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Settings')),
      body: ListView(
        padding: const EdgeInsets.all(18),
        children: [
          const Text('Server', style: TextStyle(fontWeight: FontWeight.bold)),
          const SizedBox(height: 8),
          TextField(
            controller: _url,
            keyboardType: TextInputType.url,
            autocorrect: false,
            decoration: const InputDecoration(
              labelText: 'Server URL',
              hintText: 'http://192.168.1.5:8000',
            ),
          ),
          const SizedBox(height: 4),
          const Text(
            'Enter the URL printed by the server (run.sh / run.bat).',
            style: TextStyle(fontSize: 11, color: Colors.black45),
          ),
          const SizedBox(height: 16),
          TextField(
            controller: _key,
            autocorrect: false,
            decoration: const InputDecoration(
              labelText: 'API key',
              hintText: AppConfig.defaultApiKey,
            ),
          ),
          const SizedBox(height: 16),
          TextField(
            controller: _sender,
            autocorrect: false,
            decoration: const InputDecoration(
              labelText: 'Sender ID',
              hintText: AppConfig.defaultSenderId,
            ),
          ),
          const SizedBox(height: 20),
          OutlinedButton.icon(
            onPressed: _testing ? null : _test,
            icon: _testing
                ? const SizedBox(
                    width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2))
                : const Icon(Icons.wifi_find),
            label: Text(_testing ? 'Testing…' : 'Test connection'),
          ),
          if (_testResult != null) ...[
            const SizedBox(height: 10),
            Row(
              children: [
                Icon(_testOk ? Icons.check_circle : Icons.error,
                    size: 16,
                    color: _testOk ? const Color(0xff2e7d5b) : const Color(0xffc0392b)),
                const SizedBox(width: 6),
                Expanded(
                  child: Text(_testResult!,
                      style: TextStyle(
                          color: _testOk
                              ? const Color(0xff2e7d5b)
                              : const Color(0xffc0392b))),
                ),
              ],
            ),
          ],
          const SizedBox(height: 28),
          FilledButton(
            onPressed: _save,
            style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(50)),
            child: const Text('Save settings'),
          ),
        ],
      ),
    );
  }
}
