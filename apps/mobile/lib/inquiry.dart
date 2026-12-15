import 'package:material_ui/material_ui.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'api.dart';

class InquiryPage extends ConsumerStatefulWidget {
  const InquiryPage({super.key});
  @override
  ConsumerState<InquiryPage> createState() => _InquiryPageState();
}

class _InquiryPageState extends ConsumerState<InquiryPage> {
  final form = GlobalKey<FormState>();
  final guests = TextEditingController(), name = TextEditingController();
  final email = TextEditingController(), message = TextEditingController();
  String type = 'Wedding';
  DateTime? date;
  TimeOfDay start = const TimeOfDay(hour: 18, minute: 0), end = const TimeOfDay(hour: 22, minute: 0);
  bool busy = false;
  String? error, reference;

  @override
  void dispose() {
    for (final c in [guests, name, email, message]) {
      c.dispose();
    }
    super.dispose();
  }

  // Venue time (Asia/Dhaka, no daylight saving).
  String venueTime(TimeOfDay t) {
    String two(int n) => n.toString().padLeft(2, '0');
    return '${date!.year}-${two(date!.month)}-${two(date!.day)}T${two(t.hour)}:${two(t.minute)}:00+06:00';
  }

  Future<void> pickDate() async {
    final now = DateTime.now();
    final d = await showDatePicker(context: context, firstDate: now, lastDate: now.add(const Duration(days: 730)));
    if (d != null && mounted) setState(() => date = d);
  }

  Future<void> pickTime(bool isStart) async {
    final t = await showTimePicker(context: context, initialTime: isStart ? start : end);
    if (t != null && mounted) setState(() => isStart ? start = t : end = t);
  }

  Future<void> submit() async {
    if (!form.currentState!.validate()) return;
    if (date == null) {
      setState(() => error = 'Choose a date.');
      return;
    }
    setState(() {
      busy = true;
      error = null;
    });
    try {
      final code = await ref.read(repositoryProvider).sendInquiry({
        'event_type': type,
        'preferred_start': venueTime(start),
        'preferred_end': venueTime(end),
        'guest_count': int.parse(guests.text),
        'contact_name': name.text,
        'contact_email': email.text.trim(),
        'message': message.text,
      });
      if (mounted) setState(() => reference = code);
    } on ApiException catch (e) {
      if (mounted) setState(() => error = e.message);
    } catch (_) {
      if (mounted) setState(() => error = 'Could not confirm it was sent. Check your connection and try again.');
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  Widget field(TextEditingController c, String label, String? Function(String) check,
          {TextInputType? keyboard, int lines = 1}) =>
      TextFormField(
          controller: c,
          keyboardType: keyboard,
          maxLines: lines,
          decoration: InputDecoration(labelText: label),
          validator: (v) => check(v?.trim() ?? ''));

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('Check your date')),
        body: SafeArea(
          child: reference != null
              ? Padding(
                  padding: const EdgeInsets.all(24),
                  child: Text('Inquiry received: $reference\n\nThis is not a reservation or date confirmation.'))
              : Form(
                  key: form,
                  child: SingleChildScrollView(
                    padding: const EdgeInsets.all(24),
                    child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                      DropdownButtonFormField<String>(
                        initialValue: type,
                        decoration: const InputDecoration(labelText: 'Event type'),
                        items: [
                          for (final t in ['Wedding', 'Birthday', 'Corporate', 'Private event', 'Other'])
                            DropdownMenuItem(value: t, child: Text(t))
                        ],
                        onChanged: (v) => type = v!,
                      ),
                      TextButton(
                          onPressed: pickDate,
                          child: Text(date == null ? 'Choose date' : venueTime(start).substring(0, 10))),
                      TextButton(onPressed: () => pickTime(true), child: Text('Starts ${start.format(context)}')),
                      TextButton(onPressed: () => pickTime(false), child: Text('Ends ${end.format(context)}')),
                      field(guests, 'Guest count', (v) => (int.tryParse(v) ?? 0) > 0 ? null : 'Enter a number above 0',
                          keyboard: TextInputType.number),
                      field(name, 'Your name', (v) => v.length >= 2 ? null : 'Enter your name'),
                      field(email, 'Email', (v) => v.contains('@') ? null : 'Enter a valid email',
                          keyboard: TextInputType.emailAddress),
                      field(message, 'Message (optional)', (_) => null, lines: 3),
                      const SizedBox(height: 16),
                      if (error != null) Semantics(liveRegion: true, child: Text(error!)),
                      FilledButton(onPressed: busy ? null : submit, child: Text(busy ? 'Sending…' : 'Send inquiry')),
                    ]),
                  ),
                ),
        ),
      );
}
