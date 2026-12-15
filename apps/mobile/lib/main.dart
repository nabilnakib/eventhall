import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';
import 'explore.dart';
import 'inquiry.dart';

void main() {
  runApp(const ProviderScope(child: EventHallApp()));
}

class EventHallApp extends StatelessWidget {
  const EventHallApp({super.key});

  static const Color ivory = Color(0xFFFAF7F0);
  static const Color charcoal = Color(0xFF292724);
  static const Color champagne = Color(0xFFAD8A54);

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'EventHall',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        scaffoldBackgroundColor: ivory,
        colorScheme: ColorScheme.fromSeed(
          seedColor: champagne,
          brightness: Brightness.light,
        ),
        appBarTheme: const AppBarTheme(
          backgroundColor: ivory,
          foregroundColor: charcoal,
          elevation: 0,
          centerTitle: false,
        ),
        fontFamily: 'Georgia',
      ),
      home: const HomeShell(),
    );
  }
}

class HomeShell extends StatefulWidget {
  const HomeShell({super.key});

  @override
  State<HomeShell> createState() => _HomeShellState();
}

class _HomeShellState extends State<HomeShell> {
  int _selectedIndex = 0;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('EventHall'),
      ),
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: _buildSelectedPage(context),
        ),
      ),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _selectedIndex,
        onDestinationSelected: (int index) {
          setState(() {
            _selectedIndex = index;
          });
        },
        destinations: const <NavigationDestination>[
          NavigationDestination(
            icon: Icon(Icons.home_outlined),
            selectedIcon: Icon(Icons.home),
            label: 'Home',
          ),
          NavigationDestination(
            icon: Icon(Icons.explore_outlined),
            selectedIcon: Icon(Icons.explore),
            label: 'Explore',
          ),
          NavigationDestination(
            icon: Icon(Icons.event_outlined),
            selectedIcon: Icon(Icons.event),
            label: 'My Event',
          ),
          NavigationDestination(
            icon: Icon(Icons.person_outline),
            selectedIcon: Icon(Icons.person),
            label: 'Profile',
          ),
        ],
      ),
    );
  }

  Widget _buildSelectedPage(BuildContext context) {
    switch (_selectedIndex) {
      case 0:
        return _buildHomePage(context);
      case 1:
        return const ExploreView();
      case 2:
        return _buildPlaceholderPage(
          context,
          title: 'My Event',
          message: 'Sign in to view your inquiries, quotes and reservations.',
          icon: Icons.event_available_outlined,
        );
      case 3:
        return _buildPlaceholderPage(
          context,
          title: 'Your profile',
          message: 'Account settings and sign-in will be available here.',
          icon: Icons.account_circle_outlined,
        );
      default:
        return _buildHomePage(context);
    }
  }

  Widget _buildHomePage(BuildContext context) {
    return ListView(
      children: <Widget>[
        Text(
          'Beautiful occasions.\nEffortless bookings.',
          style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                fontWeight: FontWeight.bold,
                height: 1.2,
              ),
        ),
        const SizedBox(height: 16),
        const Text(
          'Find a space that makes your event unforgettable.',
          style: TextStyle(fontSize: 16),
        ),
        const SizedBox(height: 24),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(20),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: <Widget>[
                const Icon(Icons.auto_awesome_outlined, size: 32),
                const SizedBox(height: 12),
                Text(
                  'Discover your perfect venue',
                  style: Theme.of(context).textTheme.titleLarge,
                ),
                const SizedBox(height: 8),
                const Text(
                  'Explore event spaces and send an inquiry. An inquiry is a request only; your date is not reserved until EventHall confirms your booking.',
                ),
                const SizedBox(height: 16),
                FilledButton(
                  onPressed: () {
                    setState(() {
                      _selectedIndex = 1;
                    });
                  },
                  child: const Text('Explore spaces'),
                ),
                const SizedBox(height: 8),
                OutlinedButton(
                  onPressed: () => Navigator.push(
                    context,
                    MaterialPageRoute<void>(builder: (_) => const InquiryPage()),
                  ),
                  child: const Text('Check your date'),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildPlaceholderPage(
    BuildContext context, {
    required String title,
    required String message,
    required IconData icon,
  }) {
    return Center(
      child: Card(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: <Widget>[
              Icon(icon, size: 44),
              const SizedBox(height: 16),
              Text(
                title,
                style: Theme.of(context).textTheme.headlineSmall,
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 8),
              Text(message, textAlign: TextAlign.center),
            ],
          ),
        ),
      ),
    );
  }
}
