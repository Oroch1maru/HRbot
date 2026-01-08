import { useLanguage } from '../hooks/useLanguage';

export function LanguageSwitcher() {
  const { language, setLanguage } = useLanguage();

  return (
    <div className="flex items-center gap-2 text-sm">
      <button
        onClick={() => setLanguage('sk')}
        className="transition-colors"
        style={{
          color: language === 'sk' ? '#E22E2F' : '#5F5F5F',
          fontWeight: language === 'sk' ? 600 : 400,
          textDecoration: language === 'sk' ? 'underline' : 'none',
          textUnderlineOffset: '4px',
          cursor: 'pointer',
          background: 'none',
          border: 'none',
          padding: 0
        }}
      >
        SK
      </button>
      <span style={{ color: '#E0E0E0' }}>|</span>
      <button
        onClick={() => setLanguage('en')}
        className="transition-colors"
        style={{
          color: language === 'en' ? '#E22E2F' : '#5F5F5F',
          fontWeight: language === 'en' ? 600 : 400,
          textDecoration: language === 'en' ? 'underline' : 'none',
          textUnderlineOffset: '4px',
          cursor: 'pointer',
          background: 'none',
          border: 'none',
          padding: 0
        }}
      >
        EN
      </button>
    </div>
  );
}
