import { useState, KeyboardEvent, useRef, useEffect } from 'react';
import { Send } from 'lucide-react';
import { useLanguage } from '../hooks/useLanguage';

interface ChatInputProps {
  onSend: (message: string) => void;
  disabled?: boolean;
}

export function ChatInput({ onSend, disabled = false }: ChatInputProps) {
  const [input, setInput] = useState('');
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const { t } = useLanguage();

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      const newHeight = Math.min(textareaRef.current.scrollHeight, 120);
      textareaRef.current.style.height = `${newHeight}px`;
      
      if (textareaRef.current.scrollHeight > 120) {
        textareaRef.current.style.overflowY = 'auto';
      } else {
        textareaRef.current.style.overflowY = 'hidden';
      }
    }
  }, [input]);

  const handleSend = () => {
    if (input.trim() && !disabled) {
      onSend(input.trim());
      setInput('');
    }
  };

  const handleKeyPress = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div 
      className="shrink-0 px-4 py-4"
      style={{ 
        backgroundColor: '#FFFFFF',
        borderTop: '1px solid #E0E0E0'
      }}
    >
      <div 
        className="max-w-4xl mx-auto"
        style={{
          display: 'flex',
          flexDirection: 'row',
          alignItems: 'flex-end',
          gap: '12px',
        }}
      >
        <div 
          className="flex-1 relative"
          style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'flex-end',
          }}
        >
          <textarea
            ref={textareaRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            disabled={disabled}
            placeholder={t('chat.input.placeholder')}
            rows={1}
            className="w-full rounded resize-none focus:outline-none transition-all"
            style={{
              backgroundColor: '#FFFFFF',
              border: '1px solid #E0E0E0',
              color: '#1A1A1A',
              minHeight: '44px',
              height: '44px',
              maxHeight: '120px',
              padding: '12px 14px',
              overflowY: 'hidden',
              scrollbarWidth: 'thin',
              scrollbarColor: '#E0E0E0 transparent',
              borderRadius: '8px'
            }}
            onFocus={(e) => {
              e.currentTarget.style.borderColor = '#E22E2F';
              e.currentTarget.style.boxShadow = '0 0 0 1px #E22E2F';
            }}
            onBlur={(e) => {
              e.currentTarget.style.borderColor = '#E0E0E0';
              e.currentTarget.style.boxShadow = 'none';
            }}
          />
          <style>{`
            textarea::-webkit-scrollbar {
              width: 6px;
            }
            textarea::-webkit-scrollbar-track {
              background: transparent;
            }
            textarea::-webkit-scrollbar-thumb {
              background-color: #E0E0E0;
              border-radius: 3px;
            }
            textarea::-webkit-scrollbar-thumb:hover {
              background-color: #C0C0C0;
            }
          `}</style>
        </div>
        
        <button
          onClick={handleSend}
          disabled={disabled || !input.trim()}
          className="transition-opacity disabled:opacity-40 disabled:cursor-not-allowed hover:opacity-90"
          style={{
            backgroundColor: '#E22E2F',
            color: '#FFFFFF',
            width: '48px',
            height: '48px',
            minHeight: '48px',
            borderRadius: '8px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            flexShrink: 0,
            border: 'none',
            cursor: disabled || !input.trim() ? 'not-allowed' : 'pointer',
            alignSelf: 'flex-end',
          }}
        >
          <Send size={18} />
        </button>
      </div>
    </div>
  );
}