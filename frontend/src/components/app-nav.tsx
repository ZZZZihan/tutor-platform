'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';

export function AppNav() {
  const pathname = usePathname();
  const router = useRouter();
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [userName, setUserName] = useState('');

  useEffect(() => {
    const token = localStorage.getItem('token');
    const userStr = localStorage.getItem('user');
    if (token && userStr) {
      try {
        const user = JSON.parse(userStr);
        setIsLoggedIn(true);
        setUserName(user.full_name);
      } catch {
        setIsLoggedIn(false);
      }
    } else {
      setIsLoggedIn(false);
    }
  }, [pathname]);

  const menuItems = [
    { key: '/classes', label: '我的班级', href: '/classes' },
    { key: '/reminders', label: '我的提醒', href: '/reminders' },
  ];

  const activeKey = pathname?.startsWith('/classes') ? '/classes' :
                   pathname?.startsWith('/reminders') ? '/reminders' : '/';

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setIsLoggedIn(false);
    router.push('/login');
  };

  return (
    <header style={{
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      padding: '0 24px',
      background: '#001529',
      height: 64,
    }}>
      <div style={{ display: 'flex', alignItems: 'center' }}>
        <Link href="/" style={{ color: 'white', fontSize: '20px', fontWeight: 'bold', textDecoration: 'none', marginRight: 40 }}>
          Tutor 平台
        </Link>
        <nav style={{ display: 'flex', gap: 24 }}>
          {menuItems.map(item => (
            <Link
              key={item.key}
              href={item.href}
              style={{
                color: activeKey === item.key ? '#1890ff' : 'rgba(255,255,255,0.65)',
                textDecoration: 'none',
                padding: '8px 16px',
                borderRadius: 4,
                background: activeKey === item.key ? 'rgba(255,255,255,0.1)' : 'transparent',
              }}
            >
              {item.label}
            </Link>
          ))}
        </nav>
      </div>
      <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
        {isLoggedIn ? (
          <>
            <Link href="/profile" style={{ color: 'rgba(255,255,255,0.65)', textDecoration: 'none' }}>
              {userName}
            </Link>
            <button
              onClick={handleLogout}
              style={{
                background: 'transparent',
                border: '1px solid rgba(255,255,255,0.35)',
                color: 'rgba(255,255,255,0.65)',
                padding: '4px 12px',
                borderRadius: 4,
                cursor: 'pointer',
              }}
            >
              退出
            </button>
          </>
        ) : (
          <>
            <Link href="/login" style={{ color: 'rgba(255,255,255,0.65)', textDecoration: 'none' }}>
              登录
            </Link>
            <Link href="/register" style={{
              background: '#1890ff',
              color: 'white',
              padding: '4px 16px',
              borderRadius: 4,
              textDecoration: 'none',
            }}>
              注册
            </Link>
          </>
        )}
      </div>
    </header>
  );
}
