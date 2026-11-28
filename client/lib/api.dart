import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;

class ApiException implements Exception {
  ApiException(this.message);
  final String message;
}

class Api {
  Api({http.Client? client}) : _client = client ?? http.Client();

  final http.Client _client;
  String? token;

  static String get base {
    if (kIsWeb) return 'http://127.0.0.1:8000';
    return 'http://10.0.2.2:8000';
  }

  Future<void> register(String email, String password) async {
    token = await _token('/register', email, password);
  }

  Future<void> login(String email, String password) async {
    token = await _token('/login', email, password);
  }

  Future<List<Map<String, dynamic>>> ledgers() async {
    return _list('/ledgers');
  }

  Future<List<Map<String, dynamic>>> categories(int ledgerId) async {
    return _list('/categories?ledger_id=$ledgerId');
  }

  Future<List<Map<String, dynamic>>> accounts(int ledgerId) async {
    return _list('/accounts?ledger_id=$ledgerId');
  }

  Future<Map<String, dynamic>> summary(int ledgerId, String month) async {
    final response = await _get('/summary?ledger_id=$ledgerId&month=$month');
    return jsonDecode(response.body) as Map<String, dynamic>;
  }

  Future<List<Map<String, dynamic>>> transactions(int ledgerId, String month) async {
    return _list('/transactions?ledger_id=$ledgerId&month=$month');
  }

  Future<void> addTransaction(Map<String, dynamic> body) async {
    final response = await _client.post(
      Uri.parse('$base/transactions'),
      headers: _headers(),
      body: jsonEncode(body),
    );
    _check(response);
  }

  Future<String> _token(String path, String email, String password) async {
    final response = await _client.post(
      Uri.parse('$base$path'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'email': email, 'password': password}),
    );
    _check(response);
    return (jsonDecode(response.body) as Map<String, dynamic>)['access_token'] as String;
  }

  Future<List<Map<String, dynamic>>> _list(String path) async {
    final response = await _get(path);
    return (jsonDecode(response.body) as List).cast<Map<String, dynamic>>();
  }

  Future<http.Response> _get(String path) async {
    final response = await _client.get(Uri.parse('$base$path'), headers: _headers());
    _check(response);
    return response;
  }

  Map<String, String> _headers() {
    return {
      'Content-Type': 'application/json',
      if (token != null) 'Authorization': 'Bearer $token',
    };
  }

  void _check(http.Response response) {
    if (response.statusCode >= 400) {
      final body = jsonDecode(response.body);
      final detail = body is Map<String, dynamic> ? body['detail'] : null;
      throw ApiException(detail?.toString() ?? '请求失败');
    }
  }
}
