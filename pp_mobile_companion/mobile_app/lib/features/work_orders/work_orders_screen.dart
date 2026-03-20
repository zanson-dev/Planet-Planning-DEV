import 'package:flutter/material.dart';
import '../../shared/widgets/app_scaffold.dart';

class WorkOrdersScreen extends StatelessWidget {
  const WorkOrdersScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return AppScaffold(
      title: 'Mina arbetsordrar',
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: const [
          Card(
            child: ListTile(
              title: Text('Shared contract aktiv'),
              subtitle: Text('Arbetsorderytan är nu planerad att spegla Planet Planner-webben.'),
            ),
          ),
          Card(child: ListTile(title: Text('Service - Brandlarm'), subtitle: Text('Pågående • Uddevalla'))),
          Card(child: ListTile(title: Text('Sprinklerkontroll'), subtitle: Text('Ej påbörjad • Munkedal'))),
        ],
      ),
    );
  }
}
