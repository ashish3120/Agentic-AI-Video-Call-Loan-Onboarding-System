import { useEffect } from 'react';

function VideoCallPanel({ videoRef, callActive, callEnded, visionResult, gpsLocation, onEndCall, onEvaluate, evaluating }) {
  useEffect(() => {
    if (videoRef.current && videoRef.current.srcObject) {
      videoRef.current.play().catch(() => {});
    }
  }, [videoRef]);

  return (
    <div className="panel" id="video-call-panel">
      <div className="panel-header">
        <div className="panel-title">
          <div className="panel-icon">📹</div>
          Video Call
        </div>
        {callActive && (
          <div className="video-badge">
            <div className="live-dot"></div>
            LIVE
          </div>
        )}
      </div>
      <div className="panel-body">
        <div className="video-container" id="video-container">
          <video
            ref={videoRef}
            autoPlay
            muted
            playsInline
            style={{ display: callActive || callEnded ? 'block' : 'none' }}
          />
          {!callActive && !callEnded && (
            <div className="video-placeholder">
              <div className="camera-icon">📷</div>
              <p>Initializing camera...</p>
            </div>
          )}
          {callActive && visionResult && (
            <div className="video-overlay">
              <div className="video-badge" style={{
                background: visionResult.face_detected
                  ? 'rgba(16, 185, 129, 0.7)'
                  : 'rgba(239, 68, 68, 0.7)',
              }}>
                {visionResult.face_detected ? '✅ Face Detected' : '❌ No Face'}
              </div>
              {visionResult.multiple_faces && (
                <div className="video-badge" style={{ background: 'rgba(245, 158, 11, 0.7)' }}>
                  ⚠️ Multiple Faces
                </div>
              )}
            </div>
          )}
          {callActive && gpsLocation && (
            <div className="location-overlay" style={{
              position: 'absolute',
              bottom: '10px',
              right: '10px',
              background: 'rgba(0, 0, 0, 0.7)',
              padding: '6px 12px',
              borderRadius: '20px',
              fontSize: '0.85rem',
              color: '#d1d5db',
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              backdropFilter: 'blur(4px)',
              border: '1px solid rgba(255, 255, 255, 0.1)',
              zIndex: 10
            }}>
              📍 {gpsLocation.latitude.toFixed(4)}, {gpsLocation.longitude.toFixed(4)}
            </div>
          )}
        </div>

        <div className="call-controls">
          {callActive && (
            <button className="btn btn-danger" onClick={onEndCall} id="end-call-btn">
              📞 End Call
            </button>
          )}
          {callEnded && (
            <button
              className="btn btn-success"
              onClick={onEvaluate}
              disabled={evaluating}
              id="evaluate-btn"
            >
              {evaluating ? (
                <>
                  <span className="spinner" style={{ width: 16, height: 16, borderWidth: 2 }}></span>
                  Evaluating...
                </>
              ) : (
                <>⚡ Re-Evaluate</>
              )}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}

export default VideoCallPanel;
