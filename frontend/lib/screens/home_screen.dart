import 'package:flutter/material.dart';

import '../models/user_role.dart';

/// Placeholder landing screen after login/signup. Will be replaced by the
/// real citizen home (activity overview, recent reports) and officer triage
/// dashboard per frontend/CLAUDE.md.
class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key, required this.role});

  final UserRole role;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('CivicEye')),
      body: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text('Welcome', style: Theme.of(context).textTheme.headlineSmall),
            const SizedBox(height: 8),
            Text('Role: ${role.label}', style: Theme.of(context).textTheme.bodyLarge),
          ],
        ),
      ),
    );
  }
}
