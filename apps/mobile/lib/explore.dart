import 'package:material_ui/material_ui.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'api.dart';

class ExploreView extends ConsumerWidget {
  const ExploreView({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) => ref.watch(spacesProvider).when(
        loading: () => const Center(child: CircularProgressIndicator(semanticsLabel: 'Loading spaces')),
        error: (_, _) => Center(
          child: Column(mainAxisSize: MainAxisSize.min, children: [
            const Text('Could not load spaces. Check your connection.'),
            TextButton(onPressed: () => ref.invalidate(spacesProvider), child: const Text('Try again')),
          ]),
        ),
        data: (spaces) => spaces.isEmpty
            ? const Center(child: Text('No spaces are published yet.'))
            : ListView(children: [
                for (final s in spaces)
                  Card(
                    child: ListTile(
                      title: Text(s.name),
                      subtitle: Text([
                        s.description,
                        if (s.seated != null) 'Seated: ${s.seated}',
                        if (s.standing != null) 'Standing: ${s.standing}',
                      ].join('\n')),
                    ),
                  ),
              ]),
      );
}
