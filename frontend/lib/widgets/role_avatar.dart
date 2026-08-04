import 'package:flutter/material.dart';

import '../theme/app_theme.dart';

enum RoleAvatarType { citizen, officer }

/// Placeholder flat illustrated avatar per frontend/CLAUDE.md: silhouette +
/// cap for citizen, silhouette + peaked cap + badge for officer. Real
/// illustrations/photos to be swapped in later.
class RoleAvatar extends StatelessWidget {
  const RoleAvatar({super.key, required this.type, this.size = 96});

  final RoleAvatarType type;
  final double size;

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: size,
      height: size,
      child: CustomPaint(painter: _RoleAvatarPainter(type: type)),
    );
  }
}

class _RoleAvatarPainter extends CustomPainter {
  _RoleAvatarPainter({required this.type});

  final RoleAvatarType type;

  static const _background = AppColors.surface;
  static const _silhouette = Color(0xFF3A4A63);
  static const _cap = AppColors.navy;
  static const _badge = Color(0xFFC9A227);

  @override
  void paint(Canvas canvas, Size size) {
    final w = size.width;
    final h = size.height;
    final center = Offset(w / 2, h / 2);

    canvas.drawCircle(center, w / 2, Paint()..color = _background);

    final silhouettePaint = Paint()..color = _silhouette;

    final headRadius = w * 0.16;
    final headCenter = Offset(w / 2, h * 0.40);
    canvas.drawCircle(headCenter, headRadius, silhouettePaint);

    final bodyPath = Path()
      ..moveTo(w * 0.26, h * 0.88)
      ..quadraticBezierTo(w * 0.5, h * 0.58, w * 0.74, h * 0.88)
      ..close();
    canvas.save();
    canvas.clipPath(Path()..addOval(Rect.fromCircle(center: center, radius: w / 2)));
    canvas.drawPath(bodyPath, silhouettePaint);
    canvas.restore();

    if (type == RoleAvatarType.citizen) {
      _paintCitizenCap(canvas, headCenter, headRadius);
    } else {
      _paintOfficerCap(canvas, headCenter, headRadius);
      _paintBadge(canvas, Offset(w / 2, h * 0.72), headRadius);
    }
  }

  void _paintCitizenCap(Canvas canvas, Offset headCenter, double headRadius) {
    final capRect = Rect.fromCenter(
      center: Offset(headCenter.dx, headCenter.dy - headRadius * 0.55),
      width: headRadius * 2.3,
      height: headRadius * 1.3,
    );
    canvas.drawArc(capRect, 3.4, 2.6, true, Paint()..color = _cap);
  }

  void _paintOfficerCap(Canvas canvas, Offset headCenter, double headRadius) {
    final domeRect = Rect.fromCenter(
      center: Offset(headCenter.dx, headCenter.dy - headRadius * 0.7),
      width: headRadius * 2.4,
      height: headRadius * 1.5,
    );
    final capPaint = Paint()..color = _cap;
    canvas.drawArc(domeRect, 3.4, 2.6, true, capPaint);

    final brimRect = Rect.fromCenter(
      center: Offset(headCenter.dx, headCenter.dy - headRadius * 0.05),
      width: headRadius * 2.6,
      height: headRadius * 0.5,
    );
    canvas.drawOval(brimRect, capPaint);
  }

  void _paintBadge(Canvas canvas, Offset center, double headRadius) {
    final s = headRadius * 0.32;
    final path = Path()
      ..moveTo(center.dx, center.dy - s)
      ..lineTo(center.dx + s * 0.85, center.dy - s * 0.5)
      ..lineTo(center.dx + s * 0.85, center.dy + s * 0.4)
      ..lineTo(center.dx, center.dy + s * 1.1)
      ..lineTo(center.dx - s * 0.85, center.dy + s * 0.4)
      ..lineTo(center.dx - s * 0.85, center.dy - s * 0.5)
      ..close();
    canvas.drawPath(path, Paint()..color = _badge);
  }

  @override
  bool shouldRepaint(covariant _RoleAvatarPainter oldDelegate) => oldDelegate.type != type;
}
