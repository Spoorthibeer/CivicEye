import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

/// Official/government tone per frontend/CLAUDE.md: navy header, muted grays
/// for cards/surfaces, semantic-only color use for status badges/pills.
class AppColors {
  AppColors._();

  static const navy = Color(0xFF0F2A4A);
  static const navyDark = Color(0xFF0A1E36);

  static const surface = Color(0xFFF4F5F7);
  static const card = Colors.white;
  static const border = Color(0xFFE1E4E9);

  static const textPrimary = Color(0xFF1B1F24);
  static const textSecondary = Color(0xFF5B6472);

  // reports.status color mapping — used for badges/pills/legends, nowhere else.
  static const statusVerified = Color(0xFF2E7D32); // green
  static const statusAnalyzing = Color(0xFFF2A900); // amber
  static const statusPending = Color(0xFF8A93A2); // gray/muted
  static const statusRejected = Color(0xFFC62828); // red
  static const statusFlagged = Color(0xFF6A1B9A); // purple
}

class AppTheme {
  AppTheme._();

  static ThemeData light() {
    final colorScheme = ColorScheme.fromSeed(
      seedColor: AppColors.navy,
      brightness: Brightness.light,
    ).copyWith(
      primary: AppColors.navy,
      surface: AppColors.card,
    );

    final textTheme = GoogleFonts.interTextTheme();

    return ThemeData(
      useMaterial3: true,
      colorScheme: colorScheme,
      scaffoldBackgroundColor: AppColors.surface,
      textTheme: textTheme.apply(
        bodyColor: AppColors.textPrimary,
        displayColor: AppColors.textPrimary,
      ),
      appBarTheme: AppBarTheme(
        backgroundColor: AppColors.navy,
        foregroundColor: Colors.white,
        elevation: 0,
        centerTitle: false,
        titleTextStyle: GoogleFonts.inter(
          color: Colors.white,
          fontSize: 20,
          fontWeight: FontWeight.w600,
        ),
      ),
      cardTheme: CardThemeData(
        color: AppColors.card,
        elevation: 0,
        surfaceTintColor: Colors.transparent,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(16),
          side: const BorderSide(color: AppColors.border),
        ),
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          backgroundColor: AppColors.navy,
          foregroundColor: Colors.white,
          minimumSize: const Size.fromHeight(52),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
          textStyle: GoogleFonts.inter(fontSize: 16, fontWeight: FontWeight.w600),
        ),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(
          foregroundColor: AppColors.navy,
          minimumSize: const Size.fromHeight(52),
          side: const BorderSide(color: AppColors.navy, width: 1.5),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
          textStyle: GoogleFonts.inter(fontSize: 16, fontWeight: FontWeight.w600),
        ),
      ),
    );
  }
}
