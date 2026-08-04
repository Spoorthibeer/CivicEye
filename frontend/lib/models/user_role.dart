/// Mirrors profiles.role in the database ('citizen' | 'police').
enum UserRole {
  citizen,
  police;

  String get dbValue => switch (this) {
        UserRole.citizen => 'citizen',
        UserRole.police => 'police',
      };

  String get label => switch (this) {
        UserRole.citizen => 'Citizen',
        UserRole.police => 'Police',
      };

  static UserRole? fromDbValue(String? value) => switch (value) {
        'citizen' => UserRole.citizen,
        'police' => UserRole.police,
        _ => null,
      };
}
