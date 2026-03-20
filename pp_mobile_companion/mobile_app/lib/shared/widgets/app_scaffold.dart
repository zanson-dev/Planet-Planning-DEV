import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

class AppScaffold extends StatelessWidget {
  final String title;
  final Widget child;

  const AppScaffold({super.key, required this.title, required this.child});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(title)),
      body: child,
      bottomNavigationBar: NavigationBar(
        selectedIndex: _selectedIndex(context),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.home_outlined), label: 'Hem'),
          NavigationDestination(icon: Icon(Icons.assignment_outlined), label: 'Order'),
          NavigationDestination(icon: Icon(Icons.schedule_outlined), label: 'Tid'),
          NavigationDestination(icon: Icon(Icons.menu_book_outlined), label: 'Dagbok'),
          NavigationDestination(icon: Icon(Icons.directions_car_outlined), label: 'Resor'),
        ],
        onDestinationSelected: (index) {
          const routes = ['/', '/work-orders', '/time', '/diary', '/trips'];
          context.go(routes[index]);
        },
      ),
    );
  }

  int _selectedIndex(BuildContext context) {
    final location = GoRouterState.of(context).uri.toString();
    if (location.startsWith('/work-orders')) return 1;
    if (location.startsWith('/time')) return 2;
    if (location.startsWith('/diary')) return 3;
    if (location.startsWith('/trips')) return 4;
    return 0;
  }
}
