import './globals.css';
import { Sidebar } from '@/components/Sidebar';

export const metadata = {
  title: 'Banking Risk Analytics & Financial Intelligence System',
  description: 'Enterprise internal banking risk analytics and portfolio intelligence platform',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="flex min-h-screen bg-slate-50 antialiased font-sans">
        <Sidebar />
        <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
          {children}
        </div>
      </body>
    </html>
  );
}
