import { useEffect, useRef } from 'react';

function TranscriptPanel({ transcript, callActive }) {
  const bottomRef = useRef(null);

  useEffect(() => {
    // Auto-scroll to bottom on new messages
    if (bottomRef.current) {
      bottomRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [transcript]);

  return (
    <div className="panel" id="transcript-panel">
      <div className="panel-header">
        <div className="panel-title">
          <div className="panel-icon">💬</div>
          Live Transcript
        </div>
        {transcript.length > 0 && (
          <span className="text-sm text-muted">
            {transcript.length} messages
          </span>
        )}
      </div>
      <div className="panel-body">
        {transcript.length === 0 ? (
          <div className="transcript-empty">
            <div className="empty-icon">🎙️</div>
            <p>
              {callActive
                ? 'Listening... Transcript will appear here.'
                : 'Start the call to begin the AI interview.'}
            </p>
          </div>
        ) : (
          <div className="transcript-area">
            {transcript.map((msg, i) => (
              <div
                key={i}
                className={`transcript-message ${msg.role === 'assistant' ? 'assistant' : 'user'}`}
              >
                <div className="role">
                  {msg.role === 'assistant' ? '🤖 AI Assistant' : '👤 You'}
                </div>
                {msg.content}
              </div>
            ))}
            <div ref={bottomRef} />
          </div>
        )}
      </div>
    </div>
  );
}

export default TranscriptPanel;
