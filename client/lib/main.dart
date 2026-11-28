import 'package:flutter/foundation.dart';
import 'package:material_ui/material_ui.dart';

import 'api.dart';

void main() {
  runApp(const LiangbenApp());
}

class LiangbenApp extends StatefulWidget {
  const LiangbenApp({super.key});

  @override
  State<LiangbenApp> createState() => _LiangbenAppState();
}

class _LiangbenAppState extends State<LiangbenApp> {
  final Api _api = Api();
  bool _loggedIn = false;

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: '两本账',
      theme: ThemeData(colorScheme: .fromSeed(seedColor: Colors.teal)),
      home: _loggedIn
          ? HomePage(api: _api, onLogout: () => setState(() => _loggedIn = false))
          : AuthPage(api: _api, onDone: () => setState(() => _loggedIn = true)),
    );
  }
}

class AuthPage extends StatefulWidget {
  const AuthPage({super.key, required this.api, required this.onDone});

  final Api api;
  final VoidCallback onDone;

  @override
  State<AuthPage> createState() => _AuthPageState();
}

class _AuthPageState extends State<AuthPage> {
  final _email = TextEditingController();
  final _password = TextEditingController();
  String? _error;
  bool _busy = false;

  Future<void> _submit(bool register) async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      if (register) {
        await widget.api.register(_email.text.trim(), _password.text);
      } else {
        await widget.api.login(_email.text.trim(), _password.text);
      }
      widget.onDone();
    } on ApiException catch (error) {
      setState(() => _error = error.message);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('两本账')),
      body: ListView(
        padding: const EdgeInsets.all(24),
        children: [
          TextField(controller: _email, decoration: const InputDecoration(labelText: '邮箱')),
          TextField(
            controller: _password,
            obscureText: true,
            decoration: const InputDecoration(labelText: '密码，至少 8 位'),
          ),
          if (_error != null) Text(_error!, style: const TextStyle(color: Colors.red)),
          const SizedBox(height: 16),
          FilledButton(
            onPressed: _busy ? null : () => _submit(false),
            child: const Text('登录'),
          ),
          TextButton(
            onPressed: _busy ? null : () => _submit(true),
            child: const Text('注册'),
          ),
        ],
      ),
    );
  }
}

class HomePage extends StatefulWidget {
  const HomePage({super.key, required this.api, required this.onLogout});

  final Api api;
  final VoidCallback onLogout;

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  int? _ledgerId;
  Map<String, dynamic>? _summary;
  List<Map<String, dynamic>> _rows = [];
  String? _error;

  String get _month {
    final now = DateTime.now();
    return '${now.year}-${now.month.toString().padLeft(2, '0')}';
  }

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final ledgers = await widget.api.ledgers();
      final ledgerId = ledgers.first['id'] as int;
      final summary = await widget.api.summary(ledgerId, _month);
      final rows = await widget.api.transactions(ledgerId, _month);
      setState(() {
        _ledgerId = ledgerId;
        _summary = summary;
        _rows = rows;
        _error = null;
      });
    } on ApiException catch (error) {
      setState(() => _error = error.message);
    }
  }

  Future<void> _add() async {
    final ledgerId = _ledgerId;
    if (ledgerId == null) return;
    final saved = await Navigator.of(context).push<bool>(
      MaterialPageRoute(builder: (_) => EditPage(api: widget.api, ledgerId: ledgerId)),
    );
    if (saved == true) _load();
  }

  @override
  Widget build(BuildContext context) {
    final summary = _summary;
    return Scaffold(
      appBar: AppBar(
        title: const Text('两本账'),
        actions: [TextButton(onPressed: widget.onLogout, child: const Text('退出'))],
      ),
      body: _error != null
          ? Center(child: Text(_error!))
          : ListView(
              children: [
                if (summary != null)
                  Padding(
                    padding: const EdgeInsets.all(16),
                    child: Text(
                      '本月支出 ${_yuan(summary['expense_cents'] as int)}  收入 ${_yuan(summary['income_cents'] as int)}',
                    ),
                  ),
                for (final row in _rows)
                  ListTile(
                    title: Text(_title(row)),
                    trailing: Text(_yuan(row['amount_cents'] as int)),
                  ),
              ],
            ),
      floatingActionButton: FloatingActionButton(onPressed: _add, child: const Icon(Icons.add)),
    );
  }

  String _title(Map<String, dynamic> row) {
    final type = row['type'] as String;
    if (type == 'transfer') return '转账';
    return (row['category_name'] as String?) ?? type;
  }
}

