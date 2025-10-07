import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:http/http.dart' as http;

import '../services/api.dart';

class AuthProvider extends ChangeNotifier {
  String? _token;
  String? get token => _token;
  bool get isAuthenticated => _token != null;

  Future<void> bootstrap() async {
    final prefs = await SharedPreferences.getInstance();
    _token = prefs.getString('token');
    notifyListeners();
  }

  Future<bool> login(String email, String password) async {
    final url = Uri.parse('${Api.baseUrl}/api/auth/login');
    final res = await http.post(url, headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: {
      'username': email,
      'password': password,
    });
    if (res.statusCode == 200) {
      final data = jsonDecode(res.body) as Map<String, dynamic>;
      _token = data['access_token'] as String;
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString('token', _token!);
      notifyListeners();
      return true;
    }
    return false;
  }

  Future<bool> register(String email, String password) async {
    final url = Uri.parse('${Api.baseUrl}/api/auth/register');
    final res = await http.post(url, headers: { 'Content-Type': 'application/json' }, body: jsonEncode({
      'email': email,
      'password': password,
    }));
    return res.statusCode == 200;
  }

  Future<void> logout() async {
    _token = null;
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('token');
    notifyListeners();
  }
}


