import { useMemo } from 'react';

function RiskPanel({ evaluationResult, evaluating, visionResult, callActive }) {
  const data = evaluationResult;

  const scoreColor = useMemo(() => {
    if (!data) return 'var(--text-muted)';
    const score = data.risk_score || 0;
    if (score >= 70) return 'var(--accent-success)';
    if (score >= 40) return 'var(--accent-warning)';
    return 'var(--accent-danger)';
  }, [data]);

  const circumference = 2 * Math.PI * 54; // radius = 54
  const scorePercent = data ? (data.risk_score || 0) / 100 : 0;
  const strokeDashoffset = circumference - (scorePercent * circumference);

  const formatCurrency = (amount) => {
    if (!amount) return '₹0';
    return '₹' + amount.toLocaleString('en-IN');
  };

  return (
    <div className="panel" id="risk-panel">
      <div className="panel-header">
        <div className="panel-title">
          <div className="panel-icon">📊</div>
          Risk & Offer
        </div>
      </div>
      <div className="panel-body">
        {/* Loading State */}
        {evaluating && (
          <div style={{ textAlign: 'center', padding: '40px 0' }}>
            <div className="spinner" style={{ margin: '0 auto 16px' }}></div>
            <p className="loading-text">Analyzing application...</p>
            <p className="text-sm text-muted mt-2">
              Running LLM extraction, face detection, and risk scoring
            </p>
          </div>
        )}

        {/* Waiting State */}
        {!data && !evaluating && (
          <div className="transcript-empty">
            <div className="empty-icon">📊</div>
            <p>
              {callActive
                ? 'Risk score will be calculated after the call ends.'
                : 'Complete the AI interview to see your evaluation.'}
            </p>
          </div>
        )}

        {/* Results */}
        {data && !evaluating && (
          <>
            {/* Risk Score Ring */}
            <div className="risk-score-container">
              <div className="risk-score-ring">
                <svg viewBox="0 0 120 120">
                  <circle className="score-bg" cx="60" cy="60" r="54" />
                  <circle
                    className="score-fill"
                    cx="60"
                    cy="60"
                    r="54"
                    stroke={scoreColor}
                    strokeDasharray={circumference}
                    strokeDashoffset={strokeDashoffset}
                  />
                </svg>
                <span className="risk-score-value" style={{ color: scoreColor }}>
                  {Math.round(data.risk_score || 0)}
                </span>
              </div>
              <div className="risk-score-label">Risk Score out of 100</div>
            </div>

            {/* Verification Signals */}
            <div className="verification-grid">
              <VerificationItem
                icon="👤"
                label="Face Detected"
                value={data.verification?.face_detected}
              />
              <VerificationItem
                icon="👥"
                label="Multiple Faces"
                value={data.verification?.multiple_faces}
                invertStatus
              />
              <VerificationItem
                icon="📍"
                label="Location Match"
                value={data.verification?.location_match}
                subLabel={data.verification?.city ? `${data.verification.city}, ${data.verification.country}` : null}
              />
              <VerificationItem
                icon="✅"
                label="User Consent"
                value={data.verification?.consent}
              />
              {data.verification?.confidence_score !== undefined && (
                <div className="verification-item">
                  <div className="label">
                    <div className="icon" style={{ background: 'var(--gradient-accent)' }}>🎯</div>
                    LLM Confidence
                  </div>
                  <span className="status" style={{
                    background: 'rgba(99, 102, 241, 0.15)',
                    color: 'var(--accent-primary-light)',
                  }}>
                    {Math.round((data.verification.confidence_score || 0) * 100)}%
                  </span>
                </div>
              )}
            </div>

            {/* Fraud Signals */}
            {data.fraud_signals && data.fraud_signals.length > 0 && (
              <div className="fraud-signals">
                <h4>⚠️ Fraud Signals</h4>
                {data.fraud_signals.map((signal, i) => (
                  <div key={i} className="fraud-signal-item">
                    🚩 {signal}
                  </div>
                ))}
              </div>
            )}

            {/* Loan Offer Card */}
            {data.loan_offer && (
              <div className={`loan-offer-card ${data.loan_offer.approved ? 'approved' : 'rejected'}`}>
                <div className="loan-offer-header">
                  <span className="offer-icon">
                    {data.loan_offer.approved ? '🎉' : '❌'}
                  </span>
                  <h3>
                    {data.loan_offer.approved ? 'Loan Approved!' : 'Loan Not Approved'}
                  </h3>
                </div>

                {data.loan_offer.reason && (
                  <p className="text-sm text-muted mb-4">{data.loan_offer.reason}</p>
                )}

                {data.loan_offer.approved && (
                  <div className="loan-offer-details">
                    <div className="loan-detail-item">
                      <div className="detail-label">Max Loan Amount</div>
                      <div className="detail-value text-success">
                        {formatCurrency(data.loan_offer.max_amount)}
                      </div>
                    </div>
                    <div className="loan-detail-item">
                      <div className="detail-label">EMI Estimate</div>
                      <div className="detail-value">
                        {formatCurrency(data.loan_offer.emi_estimate)}/mo
                      </div>
                    </div>
                    <div className="loan-detail-item">
                      <div className="detail-label">Tenure</div>
                      <div className="detail-value">
                        {data.loan_offer.tenure_months || 36} months
                      </div>
                    </div>
                    <div className="loan-detail-item">
                      <div className="detail-label">Risk Score</div>
                      <div className="detail-value" style={{ color: scoreColor }}>
                        {Math.round(data.risk_score || 0)}/100
                      </div>
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* User Profile */}
            {data.user_profile && (
              <div style={{ marginTop: 20 }}>
                <h4 style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: 8 }}>
                  📋 Extracted Profile
                </h4>
                <div className="verification-grid">
                  {data.user_profile.salary_monthly && (
                    <div className="verification-item">
                      <div className="label">
                        <div className="icon" style={{ background: 'var(--gradient-success)' }}>💰</div>
                        Monthly Salary
                      </div>
                      <span className="font-bold">{formatCurrency(data.user_profile.salary_monthly)}</span>
                    </div>
                  )}
                  {data.user_profile.job_title && (
                    <div className="verification-item">
                      <div className="label">
                        <div className="icon" style={{ background: 'var(--gradient-primary)' }}>💼</div>
                        Job Title
                      </div>
                      <span className="text-sm">{data.user_profile.job_title}</span>
                    </div>
                  )}
                  {data.user_profile.loan_reason && (
                    <div className="verification-item">
                      <div className="label">
                        <div className="icon" style={{ background: 'var(--gradient-accent)' }}>🎯</div>
                        Loan Purpose
                      </div>
                      <span className="text-sm">{data.user_profile.loan_reason}</span>
                    </div>
                  )}
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}

function VerificationItem({ icon, label, value, subLabel, invertStatus = false }) {
  const isPositive = invertStatus ? !value : value;
  const displayValue = value === undefined || value === null;

  return (
    <div className="verification-item">
      <div className="label">
        <div className="icon" style={{
          background: displayValue
            ? 'var(--bg-card)'
            : isPositive
              ? 'rgba(16, 185, 129, 0.2)'
              : 'rgba(239, 68, 68, 0.2)',
        }}>
          {icon}
        </div>
        <div>
          <div className="label-text">{label}</div>
          {subLabel && <div className="text-xs text-muted" style={{ fontSize: '0.7rem' }}>{subLabel}</div>}
        </div>
      </div>
      <span className={`status ${
        displayValue
          ? 'status-pending'
          : isPositive
            ? 'status-pass'
            : 'status-fail'
      }`}>
        {displayValue ? 'Pending' : isPositive ? 'Pass' : 'Fail'}
      </span>
    </div>
  );
}

export default RiskPanel;
