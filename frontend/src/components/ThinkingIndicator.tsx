export function ThinkingIndicator() {
  return (
    <div className="flex justify-start">
      <div 
        className="rounded px-4 py-3"
        style={{ 
          backgroundColor: '#FFFFFF',
          border: '1px solid #E0E0E0'
        }}
      >
        <div className="flex items-center gap-1">
          <span 
            className="w-2 h-2 rounded-full animate-pulse" 
            style={{ 
              backgroundColor: '#9E9E9E',
              animationDelay: '0ms',
              animationDuration: '1.4s'
            }}
          />
          <span 
            className="w-2 h-2 rounded-full animate-pulse" 
            style={{ 
              backgroundColor: '#9E9E9E',
              animationDelay: '200ms',
              animationDuration: '1.4s'
            }}
          />
          <span 
            className="w-2 h-2 rounded-full animate-pulse" 
            style={{ 
              backgroundColor: '#9E9E9E',
              animationDelay: '400ms',
              animationDuration: '1.4s'
            }}
          />
        </div>
      </div>
    </div>
  );
}
