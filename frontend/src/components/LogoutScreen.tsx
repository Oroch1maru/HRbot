import { useLanguage } from '../hooks/useLanguage';

export function LogoutScreen() {
  const { t } = useLanguage();

  return (
    <div className="flex items-center justify-center h-screen" style={{ backgroundColor: '#F7F7F7' }}>
      <div className="text-center">
        <div 
          className="animate-spin rounded-full h-12 w-12 border-b-2 mx-auto mb-4" 
          style={{ borderColor: '#E22E2F' }}
        ></div>
        <p className="text-lg font-medium" style={{ color: '#1A1A1A' }}>
          Signing out...
        </p>
        <p className="text-sm mt-2" style={{ color: '#5F5F5F' }}>
          Please wait
        </p>
      </div>
    </div>
  );
}
