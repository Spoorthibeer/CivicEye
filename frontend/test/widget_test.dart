import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:civiceye/screens/role_selection_screen.dart';
import 'package:civiceye/theme/app_theme.dart';

void main() {
  testWidgets('Role selection screen shows both roles and login buttons', (WidgetTester tester) async {
    await tester.pumpWidget(
      MaterialApp(theme: AppTheme.light(), home: const RoleSelectionScreen()),
    );

    expect(find.text('Select your role to continue'), findsOneWidget);
    expect(find.text('Citizen access'), findsOneWidget);
    expect(find.text('Police access'), findsOneWidget);
    expect(find.text('Citizen login'), findsOneWidget);
    expect(find.text('Police login'), findsOneWidget);
  });
}
