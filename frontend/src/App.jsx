import { useState, useRef, useCallback, useEffect } from 'react';
import VapiModule from '@vapi-ai/web';
const VapiConstructor = VapiModule.default || VapiModule;
import axios from 'axios';
import VideoCallPanel from './components/VideoCallPanel';
import TranscriptPanel from './components/TranscriptPanel';
import RiskPanel from './components/RiskPanel';

const API_BASE = 'http://localhost:8000';

function App() {
  const [started, setStarted] = useState(false);
  const [callActive, setCallActive] = useState(false);
  const [callEnded, setCallEnded] = useState(false);
  const [transcript, setTranscript] = useState([]);
  const [evaluating, setEvaluating] = useState(false);
  const [evaluationResult, setEvaluationResult] = useState(null);
  const [visionResult, setVisionResult] = useState(null);
  const [gpsLocation, setGpsLocation] = useState(null);
  const [capturedFrames, setCapturedFrames] = useState([]);

  const vapiRef = useRef(null);
  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const frameIntervalRef = useRef(null);

  // Start camera for face detection
  const startCamera = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: 'user', width: 640, height: 480 },
        audio: false,
      });
      streamRef.current = stream;
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
    } catch (err) {
      console.error('Camera access denied:', err);
    }
  }, []);

  // Capture a single frame as base64
  const captureFrame = useCallback(() => {
    if (!videoRef.current) return null;
    const canvas = document.createElement('canvas');
    canvas.width = videoRef.current.videoWidth || 640;
    canvas.height = videoRef.current.videoHeight || 480;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(videoRef.current, 0, 0);
    return canvas.toDataURL('image/jpeg', 0.7);
  }, []);

  // Periodically capture frames for face detection
  const startFrameCapture = useCallback(() => {
    frameIntervalRef.current = setInterval(() => {
      const frame = captureFrame();
      if (frame) {
        setCapturedFrames(prev => {
          const updated = [...prev, frame];
          // Keep latest 10 frames
          return updated.slice(-10);
        });
      }
    }, 3000); // Capture every 3 seconds
  }, [captureFrame]);

  const stopFrameCapture = useCallback(() => {
    if (frameIntervalRef.current) {
      clearInterval(frameIntervalRef.current);
      frameIntervalRef.current = null;
    }
  }, []);

  // Get GPS location
  const getGPSLocation = useCallback(() => {
    return new Promise((resolve) => {
      if (!navigator.geolocation) {
        resolve(null);
        return;
      }
      navigator.geolocation.getCurrentPosition(
        (pos) => {
          const loc = {
            latitude: pos.coords.latitude,
            longitude: pos.coords.longitude,
          };
          setGpsLocation(loc);
          resolve(loc);
        },
        () => resolve(null),
        { enableHighAccuracy: true, timeout: 10000 }
      );
    });
  }, []);

  // Analyze frames in real-time (single frame)
  const analyzeCurrentFrame = useCallback(async () => {
    const frame = captureFrame();
    if (!frame) return;
    try {
      const res = await axios.post(`${API_BASE}/api/vision/analyze`, { frame });
      setVisionResult(res.data.data);
    } catch (err) {
      console.error('Vision analysis error:', err);
    }
  }, [captureFrame]);

  // Run full evaluation
  const runEvaluation = useCallback(async (fullTranscript, frames, gps) => {
    setEvaluating(true);
    try {
      const transcriptText = fullTranscript
        .map(m => `${m.role}: ${m.content}`)
        .join('\n');

      const payload = {
        transcript: transcriptText,
        frames: frames.slice(-5), // Send last 5 frames
        gps_latitude: gps?.latitude || null,
        gps_longitude: gps?.longitude || null,
      };

      const res = await axios.post(`${API_BASE}/api/evaluate`, payload);
      setEvaluationResult(res.data.data);
    } catch (err) {
      console.error('Evaluation error:', err);
      setEvaluationResult({ error: err.message });
    } finally {
      setEvaluating(false);
    }
  }, []);

  // Start the call
  const handleStart = useCallback(async () => {
    setStarted(true);
    setCallEnded(false);
    setTranscript([]);
    setEvaluationResult(null);
    setVisionResult(null);
    setCapturedFrames([]);

    try {
      // Fetch dynamic config from backend
      const configRes = await axios.get(`${API_BASE}/api/config`);
      const { vapi_assistant_id, vapi_public_key } = configRes.data;

      // Start camera and GPS
      await startCamera();
      const gps = await getGPSLocation();

      // Initialize Vapi dynamically
      const vapi = new VapiConstructor(vapi_public_key);
      vapiRef.current = vapi;

    vapi.on('message', (message) => {
      if (message.type === 'conversation-update') {
        if (message.conversation) {
          const messages = message.conversation.map(m => ({
            role: m.role,
            content: m.content,
            timestamp: new Date().toISOString(),
          }));
          setTranscript(messages);
        }
      }
    });

    vapi.on('call-start', () => {
      setCallActive(true);
      startFrameCapture();
    });

    vapi.on('call-end', () => {
      setCallActive(false);
      setCallEnded(true);
      stopFrameCapture();

      // Auto-run evaluation after call ends
      setTimeout(() => {
        setTranscript(prev => {
          setCapturedFrames(frames => {
            runEvaluation(prev, frames, gps);
            return frames;
          });
          return prev;
        });
      }, 1000);
    });

    vapi.on('error', (err) => {
      console.error('Vapi error:', err);
    });

    try {
      await vapi.start(vapi_assistant_id);
    } catch (err) {
      console.error('Failed to start Vapi:', err);
      setCallActive(false);
    }
    } catch (err) {
      console.error('Failed to initialize call:', err);
      setCallActive(false);
    }
  }, [startCamera, getGPSLocation, startFrameCapture, stopFrameCapture, runEvaluation]);

  // End the call
  const handleEndCall = useCallback(() => {
    if (vapiRef.current) {
      vapiRef.current.stop();
    }
    stopFrameCapture();
  }, [stopFrameCapture]);

  // Manual evaluation trigger
  const handleManualEvaluate = useCallback(() => {
    runEvaluation(transcript, capturedFrames, gpsLocation);
  }, [transcript, capturedFrames, gpsLocation, runEvaluation]);

  // Periodic face detection while call is active
  useEffect(() => {
    let interval;
    if (callActive) {
      interval = setInterval(analyzeCurrentFrame, 5000);
    }
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [callActive, analyzeCurrentFrame]);

  // Cleanup
  useEffect(() => {
    return () => {
      if (vapiRef.current) {
        vapiRef.current.stop();
      }
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(t => t.stop());
      }
      stopFrameCapture();
    };
  }, [stopFrameCapture]);

  // Welcome screen
  if (!started) {
    return (
      <div className="welcome-screen">
        <div className="welcome-content">
          <div className="hero-icon">🏦</div>
          <h1>AI Loan Onboarding</h1>
          <p>
            Experience the future of loan applications. Our AI-powered system
            conducts a secure video interview, verifies identity in real-time,
            and delivers an instant loan decision.
          </p>
          <div className="welcome-features">
            <div className="welcome-feature">
              <span className="feat-icon">🎙️</span>
              AI Voice Interview
            </div>
            <div className="welcome-feature">
              <span className="feat-icon">👁️</span>
              Face Verification
            </div>
            <div className="welcome-feature">
              <span className="feat-icon">📍</span>
              Location Check
            </div>
            <div className="welcome-feature">
              <span className="feat-icon">⚡</span>
              Instant Decision
            </div>
          </div>
          <button className="btn btn-primary" onClick={handleStart} id="start-call-btn">
            🚀 Start Loan Application
          </button>
        </div>
      </div>
    );
  }

  // Main application
  return (
    <div className="app-container">
      <header className="app-header">
        <div className="logo">
          <div className="logo-icon">🏦</div>
          <span className="logo-text">AI Loan Onboarding</span>
        </div>
        <div className="status-badge">
          <div className={`status-dot ${callActive ? '' : 'inactive'}`}></div>
          {callActive ? 'Call Active' : callEnded ? 'Call Ended' : 'Connecting...'}
        </div>
      </header>

      <main className="main-content">
        <VideoCallPanel
          videoRef={videoRef}
          callActive={callActive}
          callEnded={callEnded}
          visionResult={visionResult}
          gpsLocation={gpsLocation}
          onEndCall={handleEndCall}
          onEvaluate={handleManualEvaluate}
          evaluating={evaluating}
        />

        <TranscriptPanel
          transcript={transcript}
          callActive={callActive}
        />

        <RiskPanel
          evaluationResult={evaluationResult}
          evaluating={evaluating}
          visionResult={visionResult}
          callActive={callActive}
        />
      </main>
    </div>
  );
}

export default App;
