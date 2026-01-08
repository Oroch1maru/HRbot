import { useState, useEffect } from 'react';
import { motion } from 'motion/react';

interface TypingBotMessageProps {
  content: string;
  onComplete: () => void;
}

export function TypingBotMessage({ content, onComplete }: TypingBotMessageProps) {
  const [displayedText, setDisplayedText] = useState('');
  const [currentIndex, setCurrentIndex] = useState(0);
  const [isTyping, setIsTyping] = useState(true);

  useEffect(() => {
    const typingSpeed = 20; // 50 characters per second
    const maxTypingDuration = 1500; // 1.5 seconds max
    const maxCharsToType = Math.floor(maxTypingDuration / typingSpeed);

    if (currentIndex >= content.length) {
      setIsTyping(false);
      onComplete();
      return;
    }

    // If we've exceeded the time limit, show all remaining text instantly
    if (currentIndex >= maxCharsToType && content.length > maxCharsToType) {
      setDisplayedText(content);
      setIsTyping(false);
      onComplete();
      return;
    }

    const timer = setTimeout(() => {
      setDisplayedText(prev => prev + content[currentIndex]);
      setCurrentIndex(prev => prev + 1);
    }, typingSpeed);

    return () => clearTimeout(timer);
  }, [currentIndex, content, onComplete]);

  return (
    <div className="flex justify-start">
      <motion.div 
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
        className="rounded px-4 py-3 max-w-2xl"
        style={{ 
          backgroundColor: '#FFFFFF',
          border: '1px solid #E0E0E0',
          color: '#1A1A1A',
          wordBreak: 'break-word',
          overflowWrap: 'break-word'
        }}
      >
        <p className="text-[15px] whitespace-pre-wrap">
          {displayedText}
          {isTyping && (
            <span 
              className="inline-block w-[2px] h-[16px] ml-[2px] animate-pulse" 
              style={{ 
                backgroundColor: '#9E9E9E',
                verticalAlign: 'text-bottom'
              }} 
            />
          )}
        </p>
      </motion.div>
    </div>
  );
}