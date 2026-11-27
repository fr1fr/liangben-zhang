import 'package:material_ui/material_ui.dart';

void main() {
  runApp(const LiangbenApp());
}

class LiangbenApp extends StatelessWidget {
  const LiangbenApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: '两本账',
      theme: ThemeData(
        colorScheme: .fromSeed(seedColor: Colors.teal),
      ),
      home: const HomePage(),
    );
  }
}

class HomePage extends StatelessWidget {
  const HomePage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('两本账'),
      ),
      body: const Center(
        child: Text('两本账'),
      ),
    );
  }
}
