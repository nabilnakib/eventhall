import 'package:eventhall_mobile/main.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('home screen offers an inquiry', (tester) async {
    await tester.pumpWidget(const ProviderScope(child: EventHallApp()));
    expect(find.text('Check your date'), findsOneWidget);
  });
}
