import 'package:supabase_flutter/supabase_flutter.dart';

import '../models/user_role.dart';

/// Thrown when a signed-in account's profiles.role doesn't match the role the
/// user picked on the role-selection screen (e.g. a citizen account used via
/// the Police login flow).
class RoleMismatchException implements Exception {
  RoleMismatchException(this.actualRole);

  final UserRole? actualRole;

  @override
  String toString() {
    if (actualRole == null) {
      return 'This account has no assigned role yet. Please contact an administrator.';
    }
    return 'This account is registered as ${actualRole!.label}, not the role you selected.';
  }
}

/// Wraps Supabase Auth's signInWithPassword/signUp with the app's
/// role-verification rule: after auth succeeds, the caller's profiles.role
/// must match the role they picked, or we sign them back out and reject.
class AuthService {
  AuthService(this._client);

  final SupabaseClient _client;

  Future<void> signInWithRole({
    required String email,
    required String password,
    required UserRole expectedRole,
  }) async {
    final response = await _client.auth.signInWithPassword(email: email, password: password);
    final user = response.user;
    if (user == null) {
      throw const AuthException('Login failed. Please try again.');
    }

    await _verifyRole(user.id, expectedRole);
  }

  /// Returns true if the account is ready to use immediately (session
  /// established and role verified), or false if email confirmation is
  /// required before a session — and therefore RLS access to profiles — is
  /// available.
  Future<bool> signUpWithRole({
    required String email,
    required String password,
    required String fullName,
    required UserRole expectedRole,
  }) async {
    final response = await _client.auth.signUp(
      email: email,
      password: password,
      data: {'full_name': fullName},
    );

    final user = response.user;
    if (user == null) {
      throw const AuthException('Sign up failed. Please try again.');
    }

    if (response.session == null) {
      return false;
    }

    await _verifyRole(user.id, expectedRole);
    return true;
  }

  Future<void> _verifyRole(String userId, UserRole expectedRole) async {
    final profile = await _client.from('profiles').select('role').eq('id', userId).single();
    final actualRole = UserRole.fromDbValue(profile['role'] as String?);

    if (actualRole != expectedRole) {
      await _client.auth.signOut();
      throw RoleMismatchException(actualRole);
    }
  }
}
