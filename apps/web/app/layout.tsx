import './globals.css';
import type { Metadata } from 'next';
export const metadata: Metadata = { title: 'EventHall | Beautiful occasions. Effortless bookings.', description: 'Discover elegant event spaces and enquire about your date with EventHall.' };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) { return <html lang="en"><body>{children}</body></html>; }
