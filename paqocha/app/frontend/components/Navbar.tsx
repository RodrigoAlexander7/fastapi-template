'use client';
import React, { useState, useEffect } from 'react';

export default function Navbar() {
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [isLargeScreen, setIsLargeScreen] = useState(false);

  useEffect(() => {
    setIsLargeScreen(window.innerWidth >= 768);

    const handleResize = () => {
      setIsLargeScreen(window.innerWidth >= 768);
    };

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  const navLinks = [
    { label: 'Learn Watching', href: '/learn-watching/en' },
    { label: 'Translator', href: '#' },
    { label: 'Assistant', href: '#' },
  ];

  return (
    <nav
      className="w-full px-8 py-4 flex items-center justify-between"
      style={{
        backgroundColor: 'var(--background)',
      }}
    >
      {/* Logo - Desktop version (Link) */}
      {isLargeScreen && (
        <a
          href="/"
          className="font-semibold text-lg hover:opacity-80 transition-opacity"
          style={{ 
            color: 'var(--foreground)',
          }}
        >
          Paqocha
        </a>
      )}

      {/* Logo - Mobile version (Menu Button) */}
      {!isLargeScreen && (
        <button
          onClick={() => setIsMenuOpen(!isMenuOpen)}
          className="font-semibold text-lg hover:opacity-80 transition-opacity"
          style={{ 
            color: 'var(--foreground)',
            background: 'transparent',
            border: 'none',
            cursor: 'pointer',
            padding: 0,
          }}
        >
          Paqocha
        </button>
      )}

      {/* Navigation Links Container - Hidden on mobile */}
      <div
        className="flex items-center gap-6 px-2 py-2 rounded-full"
        style={{
          backgroundColor: 'var(--background-container)',
          display: 'none',
        }}
        data-navbar-links
      >
        {navLinks.map((link) => (
          <a
            key={link.label}
            href={link.href}
            className="navbar-link font-semibold px-4 py-2 rounded-full"
          >
            {link.label}
          </a>
        ))}
      </div>

      {/* Buttons Container */}
      <div
        className="flex items-center gap-6 px-2 py-2 rounded-full"
        style={{
          backgroundColor: 'var(--background-container)',
        }}
      >
        <a
          href="/login"
          className="px-6 py-2 rounded-full font-semibold transition-all duration-200 hover:opacity-90"
          style={{
            backgroundColor: 'var(--primary)',
            color: 'var(--background)',
            border: 'none',
            cursor: 'pointer',
          }}
        >
          Sign in
        </a>
      </div>

      {/* Overlay Backdrop - Mobile */}
      {isMenuOpen && (
        <div
          onClick={() => setIsMenuOpen(false)}
          style={{
            position: 'fixed',
            top: '0',
            left: '0',
            right: '0',
            bottom: '0',
            backgroundColor: 'rgba(0, 0, 0, 0.5)',
            zIndex: '999',
          }}
        />
      )}

      {/* Floating Menu - Mobile */}
      {isMenuOpen && (
        <div
          style={{
            position: 'fixed',
            top: '0',
            left: '0',
            right: '0',
            backgroundColor: 'var(--background-container)',
            display: 'flex',
            flexDirection: 'column',
            padding: '20px',
            gap: '12px',
            zIndex: 1000,
            borderBottom: '1px solid var(--border)',
          }}
          data-mobile-menu
        >
          {navLinks.map((link) => (
            <a
              key={link.label}
              href={link.href}
              className="navbar-link font-semibold px-4 py-3 rounded-full"
              style={{
                display: 'block',
                textAlign: 'center',
              }}
              onClick={() => setIsMenuOpen(false)}
            >
              {link.label}
            </a>
          ))}
        </div>
      )}

      {/* Styles */}
      <style>{`
        @media (min-width: 768px) {
          div[data-navbar-links] {
            display: flex !important;
          }

          div[data-mobile-menu] {
            display: none !important;
          }
        }
      `}</style>
    </nav>
  );
}
