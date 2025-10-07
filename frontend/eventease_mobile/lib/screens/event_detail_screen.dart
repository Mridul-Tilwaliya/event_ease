import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:provider/provider.dart';

import '../providers/auth_provider.dart';
import '../services/api.dart';

class EventDetailScreen extends StatefulWidget {
  final int eventId;
  const EventDetailScreen({super.key, required this.eventId});

  @override
  State<EventDetailScreen> createState() => _EventDetailScreenState();
}

class _EventDetailScreenState extends State<EventDetailScreen> {
  Future<Map<String, dynamic>>? _future;
  bool _booking = false;

  Future<Map<String, dynamic>> _fetch() async {
    final token = context.read<AuthProvider>().token!;
    final url = Uri.parse('${Api.baseUrl}/api/events/${widget.eventId}');
    final res = await http.get(url, headers: { 'Authorization': 'Bearer $token' });
    if (res.statusCode == 200) {
      return jsonDecode(res.body) as Map<String, dynamic>;
    }
    throw Exception('Failed to load');
  }

  Future<void> _book() async {
    setState(() => _booking = true);
    final token = context.read<AuthProvider>().token!;
    final url = Uri.parse('${Api.baseUrl}/api/bookings/');
    final res = await http.post(url, headers: {
      'Authorization': 'Bearer $token',
      'Content-Type': 'application/json',
    }, body: jsonEncode({ 'event_id': widget.eventId }));
    setState(() => _booking = false);
    if (res.statusCode == 200) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Booking confirmed!')));
      setState(() => _future = _fetch());
    } else {
      if (!mounted) return;
      final msg = res.body.isNotEmpty ? res.body : 'Failed to book';
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(msg)));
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
      appBar: AppBar(title: const Text('Event Details')),
      body: FutureBuilder<Map<String, dynamic>>(
        future: _future,
        builder: (context, snapshot) {
          if (snapshot.connectionState != ConnectionState.done) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snapshot.hasError) {
            return Center(child: Text('Error: ${snapshot.error}'));
          }
          final e = snapshot.data!;
          final canBook = (e['status'] != 'Completed') && (e['remaining_capacity'] as int > 0);
          return Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(e['title'] as String, style: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold)),
                const SizedBox(height: 8),
                Text('${e['location']} • ${e['date_formatted']} • ${e['status']}'),
                const SizedBox(height: 12),
                Text(e['description'] ?? 'No description'),
                const Spacer(),
                Row(
                  children: [
                    Text('Remaining: ${e['remaining_capacity']}', style: const TextStyle(fontWeight: FontWeight.w600)),
                    const Spacer(),
                    FilledButton.icon(
                      onPressed: (!canBook || _booking) ? null : _book,
                      icon: _booking ? const SizedBox(width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white)) : const Icon(Icons.event_available),
                      label: const Text('Book seat'),
                    ),
                  ],
                )
              ],
            ),
          );
        },
      ),
    );
  }
}


