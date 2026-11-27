import 'package:flutter_test/flutter_test.dart';
import 'package:liangben/main.dart';

void main() {
  testWidgets('首页显示两本账', (WidgetTester tester) async {
    await tester.pumpWidget(const LiangbenApp());

    expect(find.text('两本账'), findsWidgets);
  });
}
