import { createContext, useContext, useState, ReactNode } from 'react';

type Language = 'sk' | 'en';

interface LanguageContextType {
  language: Language;
  setLanguage: (lang: Language) => void;
  t: (key: string) => string;
}

const translations = {
  sk: {
    // Role Selection
    'role.title': 'Magna HR ChatBot',
    'role.subtitle': 'Vyberte rolu pre pokračovanie (dočasná demo obrazovka)',
    'role.user': 'Pokračovať ako Používateľ',
    'role.admin': 'Pokračovať ako Administrátor',
    
    // Chat
    'chat.title': 'Magna Chat',
    'chat.input.placeholder': 'Napíšte svoju HR otázku...',
    'chat.send': 'Odoslať',
    'chat.scrollToBottom': 'Prejsť na koniec',
    'chat.welcome': 'Ahoj! Som váš HR asistent. Môžem vám pomôcť s otázkami o benefitoch, dovolenke, mzde, politikách a ďalšom. Ako vám môžem pomôcť?',
    
    // User
    'user.signOut': 'Odhlásiť sa',
    
    // Admin
    'admin.panel': 'Admin Panel',
    'admin.chat': 'Chat',
    'admin.stats.title': 'Štatistiky',
    'admin.stats.activeUsers': 'Aktívni používatelia teraz',
    'admin.stats.monthlyUsers': 'Používatelia tento mesiac',
    'admin.stats.totalUsersAllTime': 'Používatelia za celý čas',
    'admin.stats.knowledgeFiles': 'Súbory vedomostnej bázy',
    'admin.files.title': 'Súbory vedomostnej bázy',
    'admin.files.upload': 'Nahrať súbor',
    'admin.files.dragDrop': 'Pretiahnite súbory sem',
    'admin.files.or': 'alebo',
    'admin.files.choose': 'Vybrať súbor',
    'admin.files.uploading': 'Nahrávam...',
    'admin.files.delete': 'Zmazať',
    'admin.files.confirm': 'Potvrdiť',
    'admin.files.empty': 'Zatiaľ neboli nahrané žiadne súbory',
    'admin.files.note': 'Poznámka: Nahranie súboru s rovnakým názvom prepíše existujúci súbor.',
    
    // Bot responses
    'bot.vacation': 'Dovolenku môžete požiadať prostredníctvom portálu zamestnancov. Váš aktuálny zostatok PTO je 15 dní. Ak chcete podať žiadosť, prejdite na HR Portál > Dovolenka > Nová žiadosť. Žiadosti by sa mali podávať aspoň 2 týždne vopred, ak je to možné.',
    'bot.benefits': 'Magna ponúka komplexné benefity vrátane zdravotného poistenia, zubného, zrakového poistenia a 401(k) príspevku. Zhrnutie vašich benefitov si môžete pozrieť na HR Portáli v sekcii "Moje benefity". Obdobie otvoreného zápisu je od 1. do 15. novembra každého roka.',
    'bot.payroll': 'Výplaty sú spracovávané každé dva týždne v piatok. Výplatné pásky a daňové dokumenty si môžete pozrieť na HR Portáli v sekcii "Odmeny". V prípade otázok týkajúcich sa výplat kontaktujte payroll@magna.com.',
    'bot.policy': 'Príručka zamestnanca je k dispozícii na HR Portáli v sekcii "Firemné politiky". Zahŕňa pracovné politiky, kódex správania a firemné postupy. Ak potrebujete objasnenie k akejkoľvek politike, neváhajte sa opýtať.',
    'bot.default': 'Ďakujem za vašu otázku. Môžem vám pomôcť s HR otázkami, ako je dovolenka, benefity, výplaty, firemné politiky a všeobecné HR postupy. Ako vám môžem dnes pomôcť?',
  },
  en: {
    // Role Selection
    'role.title': 'Magna HR ChatBot',
    'role.subtitle': 'Select a role to continue (temporary demo screen)',
    'role.user': 'Continue as User',
    'role.admin': 'Continue as Admin',
    
    // Chat
    'chat.title': 'Magna Chat',
    'chat.input.placeholder': 'Type your HR question here...',
    'chat.send': 'Send',
    'chat.scrollToBottom': 'Scroll to bottom',
    'chat.welcome': 'Hello! I\'m your HR assistant. I can help you with questions about benefits, time off, payroll, policies, and more. How can I help you today?',
    
    // User
    'user.signOut': 'Sign out',
    
    // Admin
    'admin.panel': 'Admin Panel',
    'admin.chat': 'Chat',
    'admin.stats.title': 'Statistics',
    'admin.stats.activeUsers': 'Active Users Now',
    'admin.stats.monthlyUsers': 'Users This Month',
    'admin.stats.totalUsersAllTime': 'Total Users All Time',
    'admin.stats.knowledgeFiles': 'Knowledge Base Files',
    'admin.files.title': 'Knowledge Base Files',
    'admin.files.upload': 'Upload File',
    'admin.files.dragDrop': 'Drag and drop files here',
    'admin.files.or': 'or',
    'admin.files.choose': 'Choose File',
    'admin.files.uploading': 'Uploading...',
    'admin.files.delete': 'Delete',
    'admin.files.confirm': 'Confirm',
    'admin.files.empty': 'No files uploaded yet',
    'admin.files.note': 'Note: Uploading a file with the same name will overwrite the existing file.',
    
    // Bot responses
    'bot.vacation': 'You can request vacation time through the employee portal. Your current PTO balance is 15 days. To submit a request, navigate to HR Portal > Time Off > New Request. Requests should be submitted at least 2 weeks in advance when possible.',
    'bot.benefits': 'Magna offers comprehensive benefits including health insurance, dental, vision, and 401(k) matching. You can view your benefits summary in the HR Portal under "My Benefits". Open enrollment period is November 1-15 each year.',
    'bot.payroll': 'Payroll is processed bi-weekly on Fridays. You can view your pay stubs and tax documents in the HR Portal under "Compensation". For payroll questions, contact payroll@magna.com.',
    'bot.policy': 'The employee handbook is available in the HR Portal under "Company Policies". It covers workplace policies, code of conduct, and company procedures. If you need clarification on any policy, feel free to ask.',
    'bot.default': 'Thank you for your question. I can help you with HR-related inquiries such as time off, benefits, payroll, company policies, and general HR procedures. How can I assist you today?',
  }
};

const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

export function LanguageProvider({ children }: { children: ReactNode }) {
  const [language, setLanguage] = useState<Language>('sk');

  const t = (key: string): string => {
    return translations[language][key] || key;
  };

  return (
    <LanguageContext.Provider value={{ language, setLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  const context = useContext(LanguageContext);
  if (!context) {
    throw new Error('useLanguage must be used within LanguageProvider');
  }
  return context;
}