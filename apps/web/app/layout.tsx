import './globals.css';
import type { Metadata } from 'next';
import Script from 'next/script';

export const metadata: Metadata = {
  title: 'EventHall | Beautiful occasions. Effortless bookings.',
  description: 'Discover elegant event spaces and enquire about your date with EventHall.',
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>
        {children}
        <Script
          src="https://chattermate.ai/widget/v1/loader.js"
          data-agent="agt_7c3cd2dfc95e710f88be82ac"
          strategy="afterInteractive"
        />
      </body>
    </html>
  );
}
}
