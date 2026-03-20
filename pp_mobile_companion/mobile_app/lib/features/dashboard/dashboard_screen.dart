import 'package:flutter/material.dart';
import '../../shared/widgets/app_scaffold.dart';

class DashboardScreen extends StatelessWidget {
  const DashboardScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return const AppScaffold(
      title: 'Dashboard',
      child: Padding(
        padding: EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Card(child: ListTile(title: Text('Dagens arbetsordrar'), subtitle: Text('3 tilldelade'))),
            Card(child: ListTile(title: Text('Ej klassificerade resor'), subtitle: Text('2 resor väntar'))),
            Card(child: ListTile(title: Text('Snabbstart'), subtitle: Text('Starta dag, registrera tid, skriv dagbok'))),
          ],
        ),
      ),
    );
  }
}
