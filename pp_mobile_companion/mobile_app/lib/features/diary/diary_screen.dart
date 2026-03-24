import 'package:flutter/material.dart';
import '../../shared/widgets/app_scaffold.dart';

class DiaryScreen extends StatelessWidget {
  const DiaryScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return AppScaffold(
      title: 'Dagbok',
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: const [
          Card(child: ListTile(title: Text('Framdrift'), subtitle: Text('Montering påbörjad i sektion B'))),
          Card(child: ListTile(title: Text('Material'), subtitle: Text('Saknar två sprinklerhuvuden'))),
        ],
      ),
    );
  }
}
