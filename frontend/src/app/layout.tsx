import type { ReactNode } from 'react';
import { Inter } from 'next/font/google';
import { AppNav } from '@/components/app-nav';

const inter = Inter({ subsets: ['latin'] });

export default function RootLayout({
  children,
}: {
  children: ReactNode;
}) {
  return (
    <html lang="zh-CN">
      <body className={inter.className}>
        <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
          <AppNav />
          <main style={{ padding: '24px 50px', background: '#f0f2f5', flex: 1 }}>
            <div style={{ background: '#fff', padding: 24, minHeight: '80vh', borderRadius: '8px' }}>
              {children}
            </div>
          </main>
          <footer style={{ textAlign: 'center', background: '#fff', padding: '16px' }}>
            Tutor 平台 ©2026 Created for Education
          </footer>
        </div>
      </body>
    </html>
  );
}
