import 'package:flutter/material.dart';
import '../../shared/widgets/app_scaffold.dart';

class TripsScreen extends StatelessWidget {
  const TripsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return AppScaffold(
      title: 'Körjournal',
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: const [
          Card(child: ListTile(title: Text('Uddevalla → Munkedal'), subtitle: Text('21.7 km • Oklassificerad'))),
          Card(child: ListTile(title: Text('Munkedal → Uddevalla'), subtitle: Text('20.9 km • Tjänst'))),
        ],
      ),
    );
  }
}
