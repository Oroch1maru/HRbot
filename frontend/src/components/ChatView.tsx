import { useState, useRef, useEffect } from 'react';
import { ChatMessage } from './ChatMessage';
import { ChatInput } from './ChatInput';
import { ChevronDown } from 'lucide-react';
import { TypingBotMessage } from './TypingBotMessage';
import { ThinkingIndicator } from './ThinkingIndicator';
import { useLanguage } from '../hooks/useLanguage';
import { apiClient } from '../api/client';

interface Message {
  id: string;
  type: 'user' | 'bot' | 'error';
  content: string;
  timestamp: Date;
  isTyping?: boolean;
}

export function ChatView() {
  const { t } = useLanguage();
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      type: 'bot',
      content: t('chat.welcome'),
      timestamp: new Date()
    }
  ]);
  const [isThinking, setIsThinking] = useState(false);
  const [typingMessageId, setTypingMessageId] = useState<string | null>(null);
  const [showScrollButton, setShowScrollButton] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const chatContainerRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    if (!showScrollButton) {
      scrollToBottom();
    }
  }, [messages, showScrollButton]);

  const handleScroll = () => {
    if (chatContainerRef.current) {
      const { scrollTop, scrollHeight, clientHeight } = chatContainerRef.current;
      const isNearBottom = scrollHeight - scrollTop - clientHeight < 100;
      setShowScrollButton(!isNearBottom);
    }
  };

  const handleSendMessage = async (content: string) => {
    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setIsThinking(true);

    try {
      // Call backend API
      const response = await apiClient.sendMessage(content);
      
      const botMessageId = (Date.now() + 1).toString();
      const botMessage: Message = {
        id: botMessageId,
        type: 'bot',
        content: response.answer || 'Sorry, I could not process your request.',
        timestamp: new Date(),
        isTyping: true
      };

      setIsThinking(false);
      setTypingMessageId(botMessageId);
      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error('Failed to send message:', error);
      
      const errorMessageId = (Date.now() + 1).toString();
      const errorMessage: Message = {
        id: errorMessageId,
        type: 'error',
        content: 'Sorry, something went wrong. Please try again.',
        timestamp: new Date()
      };

      setIsThinking(false);
      setMessages(prev => [...prev, errorMessage]);
    }
  };

  const handleTypingComplete = (id: string) => {
    setMessages(prev => prev.map(message => {
      if (message.id === id) {
        return { ...message, isTyping: false };
      }
      return message;
    }));
  };

  return (
    <>
      {/* Chat Area */}
      <div 
        ref={chatContainerRef}
        onScroll={handleScroll}
        className="flex-1 overflow-y-auto px-4 py-6"
      >
        <div className="max-w-4xl mx-auto space-y-4">
          {messages.map(message => {
            if (message.isTyping && message.id === typingMessageId) {
              return (
                <TypingBotMessage 
                  key={message.id}
                  content={message.content}
                  onComplete={() => handleTypingComplete(message.id)}
                />
              );
            }
            return <ChatMessage key={message.id} message={message} />;
          })}
          {isThinking && <ThinkingIndicator />}
          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Scroll to bottom button */}
      {showScrollButton && (
        <button
          onClick={scrollToBottom}
          className="absolute bottom-32 left-1/2 transform -translate-x-1/2 rounded-full p-2 shadow-lg transition-opacity hover:opacity-80"
          style={{ 
            backgroundColor: '#FFFFFF',
            border: '1px solid #E0E0E0'
          }}
        >
          <ChevronDown size={20} style={{ color: '#5F5F5F' }} />
        </button>
      )}

      {/* Input Area */}
      <ChatInput onSend={handleSendMessage} disabled={isThinking} />
    </>
  );
}
