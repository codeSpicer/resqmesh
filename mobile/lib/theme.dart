import 'package:flutter/material.dart';

ThemeData buildTheme() {
  final scheme = ColorScheme.fromSeed(
    seedColor: const Color(0xffc879a5),
    brightness: Brightness.light,
  );
  return ThemeData(
    useMaterial3: true,
    colorScheme: scheme,
    scaffoldBackgroundColor: const Color(0xfffdf7fb),
    appBarTheme: const AppBarTheme(
      backgroundColor: Color(0xfffdf7fb),
      foregroundColor: Color(0xff3a2f4f),
      elevation: 0,
      centerTitle: false,
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: Colors.white,
      border: OutlineInputBorder(borderRadius: BorderRadius.circular(14)),
    ),
  );
}

/// Color for a priority label, shared across screens.
Color priorityColor(String priority) {
  switch (priority) {
    case 'CRITICAL':
      return const Color(0xffc0392b);
    case 'URGENT':
      return const Color(0xffc17f1d);
    default:
      return const Color(0xff2e7d5b);
  }
}

Color priorityBackground(String priority) {
  switch (priority) {
    case 'CRITICAL':
      return const Color(0xfffdecea);
    case 'URGENT':
      return const Color(0xfffdf3e2);
    default:
      return const Color(0xffe9f6ee);
  }
}