class EditPage extends StatefulWidget {
  const EditPage({super.key, required this.api, required this.ledgerId});

  final Api api;
  final int ledgerId;

  @override
  State<EditPage> createState() => _EditPageState();
}

class _EditPageState extends State<EditPage> {
  final _amount = TextEditingController();
  String _type = 'expense';
  List<Map<String, dynamic>> _categories = [];
  List<Map<String, dynamic>> _accounts = [];
  int? _categoryId;
  int? _accountId;
  int? _toAccountId;
  String? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final categories = await widget.api.categories(widget.ledgerId);
    final accounts = await widget.api.accounts(widget.ledgerId);
    setState(() {
      _categories = categories;
      _accounts = accounts;
      _accountId = accounts.first['id'] as int;
      _toAccountId = accounts.length > 1 ? accounts[1]['id'] as int : null;
      _categoryId = _firstCategory('expense');
    });
  }

  int? _firstCategory(String kind) {
    for (final item in _categories) {
      if (item['kind'] == kind) return item['id'] as int;
    }
    return null;
  }

  Future<void> _save() async {
    final cents = _cents(_amount.text);
    if (cents == null) {
      setState(() => _error = '金额不对');
      return;
    }
    try {
      await widget.api.addTransaction({
        'ledger_id': widget.ledgerId,
        'type': _type,
        'amount_cents': cents,
        'account_id': _accountId,
        'to_account_id': _type == 'transfer' ? _toAccountId : null,
        'category_id': _type == 'transfer' ? null : _categoryId,
      });
      if (mounted) Navigator.of(context).pop(true);
    } on ApiException catch (error) {
      setState(() => _error = error.message);
    }
  }

  @override
  Widget build(BuildContext context) {
    final kind = _type == 'income' ? 'income' : 'expense';
    return Scaffold(
      appBar: AppBar(title: const Text('记一笔')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          DropdownButton<String>(
            value: _type,
            items: const [
              DropdownMenuItem(value: 'expense', child: Text('支出')),
              DropdownMenuItem(value: 'income', child: Text('收入')),
              DropdownMenuItem(value: 'transfer', child: Text('转账')),
            ],
            onChanged: (value) {
              if (value == null) return;
              setState(() {
                _type = value;
                _categoryId = _firstCategory(value == 'income' ? 'income' : 'expense');
              });
            },
          ),
          TextField(controller: _amount, decoration: const InputDecoration(labelText: '金额（元）')),
          DropdownButton<int>(
            value: _accountId,
            items: [
              for (final account in _accounts)
                DropdownMenuItem(value: account['id'] as int, child: Text(account['name'] as String)),
            ],
            onChanged: (value) => setState(() => _accountId = value),
          ),
          if (_type == 'transfer')
            DropdownButton<int>(
              value: _toAccountId,
              items: [
                for (final account in _accounts)
                  DropdownMenuItem(value: account['id'] as int, child: Text('转到 ${account['name']}')),
              ],
              onChanged: (value) => setState(() => _toAccountId = value),
            ),
          if (_type != 'transfer')
            DropdownButton<int>(
              value: _categoryId,
              items: [
                for (final category in _categories.where((item) => item['kind'] == kind))
                  DropdownMenuItem(value: category['id'] as int, child: Text(category['name'] as String)),
              ],
              onChanged: (value) => setState(() => _categoryId = value),
            ),
          if (_error != null) Text(_error!, style: const TextStyle(color: Colors.red)),
          FilledButton(onPressed: _save, child: const Text('保存')),
        ],
      ),
    );
  }
}

String _yuan(int cents) => (cents / 100).toStringAsFixed(2);

int? _cents(String text) {
  final value = text.trim();
  if (!RegExp(r'^\d+(\.\d{1,2})?$').hasMatch(value)) return null;
  final parts = value.split('.');
  final yuan = int.parse(parts[0]);
  final fen = parts.length == 1 ? 0 : int.parse(parts[1].padRight(2, '0'));
  final cents = yuan * 100 + fen;
  return cents == 0 ? null : cents;
}
