import { MessageSquare, Settings } from 'lucide-react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useState, useEffect } from 'react';
import { LanguageSwitcher } from './LanguageSwitcher';
import { UserMenu } from './UserMenu';
import { useLanguage } from '../hooks/useLanguage';
import { useAuth } from '../hooks/useAuth';

interface HeaderProps {
  isAdmin: boolean;
}

export function Header({ isAdmin }: HeaderProps) {
  const { t } = useLanguage();
  const navigate = useNavigate();
  const location = useLocation();
  const [isLargeScreen, setIsLargeScreen] = useState(window.innerWidth >= 600);

  useEffect(() => {
    const handleResize = () => {
      setIsLargeScreen(window.innerWidth >= 600);
    };

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  return (
    <header 
      className="flex items-center justify-between px-4 md:px-6 shrink-0"
      style={{ 
        height: '48px',
        backgroundColor: '#FFFFFF',
        borderBottom: '1px solid #E0E0E0'
      }}
    >
      {/* Left side: Title + Admin Navigation (only for admin) */}
      <div className="flex items-center gap-4 min-w-0">
        {/* Title - hidden on small screens */}
        {isLargeScreen && (
          <h1 className="text-base truncate" style={{ color: '#1A1A1A', fontWeight: 600 }}>
            {t('chat.title')}
          </h1>
        )}
        
        {/* Admin Navigation Tabs - only visible for admin */}
        {isAdmin && (
          <div className="flex gap-2">
            <button
              onClick={() => navigate('/admin')}
              className="flex items-center gap-2 px-3 py-1.5 rounded text-sm transition-colors"
              style={{
                backgroundColor: location.pathname === '/admin' ? '#F3F3F3' : 'transparent',
                color: '#1A1A1A',
                border: location.pathname === '/admin' ? '1px solid #E0E0E0' : '1px solid transparent'
              }}
              title={t('admin.panel')}
            >
              <Settings size={16} />
              {/* Text - hidden on small screens */}
              {isLargeScreen && (
                <span>{t('admin.panel')}</span>
              )}
            </button>
            <button
              onClick={() => navigate('/chat')}
              className="flex items-center gap-2 px-3 py-1.5 rounded text-sm transition-colors"
              style={{
                backgroundColor: location.pathname === '/chat' ? '#F3F3F3' : 'transparent',
                color: '#1A1A1A',
                border: location.pathname === '/chat' ? '1px solid #E0E0E0' : '1px solid transparent'
              }}
              title={t('admin.chat')}
            >
              <MessageSquare size={16} />
              {/* Text - hidden on small screens */}
              {isLargeScreen && (
                <span>{t('admin.chat')}</span>
              )}
            </button>
          </div>
        )}
      </div>
      
      {/* Right side: Language Switcher (admin only) + User Menu */}
      <div className="flex items-center gap-3 shrink-0">
        {isAdmin && <LanguageSwitcher />}
        <UserMenu />
      </div>
    </header>
  );
}