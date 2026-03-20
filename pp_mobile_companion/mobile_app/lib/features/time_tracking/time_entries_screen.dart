import 'package:flutter/material.dart';
import '../../shared/widgets/app_scaffold.dart';

class TimeEntriesScreen extends StatelessWidget {
  const TimeEntriesScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return AppScaffold(
      title: 'Tid',
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const Card(
            child: ListTile(
              title: Text('Shared contract aktiv'),
              subtitle: Text('Tidrapporteringen förbereds för samma projekt- och arbetsorderkontrakt som webbappen.'),
            ),
          ),
          const SizedBox(height: 12),
          FilledButton.icon(onPressed: () {}, icon: const Icon(Icons.play_arrow), label: const Text('Starta timer')),
          const SizedBox(height: 12),
          const Card(child: ListTile(title: Text('07:00–11:30'), subtitle: Text('Arbetstid • Service - Brandlarm'))),
          const Card(child: ListTile(title: Text('12:00–13:00'), subtitle: Text('Restid'))),
        ],
      ),
    );
  }
}
