import { useState, useRef, useEffect } from 'react';
import { ChevronDown } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import { useLanguage } from '../hooks/useLanguage';

export function UserMenu() {
  const { user, logout } = useAuth();
  const { t } = useLanguage();
  const [isOpen, setIsOpen] = useState(false);
  const menuRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (menuRef.current && !menuRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    }

    if (isOpen) {
      document.addEventListener('mousedown', handleClickOutside);
      return () => document.removeEventListener('mousedown', handleClickOutside);
    }
  }, [isOpen]);

  const fullName = user?.name || 'User';

  return (
    <>
      {/* Separator */}
      <div 
        style={{ 
          width: '1px', 
          height: '20px', 
          backgroundColor: '#E0E0E0' 
        }} 
      />
      
      <div ref={menuRef} className="relative">
        <button
          onClick={() => setIsOpen(!isOpen)}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded transition-colors hover:bg-gray-50 max-w-[180px] sm:max-w-[220px]"
          style={{ color: '#5F5F5F' }}
          title={fullName}
        >
          <span className="text-sm truncate">{fullName}</span>
          <ChevronDown 
            size={16} 
            className="transition-transform"
            style={{ 
              transform: isOpen ? 'rotate(180deg)' : 'rotate(0deg)',
              color: '#9E9E9E'
            }}
          />
        </button>

        {isOpen && (
          <div
            className="absolute right-0 mt-1 rounded shadow-lg overflow-hidden z-50"
            style={{
              backgroundColor: '#FFFFFF',
              border: '1px solid #E0E0E0',
              minWidth: '160px'
            }}
          >
            <button
              onClick={() => {
                setIsOpen(false);
                logout();
              }}
              className="w-full text-left px-4 py-2.5 text-sm transition-colors hover:bg-gray-50"
              style={{ color: '#1A1A1A' }}
            >
              {t('user.signOut')}
            </button>
          </div>
        )}
      </div>
    </>
  );
}