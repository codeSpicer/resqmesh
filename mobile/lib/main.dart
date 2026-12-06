import 'package:flutter/material.dart';

import 'screens/compose_screen.dart';
import 'services/outbox_service.dart';
import 'services/settings_service.dart';
import 'theme.dart';

void main() => runApp(const ResQMeshApp());

class ResQMeshApp extends StatelessWidget {
  const ResQMeshApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'ResQMesh',
      debugShowCheckedModeBanner: false,
      theme: buildTheme(),
      home: const _Bootstrap(),
    );
  }
}

/// Loads settings and the outbox before showing the compose screen.
class _Bootstrap extends StatefulWidget {
  const _Bootstrap();

  @override
  State<_Bootstrap> createState() => _BootstrapState();
}

class _BootstrapState extends State<_Bootstrap> with WidgetsBindingObserver {
  final _settings = SettingsService();
  late final OutboxService _outbox = OutboxService(_settings);
  bool _ready = false;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _init();
  }

  Future<void> _init() async {
    await _settings.load();
    await _outbox.init();
    if (mounted) setState(() => _ready = true);
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    // Retry the outbox when the app returns to the foreground (connectivity
    // likely restored after being offline).
    if (state == AppLifecycleState.resumed) {
      _outbox.retryQueued();
    }
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _outbox.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    if (!_ready) {
      return const Scaffold(body: Center(child: CircularProgressIndicator()));
    }
    return ComposeScreen(outbox: _outbox, settings: _settings);
  }
}
