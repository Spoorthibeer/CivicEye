import 'package:flutter/material.dart';

/// Small spinner sized to sit inside a button in place of its label text.
class InlineSpinner extends StatelessWidget {
  const InlineSpinner({super.key, this.color = Colors.white});

  final Color color;

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: 20,
      height: 20,
      child: CircularProgressIndicator(strokeWidth: 2, color: color),
    );
  }
}
