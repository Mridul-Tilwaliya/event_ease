import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:provider/provider.dart';

import '../providers/auth_provider.dart';
import '../services/api.dart';

class MyBookingsScreen extends StatefulWidget {
  const MyBookingsScreen({super.key});

  @override
  State<MyBookingsScreen> createState() => _MyBookingsScreenState();
}

class _MyBookingsScreenState extends State<MyBookingsScreen> {
  Future<List<dynamic>>? _future;

  Future<List<dynamic>> _fetch() async {
    final token = context.read<AuthProvider>().token!;
    final url = Uri.parse('${Api.baseUrl}/api/bookings/');
    final res = await http.get(url, headers: { 'Authorization': 'Bearer $token' });
    if (res.statusCode == 200) {
      return jsonDecode(res.body) as List<dynamic>;
    }
    throw Exception('Failed to load');
  }

  Future<void> _cancel(String bookingId) async {
    final token = context.read<AuthProvider>().token!;
    final url = Uri.parse('${Api.baseUrl}/api/bookings/$bookingId/cancel');
    final res = await http.post(url, headers: { 'Authorization': 'Bearer $token' });
    if (res.statusCode == 200) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Booking cancelled')));
      setState(() => _future = _fetch());
    } else {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Cannot cancel booking')));
    }
  }

  @override
  void initState() {
    super.initState();
    _future = _fetch();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('My Bookings')),
      body: FutureBuilder<List<dynamic>>(
        future: _future,
        builder: (context, snapshot) {
          if (snapshot.connectionState != ConnectionState.done) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snapshot.hasError) {
            return Center(child: Text('Error: ${snapshot.error}'));
          }
          final items = snapshot.data ?? [];
          if (items.isEmpty) {
            return const Center(child: Text('No bookings yet'));
          }
          return ListView.separated(
            padding: const EdgeInsets.all(16),
            itemCount: items.length,
            separatorBuilder: (_, __) => const SizedBox(height: 12),
            itemBuilder: (context, index) {
              final b = items[index] as Map<String, dynamic>;
              final cancelled = b['cancelled_at'] != null;
              return Card(
                child: ListTile(
                  title: Text(b['booking_id'] as String),
                  subtitle: Text(cancelled ? 'Cancelled' : 'Active'),
                  trailing: cancelled ? const SizedBox.shrink() : TextButton(
                    onPressed: () => _cancel(b['booking_id'] as String),
                    child: const Text('Cancel'),
                  ),
                ),
              );
            },
          );
        },
      ),
    );
  }
}


