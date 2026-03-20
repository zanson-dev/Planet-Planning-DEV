import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../features/dashboard/dashboard_screen.dart';
import '../features/work_orders/work_orders_screen.dart';
import '../features/time_tracking/time_entries_screen.dart';
import '../features/diary/diary_screen.dart';
import '../features/trips/trips_screen.dart';

final appRouter = GoRouter(
  routes: [
    GoRoute(path: '/', builder: (context, state) => const DashboardScreen()),
    GoRoute(path: '/work-orders', builder: (context, state) => const WorkOrdersScreen()),
    GoRoute(path: '/time', builder: (context, state) => const TimeEntriesScreen()),
    GoRoute(path: '/diary', builder: (context, state) => const DiaryScreen()),
    GoRoute(path: '/trips', builder: (context, state) => const TripsScreen()),
  ],
);
