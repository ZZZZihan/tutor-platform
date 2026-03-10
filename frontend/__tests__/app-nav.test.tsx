import React from 'react';
import { render, screen } from '@testing-library/react';
import { AppNav } from '../src/components/app-nav';

describe('AppNav', () => {
  it('renders platform name', () => {
    render(<AppNav />);
    expect(screen.getByText('Tutor 平台')).toBeInTheDocument();
  });

  it('renders navigation menu items', () => {
    render(<AppNav />);
    expect(screen.getByText('我的班级')).toBeInTheDocument();
    expect(screen.getByText('我的提醒')).toBeInTheDocument();
  });

  it('has correct menu structure', () => {
    const { container } = render(<AppNav />);
    const menuItems = container.querySelectorAll('.ant-menu-item');
    expect(menuItems.length).toBeGreaterThanOrEqual(2);
  });
});
