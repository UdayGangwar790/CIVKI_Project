import { useLanguage, languages } from './i18n/LanguageProvider';
import { updateProfile } from './services/authApi';
import CameraCapture from './components/CameraCapture';
import { useEffect, useState, useRef } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, NavLink, Navigate, useNavigate, useParams } from 'react-router-dom';
import {
  AlertCircle,
  ArrowRight,
  BarChart3,
  Bell,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Clock,
  Download,
  ExternalLink,
  FileImage,
  Layers,
  LocateFixed,
  LoaderCircle,
  LogIn,
  LogOut,
  MapPin,
  RefreshCw,
  RotateCcw,
  ScanSearch,
  Search,
  Shield,
  ShieldAlert,
  Sparkles,
  Upload,
  User,
  UserCheck,
  UserPlus,
  UserX,
  X,
} from 'lucide-react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import {
  AboutPage, ArchitecturePage, FeaturesPage, HelpPage, LandingPage,
  PageIntro, PrivacyPage, TechnologyPage,
} from './pages/PublicPages';
import { ProfileInputs, ProfilePage } from './pages/ProfilePage';
import DirectoryPage from './pages/DirectoryPage';
import LocationPicker from './components/LocationPicker';
import { addOsmTiles } from './services/mapTiles';
import { GeospatialContextPanel } from './components/GeospatialContextPanel';
import { EvidenceProvenancePanel } from './components/EvidenceProvenancePanel';
import { KnowledgeGraphPanel } from './components/KnowledgeGraphPanel';
import { GovernmentIntegrationPanel } from './components/GovernmentIntegrationPanel';
import { AuthorityDecisionPanel } from './components/decision-support/AuthorityDecisionPanel';
import { FieldInspectionPanel } from './components/inspection/FieldInspectionPanel';
import { CitizenCaseView } from './components/decision-support/CitizenCaseView';
import {
  API_UPLOAD_LIMIT_BYTES,
  DetectionApiError,
  predictImage,
} from './services/detectionApi';
import {
  getCurrentLocation,
  locationErrorMessage,
  normalizePosition,
  reverseGeocode,
} from './services/locationApi';
import {
  resolveAuthority,
  fetchAuthorityMapCases,
  updateAuthorityCaseStatus,
  fetchAuthorityCaseIntelligence,
} from './services/authorityApi';
import { generateComplaintDraft, ComplaintApiError, issueCategories } from './services/complaintApi';
import {
  createCvkiCase,
  createCvkiCaseWithPhoto,
  getCasePhotoUrl,
  getMyReportMap,
  getCvkiCaseStatus,
  getCvkiCase,
  getMyCvkiCases,
  getSubmissionReadiness,
  prepareGovernmentSubmission,
  downloadGovernmentSubmissionPackage,
  ComplaintCaseApiError,
} from './services/complaintCaseApi';
import {
  registerCitizen,
  readProfile,
  loginCitizen,
  getCurrentUser,
  setAuthSession,
  clearAuthSession,
  logout,
  AuthApiError,
} from './services/authApi';
import {
  analyzeNlpComplaint,
  checkDuplicateComplaint,
  scorePriority,
} from './services/intelligenceApi';
import {
  getNotifications,
  getUnreadNotificationCount,
  markNotificationRead,
  markAllNotificationsRead,
  NotificationApiError,
} from './services/notificationApi';
import {
  fetchDashboardSummary,
  fetchAdminCases,
  fetchAdminCaseDetail,
  fetchAdminCaseIntelligence,
  assignCase,
  unassignCase,
  fetchAuthorities,
  updateCaseStatus,
  fetchMapCases,
  fetchOperationalAnalytics,
  downloadAnalyticsCsv,
  fetchAuditLogs,
  fetchSecurityOverview,
  AdminApiError,
} from './services/adminApi';

const ACCEPTED_TYPES = ['image/jpeg', 'image/png', 'image/webp'];
const ACCEPTED_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.webp'];

function formatClassName(className) {
  return className
    .replaceAll('_', ' ')
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function formatDate(isoString) {
  if (!isoString) return 'Date unavailable';
  try {
    const d = new Date(isoString);
    return d.toLocaleDateString('en-GB', {
      day: 'numeric',
      month: 'short',
      year: 'numeric',
    });
  } catch {
    return isoString;
  }
}

function formatLocationSummary(loc) {
  if (!loc) return 'Location unavailable';
  if (typeof loc === 'string') return loc.trim() || 'Location unavailable';
  const parts = [loc.road, loc.area, loc.city].filter(Boolean);
  if (parts.length > 0) return parts.join(', ');
  if (
    Number.isFinite(loc.latitude)
    && Number.isFinite(loc.longitude)
    && !(Math.abs(loc.latitude) < 1e-6 && Math.abs(loc.longitude) < 1e-6)
  ) {
    return `${Number(loc.latitude).toFixed(4)}, ${Number(loc.longitude).toFixed(4)}`;
  }
  return 'Location unavailable';
}

function hasUsableMapCoordinates(item) {
  const { latitude, longitude } = item;
  return Number.isFinite(latitude)
    && Number.isFinite(longitude)
    && latitude >= -90
    && latitude <= 90
    && longitude >= -180
    && longitude <= 180
    && !(Math.abs(latitude) < 1e-6 && Math.abs(longitude) < 1e-6);
}

function formatReadinessStatus(status) {
  if (!status) return 'Not Evaluated';
  return String(status).replaceAll('_', ' ').toUpperCase();
}

async function getImagePixelCount(file) {
  const url = URL.createObjectURL(file);
  try {
    const image = new Image();
    image.src = url;
    await image.decode();
    if (!image.naturalWidth || !image.naturalHeight) throw new Error('Unreadable image');
    return image.naturalWidth * image.naturalHeight;
  } catch {
    throw new DetectionApiError('The image could not be read. Choose a valid JPG, PNG, or WEBP image.', 400);
  } finally {
    URL.revokeObjectURL(url);
  }
}

function validateFile(file) {
  if (!file) return 'Choose an image before analyzing.';
  const hasSupportedType = ACCEPTED_TYPES.includes(file.type)
    || ACCEPTED_EXTENSIONS.some((extension) => file.name.toLowerCase().endsWith(extension));
  if (!hasSupportedType) return 'Choose a JPG, PNG, or WEBP image.';
  if (file.size === 0) return 'That image is empty. Choose another file.';
  if (file.size > API_UPLOAD_LIMIT_BYTES) return 'That image is larger than the 10 MB upload limit.';
  return null;
}

function AuthModal({ initialMode, onClose, onSuccess, inline = false }) {
  const { t } = useLanguage();
  const [tab, setTab] = useState(initialMode || 'login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');

    if (!email || !email.includes('@')) {
      setError('Please provide a valid email address.');
      return;
    }
    if (tab === 'register' && password.length < 8) {
      setError('Password must be at least 8 characters long.');
      return;
    }

    const profile = tab === 'register' ? readProfile(e.currentTarget) : {};
    setLoading(true);
    try {
      if (tab === 'register') {
        const response = await registerCitizen({ email, password, ...profile });
        setAuthSession(response.user);
        onSuccess(response.user);
      } else {
        const response = await loginCitizen({ email, password });
        setAuthSession(response.user);
        onSuccess(response.user);
      }
      onClose();
    } catch (err) {
      setError(err instanceof AuthApiError ? err.message : 'Authentication failed. Please check your credentials.');
    } finally {
      setLoading(false);
    }
  }

  const content = (
    <>
        {!inline && (
        <div className="modal-header">
          <div className="auth-tabs" role="tablist">
            <button
              type="button"
              role="tab"
              aria-selected={tab === 'login'}
              className={`auth-tab-btn ${tab === 'login' ? 'active' : ''}`}
              onClick={() => { setTab('login'); setError(''); }}
            >
              <LogIn size={15} /> {t("Sign In")}
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={tab === 'register'}
              className={`auth-tab-btn ${tab === 'register' ? 'active' : ''}`}
              onClick={() => { setTab('register'); setError(''); }}
            >
              <UserPlus size={15} /> {t("Register")}
            </button>
          </div>
          <button className="icon-close-btn" type="button" onClick={onClose} aria-label={t("Close dialog")}>
            <X size={18} />
          </button>
        </div>
        )}

        <form onSubmit={handleSubmit} className="auth-form">
          <h3 id="auth-modal-title">
            {tab === 'register' ? t("Create a Citizen Account") : t("Citizen Sign In")}
          </h3>
          <p className="auth-subtitle">
            {tab === 'register'
              ? t("Register securely to save and track your civic complaints.")
              : t("Sign in to access your complaint cases and track status.")}
          </p>
          {tab === 'register' && <ProfileInputs required />}

          <label className="form-label" htmlFor="auth-email">
            {t("Email address")}
            <input
              id="auth-email"
              type="email"
              className="form-input"
              value={email}
              autoComplete="email"
              onChange={(e) => setEmail(e.target.value)}
              placeholder="citizen@example.com"
              required
              autoFocus
            />
          </label>

          <label className="form-label" htmlFor="auth-password">
            {t("Password")}
            <input
              id="auth-password"
              type="password"
              className="form-input"
              value={password}
              autoComplete={tab === 'register' ? 'new-password' : 'current-password'}
              onChange={(e) => setPassword(e.target.value)}
              placeholder={t("Minimum 8 characters")}
              required
            />
          </label>

          {error && (
            <div className="message error-message auth-error" role="alert">
              <AlertCircle size={16} /> <span>{t(error)}</span>
            </div>
          )}

          <div className="modal-actions">
            <button className="primary-button full-width" type="submit" disabled={loading}>
              {loading ? <LoaderCircle className="spin" size={17} /> : (tab === 'register' ? <UserPlus size={17} /> : <LogIn size={17} />)}
              {loading ? t("Authenticating...") : (tab === 'register' ? t("Register Account") : t("Sign In"))}
            </button>
          </div>

          <p className="auth-disclaimer">{t("CVKI stores passwords as bcrypt hashes.")}</p>
        </form>
    </>
  );
  if (inline) return <div className="civic-auth-inline">{content}</div>;
  return (
    <div className="modal-backdrop" onClick={onClose} role="dialog" aria-modal="true" aria-labelledby="auth-modal-title">
      <div className="modal-card auth-modal" onClick={(event) => event.stopPropagation()}>{content}</div>
    </div>
  );
}

function formatNotification(notification, t, language) {
  if (language === "en") return { title: notification.title, message: notification.message };
  const reference = notification.reference_id;
  const metadata = notification.metadata || {};
  if (notification.type === 'case_created' && reference) {
    return { title: t('Case Created') + ' · ' + reference, message: t('Your CVKI case has been created successfully.') };
  }
  if (notification.type === 'duplicate_detected') {
    return { title: t(notification.title), message: t(notification.message) };
  }
  if (notification.type === 'case_status_changed' && metadata.old_status && metadata.new_status) {
    return {
      title: t('Case Status Updated') + (reference ? ' · ' + reference : ''),
      message: t('Status changed from') + ' ' + t(metadata.old_status.replaceAll('_', ' ')) + ' ' + t('to') + ' ' + t(metadata.new_status.replaceAll('_', ' ')),
    };
  }
  if (notification.type === 'priority_assigned' && metadata.priority_level) {
    return {
      title: t('Priority Assigned') + ' · ' + metadata.priority_level,
      message: t('Case priority and risk') + ' · ' + metadata.priority_level + ' / ' + t(metadata.risk_level || '') + (reference ? ' · ' + reference : ''),
    };
  }
  return { title: t(notification.title), message: t(notification.message) };
}

function NotificationDropdown({ currentUser, onSelectCase }) {
  const { t, language } = useLanguage();
  const [isOpen, setIsOpen] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function loadNotifications() {
    if (!currentUser) return;
    setLoading(true);
    setError('');
    try {
      const res = await getNotifications(1, 20);
      setNotifications(res.items || []);
      setUnreadCount(res.unread_count || 0);
    } catch (err) {
      setError(err instanceof NotificationApiError ? err.message : 'Could not load notifications.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    let isMounted = true;
    async function loadCount() {
      if (!currentUser) return;
      try {
        const res = await getUnreadNotificationCount();
        if (isMounted) setUnreadCount(res.unread_count || 0);
      } catch {
        // Non-blocking fallback
      }
    }
    loadCount();
    const interval = setInterval(loadCount, 15000);
    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, [currentUser]);

  function handleToggle() {
    if (!isOpen) {
      loadNotifications();
    }
    setIsOpen(!isOpen);
  }

  async function handleMarkRead(e, notificationId) {
    e.stopPropagation();
    try {
      await markNotificationRead(notificationId);
      setNotifications((prev) =>
        prev.map((n) => (n.notification_id === notificationId ? { ...n, is_read: true } : n))
      );
      setUnreadCount((prev) => Math.max(0, prev - 1));
    } catch {
      // Ignored
    }
  }

  async function handleMarkAllRead() {
    try {
      await markAllNotificationsRead();
      setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
      setUnreadCount(0);
    } catch {
      // Ignored
    }
  }

  function handleItemClick(notif) {
    if (!notif.is_read) {
      markNotificationRead(notif.notification_id).catch(() => {});
      setNotifications((prev) =>
        prev.map((n) => (n.notification_id === notif.notification_id ? { ...n, is_read: true } : n))
      );
      setUnreadCount((prev) => Math.max(0, prev - 1));
    }
    if (notif.reference_id && onSelectCase) {
      onSelectCase(notif.reference_id);
      setIsOpen(false);
    }
  }

  return (
    <div className="notif-wrapper">
      <button
        type="button"
        className="notif-bell-btn"
        onClick={handleToggle}
        title={t("Notifications")}
        aria-label={t("View notifications")}
      >
        <Bell size={16} />
        {unreadCount > 0 && <span className="notif-badge">{unreadCount}</span>}
      </button>

      {isOpen && (
        <div className="notif-dropdown">
          <div className="notif-dropdown-header">
            <h4>{t("Notifications") + " "}{unreadCount > 0 && `(${unreadCount} ${t("new")})`}</h4>
            {notifications.some((n) => !n.is_read) && (
              <button
                type="button"
                className="notif-mark-all-btn"
                onClick={handleMarkAllRead}
              >{t("Mark all read")}</button>
            )}
          </div>

          {loading ? (
            <div className="modal-loading" style={{ padding: '20px' }}>
              <LoaderCircle className="spin" size={20} />
              <p style={{ fontSize: '11px' }}>{t("Loading notifications...")}</p>
            </div>
          ) : error ? (
            <div className="notif-empty" style={{ color: 'var(--error)' }}>
              {error}
            </div>
          ) : notifications.length === 0 ? (
            <div className="notif-empty">{t("No notifications yet.")}</div>
          ) : (
            <ul className="notif-list">
              {notifications.map((notif) => {
                const localized = formatNotification(notif, t, language);
                return (
                <li
                  key={notif.notification_id}
                  className={`notif-item ${!notif.is_read ? 'unread' : ''}`}
                  onClick={() => handleItemClick(notif)}
                >
                  <div className="notif-item-top">
                    <span className="notif-type-tag">{t(notif.type?.replaceAll('_', ' '))}</span>
                    <span className={`priority-badge-tag ${notif.priority?.toLowerCase() || 'p3'}`} style={{ fontSize: '9px', padding: '1px 4px' }}>
                      {notif.priority}
                    </span>
                  </div>
                  <h5 className="notif-item-title">{localized.title}</h5>
                  <p className="notif-item-message">{localized.message}</p>
                  <div className="notif-item-bottom">
                    <span>{formatDate(notif.created_at)}</span>
                    {!notif.is_read && (
                      <button
                        type="button"
                        className="notif-mark-read-btn"
                        onClick={(e) => handleMarkRead(e, notif.notification_id)}
                      >{t("Mark read")}</button>
                    )}
                  </div>
                </li>
              ); })}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}

function LifecycleProgressBar({ currentStatus }) {
  const { t } = useLanguage();
  const steps = [
    { key: 'submitted_to_cvki', label: 'Submitted' },
    { key: 'assigned', label: 'Assigned' },
    { key: 'in_progress', label: 'In Progress' },
    { key: 'resolved', label: 'Resolved' },
    { key: 'closed', label: 'Closed' },
  ];

  const statusOrder = {
    draft: 0,
    submitted_to_cvki: 1,
    under_review: 1.5,
    assigned: 2,
    in_progress: 3,
    resolved: 4,
    closed: 5,
  };

  const currentVal = statusOrder[currentStatus] || 1;
  const progressPercent = Math.min(100, Math.max(0, ((currentVal - 1) / 4) * 100));

  return (
    <div className="lifecycle-timeline" role="progressbar" aria-valuenow={progressPercent} aria-valuemin="0" aria-valuemax="100">
      <div className="timeline-connector">
        <div className="timeline-connector-fill" style={{ width: `${progressPercent}%` }} />
      </div>
      {steps.map((st, index) => {
        const stepVal = index + 1;
        const isCompleted = currentVal > stepVal;
        const isCurrent = currentVal === stepVal || (st.key === 'submitted_to_cvki' && currentStatus === 'under_review' && index === 0);
        return (
          <div
            key={st.key}
            className={`timeline-step ${isCompleted ? 'completed' : ''} ${isCurrent ? 'current' : ''}`}
          >
            <div className="timeline-dot">
              {isCompleted ? <CheckCircle2 size={13} /> : index + 1}
            </div>
            <span className="timeline-label">{t(st.label)}</span>
          </div>
        );
      })}
    </div>
  );
}

function CaseDetailModal({ referenceId, onClose }) {
  const { t } = useLanguage();
  const [caseData, setCaseData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [readiness, setReadiness] = useState(null);
  const [isCheckingReadiness, setIsCheckingReadiness] = useState(false);
  const [isPreparingSubmission, setIsPreparingSubmission] = useState(false);
  const [govMessage, setGovMessage] = useState('');
  const [govError, setGovError] = useState('');

  async function handleCheckReadiness() {
    if (!caseData) return;
    setIsCheckingReadiness(true);
    setGovError('');
    setGovMessage('');
    try {
      const res = await getSubmissionReadiness(caseData.reference_id);
      setReadiness(res);
    } catch (err) {
      setGovError(err instanceof ComplaintCaseApiError ? err.message : 'Could not verify submission readiness.');
    } finally {
      setIsCheckingReadiness(false);
    }
  }

  async function handlePrepareSubmission() {
    if (!caseData) return;
    setIsPreparingSubmission(true);
    setGovError('');
    setGovMessage('');
    try {
      const res = await prepareGovernmentSubmission(caseData.reference_id);
      setCaseData((prev) => ({
        ...prev,
        government_submission: {
          package: res.package,
          submission_status: res.submission_status,
          readiness_status: res.readiness_status,
          prepared_at: res.prepared_at,
          limitations: res.limitations,
        },
      }));
      setGovMessage('Government submission package prepared successfully. Note: It has not been sent to any external government portal.');
    } catch (err) {
      setGovError(err instanceof ComplaintCaseApiError ? err.message : 'Could not prepare government submission package.');
    } finally {
      setIsPreparingSubmission(false);
    }
  }

  function handleDownloadSubmission() {
    const packageData = caseData?.government_submission?.package;
    if (!packageData) return;
    downloadGovernmentSubmissionPackage(caseData.reference_id, packageData);
  }

  useEffect(() => {
    let isMounted = true;
    async function loadCase() {
      setLoading(true);
      setError('');
      try {
        const data = await getCvkiCase(referenceId);
        if (isMounted) setCaseData(data);
      } catch (err) {
        if (isMounted) setError(err instanceof ComplaintCaseApiError ? err.message : 'Could not load case details.');
      } finally {
        if (isMounted) setLoading(false);
      }
    }
    if (referenceId) loadCase();
    return () => { isMounted = false; };
  }, [referenceId]);

  return (
    <div className="modal-backdrop" onClick={onClose} role="dialog" aria-modal="true" aria-labelledby="case-detail-title">
      <div className="modal-card case-detail-modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h3 id="case-detail-title">{t("Case Details")}</h3>
          <button className="icon-close-btn" type="button" onClick={onClose} aria-label={t("Close dialog")}>
            <X size={18} />
          </button>
        </div>

        {loading && (
          <div className="modal-loading">
            <LoaderCircle className="spin" size={24} />
            <p>{t("Loading case information...")}</p>
          </div>
        )}

        {error && (
          <div className="message error-message" role="alert">
            <AlertCircle size={17} /> <span>{t(error)}</span>
          </div>
        )}

        {caseData && !loading && (
          <div className="case-detail-content">
            <div className="detail-hero">
              <span className="case-ref-chip">{caseData.reference_id}</span>
              <span className="status-badge">{caseData.status ? t(caseData.status.replaceAll('_', ' ')) : t("Submitted to CVKI")}</span>
            </div>

            <LifecycleProgressBar currentStatus={caseData.status} />

            <div className="detail-section">
              <h4>{t("Complaint Information")}</h4>
              <p className="detail-title"><strong>{t("Title:")}</strong> {caseData.complaint?.title || 'Civic Issue'}</p>
              {caseData.has_photo && <img className="civic-evidence-photo" src={getCasePhotoUrl(caseData.reference_id)} alt={t("Photo provided with the civic report")} />}
              <div className="detail-description-box">
                {caseData.complaint?.description || 'No description provided.'}
              </div>
            </div>

            <div className="detail-section">
              <h4>{t("Issue Classification")}</h4>
              <div className="detail-grid">
                <p><span>{t("Issue:")}</span> <strong>{caseData.issue?.label || caseData.issue?.class_name}</strong></p>
                <p><span>{t("Severity:")}</span> <strong>{caseData.issue?.severity || 'Standard'}</strong></p>
                {caseData.issue?.subcategory && <p><span>{t("Subcategory:")}</span> <strong>{caseData.issue.subcategory}</strong></p>}
                {caseData.issue?.source !== 'manual' && Number.isFinite(caseData.issue?.confidence) && (
                  <p><span>{t("Vision Confidence:")}</span> <strong>{Math.round(caseData.issue.confidence * 100)}%</strong></p>
                )}
                <p><span>{t("Created Date:")}</span> <strong>{formatDate(caseData.created_at)}</strong></p>
              </div>
            </div>

            <div className="detail-section">
              <h4>{t("Location & Jurisdiction")}</h4>
              <div className="detail-grid">
                <p><span>{t("Road / Street:")}</span> <strong>{caseData.location?.road || 'Unavailable'}</strong></p>
                <p><span>{t("Area:")}</span> <strong>{caseData.location?.area || 'Unavailable'}</strong></p>
                <p><span>{t("City:")}</span> <strong>{caseData.location?.city || 'Unavailable'}</strong></p>
                <p><span>{t("State:")}</span> <strong>{caseData.location?.state || 'Unavailable'}</strong></p>
                {caseData.location?.latitude && (
                  <p><span>{t("Coordinates:")}</span> <strong>{caseData.location.latitude.toFixed(5)}, {caseData.location.longitude.toFixed(5)}</strong></p>
                )}
              </div>
            </div>

            <CitizenCaseView referenceId={caseData.reference_id} />

            <GeospatialContextPanel
              referenceId={caseData.reference_id}
              initialLocation={caseData.location}
              isStaff={false}
            />

            <EvidenceProvenancePanel
              referenceId={caseData.reference_id}
              isStaff={false}
            />

            <KnowledgeGraphPanel
              referenceId={caseData.reference_id}
              isStaff={false}
            />

            <GovernmentIntegrationPanel
              referenceId={caseData.reference_id}
              isStaff={false}
            />

            <div className="detail-section">
              <h4>{t("Authority & External Submission")}</h4>
              <div className="detail-grid">
                <p><span>{t("Responsible Authority:")}</span> <strong>{caseData.authority?.maintenance_authority?.name || caseData.authority?.road_owner?.name || 'Local Municipal Body'}</strong></p>
                <p><span>{t("Authority Status:")}</span> <strong>{caseData.authority?.authority_status ? caseData.authority.authority_status.replaceAll('_', ' ') : t("Not Verified")}</strong></p>
                <p><span>{t("Official portal status:")}</span> <strong className="sub-status-text">{t(caseData.government_submission ? caseData.government_submission.submission_status : "Not Submitted")}</strong></p>
              </div>
            </div>

            {caseData.follow_up?.official_guidance && (
              <div className="detail-section official-guidance-section">
                <h4>{t("Government Complaint Guidance")}</h4>
                <div className="detail-grid">
                  <p><span>{t("Recommended Channel:")}</span> <strong>{caseData.follow_up.official_guidance.recommended_channel}</strong></p>
                  {caseData.follow_up.official_guidance.official_portal_url && (
                    <p>
                      <span>{t("Official Portal:")}</span>
                      <a href={caseData.follow_up.official_guidance.official_portal_url} target="_blank" rel="noopener noreferrer" className="official-source-link">
                        {caseData.follow_up.official_guidance.official_portal_url} <ExternalLink size={12} />
                      </a>
                    </p>
                  )}
                  <p><span>{t("Official portal status:")}</span> <strong className="sub-status-text">{t(caseData.government_submission ? caseData.government_submission.submission_status : "Not Submitted")}</strong></p>
                </div>
                {caseData.follow_up.official_guidance.steps.length > 0 && (
                  <div className="guidance-steps-box">
                    <strong>{t("Submission Steps:")}</strong>
                    <ol className="guidance-steps-ordered">
                      {caseData.follow_up.official_guidance.steps.map((st, idx) => (
                        <li key={idx}>{st}</li>
                      ))}
                    </ol>
                  </div>
                )}
              </div>
            )}

            {caseData.priority_analysis && (
              <div className="detail-section priority-section">
                <h4>{t("Civic Priority & Risk Triage")}</h4>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                  <span className={`priority-badge-tag ${caseData.priority_analysis.priority_level.toLowerCase()}`}>
                    {caseData.priority_analysis.priority_level} — {caseData.priority_analysis.risk_level}{" " + t("Priority")}</span>
                  <span className="priority-score-pill">{t("Score:") + " "}{caseData.priority_analysis.priority_score} / 100</span>
                </div>
                {caseData.priority_analysis.reasons?.length > 0 && (
                  <div className="priority-reasons-box">
                    <strong style={{ fontSize: '11px', color: 'var(--forest)' }}>{t("Why this priority?")}</strong>
                    <ul className="reasons-list">
                      {caseData.priority_analysis.reasons.map((r, idx) => (
                        <li key={idx}>{r}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}

            {caseData.duplicate_analysis && (
              <div className="detail-section duplicate-section">
                <h4>{t("Duplicate Report Analysis")}</h4>
                <div className="detail-grid">
                  <p><span>{t("Detection Status:")}</span> <strong className={`duplicate-badge ${caseData.duplicate_analysis.classification}`}>{caseData.duplicate_analysis.classification.replaceAll('_', ' ')}</strong></p>
                  {caseData.duplicate_analysis.matched_reference_id && (
                    <p><span>{t("Matched Reference:")}</span> <strong>{caseData.duplicate_analysis.matched_reference_id}</strong></p>
                  )}
                  {caseData.duplicate_analysis.distance_meters != null && (
                    <p><span>{t("Distance:")}</span> <strong>{Math.round(caseData.duplicate_analysis.distance_meters)}{" " + t("m")}</strong></p>
                  )}
                  {caseData.duplicate_analysis.similarity_score > 0 && (
                    <p><span>{t("Similarity Score:")}</span> <strong>{Math.round(caseData.duplicate_analysis.similarity_score * 100)}%</strong></p>
                  )}
                </div>
                {caseData.duplicate_analysis.reason && (
                  <p className="intelligence-explanation">{caseData.duplicate_analysis.reason}</p>
                )}
              </div>
            )}

            {caseData.nlp_analysis && (
              <div className="detail-section nlp-section">
                <h4>{t("NLP Complaint Intelligence")}</h4>
                <div className="detail-grid">
                  <p><span>{t("Report language:")}</span> <strong>{caseData.nlp_analysis.detected_language?.toUpperCase()}</strong></p>
                  {caseData.nlp_analysis.nlp_status === 'fine_tuned' ? (
                    <p><span>{t("Suggested category:")}</span> <strong>{caseData.nlp_analysis.issue_category?.replaceAll('_', ' ')}</strong></p>
                  ) : <p><span>{t("Text analysis:")}</span> <strong>{caseData.nlp_analysis.nlp_status?.replaceAll('_', ' ')}</strong></p>}
                </div>
                {caseData.nlp_analysis.severity_signals?.length > 0 && (
                  <div className="signals-tag-row" style={{ marginTop: '6px' }}>
                    <span style={{ fontSize: '11px', color: 'var(--muted)' }}>{t("Severity Signals:")}</span>
                    {caseData.nlp_analysis.severity_signals.map((sig, idx) => (
                      <span key={`sev-${idx}`} className="signal-chip severity">{sig}</span>
                    ))}
                  </div>
                )}
                {caseData.nlp_analysis.risk_signals?.length > 0 && (
                  <div className="signals-tag-row" style={{ marginTop: '6px' }}>
                    <span style={{ fontSize: '11px', color: 'var(--muted)' }}>{t("Risk Signals:")}</span>
                    {caseData.nlp_analysis.risk_signals.map((sig, idx) => (
                      <span key={`risk-${idx}`} className="signal-chip risk">{sig}</span>
                    ))}
                  </div>
                )}
                {caseData.nlp_analysis.extracted_entities?.length > 0 && (
                  <div className="extracted-entities-box" style={{ marginTop: '6px' }}>
                    <span style={{ fontSize: '11px', color: 'var(--muted)' }}>{t("Extracted Text Entities:")}</span>
                    <div className="entity-chips">
                      {caseData.nlp_analysis.extracted_entities.map((ent, idx) => (
                        <span key={idx} className="entity-chip">{ent.name} ({ent.type})</span>
                      ))}
                    </div>
                  </div>
                )}
                {caseData.nlp_analysis.explanation && (
                  <p className="intelligence-explanation">{caseData.nlp_analysis.explanation}</p>
                )}
              </div>
            )}

            {caseData.follow_up?.guidance && (
              <div className="detail-guidance">
                <strong>{t("Follow-up Guidance:")}</strong>
                <p>{caseData.follow_up.guidance}</p>
              </div>
            )}

            <div className="detail-section gov-submission-section">
              <h4>{t("Government Dispatch & Submission Preparation")}</h4>

              <div className="gov-status-row">
                <span className="gov-pill cvki-status">
                  <CheckCircle2 size={12} />{" " + t("CVKI Case: Submitted to CVKI")}</span>
                <span className="gov-pill external-status">
                  <AlertCircle size={12} />{" " + t("Official portal submission: Not submitted")}</span>
                <span className={`gov-pill readiness-${readiness?.readiness_status || caseData.government_submission?.readiness_status || 'idle'}`}>{t("Readiness:") + " "}{t(formatReadinessStatus(readiness?.readiness_status || caseData.government_submission?.readiness_status))}
                </span>
              </div>

              <div className="gov-safety-banner">
                <strong>{t("User Safety Notice:")}</strong>{" " + t("CVKI case creation ≠ government submission. Preparing a dispatch package formats verified complaint data for official review; it does not automatically submit complaints to government websites or fabricate acknowledgment numbers.")}</div>

              <div className="detail-grid" style={{ marginTop: '8px' }}>
                <p>
                  <span>{t("Authority Verification:")}</span>
                  <strong>
                    {caseData.authority?.authority_status === 'verified'
                      ? t("Verified")
                      : caseData.authority?.authority_status === 'partially_verified'
                      ? t("Partially Verified")
                      : t("Not Verified")}
                  </strong>
                </p>
                <p>
                  <span>{t("Official portal status:")}</span>
                  <strong className="sub-status-text">{t(caseData.government_submission?.submission_status || "Not Submitted")}</strong>
                </p>
              </div>

              <div className="official-evidence-box" style={{ marginTop: '8px' }}>
                <strong style={{ fontSize: '11px', color: 'var(--forest)' }}>{t("Official Evidence Sources:")}</strong>
                {(() => {
                  const sources = readiness?.official_sources || caseData.government_submission?.official_sources || caseData.authority?.evidence_records || [];
                  if (sources.length === 0) {
                    return <p style={{ fontSize: '11px', color: 'var(--muted)', margin: '4px 0 0' }}>{t("Official government submission destination could not be verified for this case.")}</p>;
                  }
                  return (
                    <ul className="reasons-list" style={{ marginTop: '4px' }}>
                      {sources.map((src, idx) => (
                        <li key={idx} style={{ fontSize: '11px' }}>
                          <strong>{src.source_name || src.source || 'Official Source'}</strong>
                          {src.domain && ` (${src.domain})`}
                          {(src.url || src.official_source_url) && (
                            <> — <a href={src.url || src.official_source_url} target="_blank" rel="noopener noreferrer" className="official-source-link">{src.url || src.official_source_url} <ExternalLink size={10} /></a></>
                          )}
                        </li>
                      ))}
                    </ul>
                  );
                })()}
              </div>

              {readiness?.reasons?.length > 0 && (
                <div className="priority-reasons-box" style={{ marginTop: '8px' }}>
                  <strong style={{ fontSize: '11px', color: readiness.readiness_status === 'blocked' ? 'var(--error)' : 'var(--forest)' }}>
                    {readiness.readiness_status === 'blocked' ? t("Readiness Blockers:") : t("Evaluation Notes:")}
                  </strong>
                  <ul className="reasons-list">
                    {readiness.reasons.map((r, idx) => (
                      <li key={idx}>{r}</li>
                    ))}
                  </ul>
                </div>
              )}

              {govMessage && (
                <div className="message success-message" style={{ margin: '8px 0', fontSize: '11px' }}>
                  <CheckCircle2 size={14} /> <span>{govMessage}</span>
                </div>
              )}
              {govError && (
                <div className="message error-message" style={{ margin: '8px 0', fontSize: '11px' }}>
                  <AlertCircle size={14} /> <span>{t(govError)}</span>
                </div>
              )}

              <div className="gov-action-buttons">
                <button
                  type="button"
                  className="gov-action-btn"
                  onClick={handleCheckReadiness}
                  disabled={isCheckingReadiness || isPreparingSubmission}
                >
                  {isCheckingReadiness ? <LoaderCircle className="spin" size={13} /> : <ScanSearch size={13} />}{t("Check Submission Readiness")}</button>
                <button
                  type="button"
                  className="gov-action-btn primary"
                  onClick={handlePrepareSubmission}
                  disabled={isPreparingSubmission || isCheckingReadiness || readiness?.readiness_status === 'blocked'}
                >
                  {isPreparingSubmission ? <LoaderCircle className="spin" size={13} /> : <Sparkles size={13} />}{t("Prepare Government Submission")}</button>
              </div>

              {caseData.government_submission?.package && (
                <div className="gov-package-card">
                  <h5>{t("Prepared Government Submission Package")}</h5>
                  {caseData.follow_up?.official_guidance?.official_portal_url && (
                    <p>{t("This package is ready for your review. Submit it on the official portal and save its acknowledgement number.")}</p>
                  )}
                  <div className="detail-grid" style={{ fontSize: '11px' }}>
                    <p><span>{t("Prepared At:")}</span> <strong>{formatDate(caseData.government_submission.prepared_at)}</strong></p>
                    <p><span>{t("Dispatch Status:")}</span> <strong>{caseData.government_submission.submission_status || 'NOT_SUBMITTED'}</strong></p>
                    <p><span>{t("Road Owner:")}</span> <strong>{caseData.government_submission.package.road_owner || 'Unassigned'}</strong></p>
                    <p><span>{t("Maintenance Body:")}</span> <strong>{caseData.government_submission.package.maintenance_authority || 'Unassigned'}</strong></p>
                    {caseData.government_submission.package.builder_or_contractor && (
                      <p><span>{t("Verified Contractor:")}</span> <strong>{caseData.government_submission.package.builder_or_contractor}</strong></p>
                    )}
                  </div>
                  {caseData.government_submission.limitations?.length > 0 && (
                    <div style={{ marginTop: '6px' }}>
                      <span style={{ fontSize: '10px', color: 'var(--muted)' }}>{t("Limitations:")}</span>
                      <ul className="reasons-list" style={{ fontSize: '10px' }}>
                        {caseData.government_submission.limitations.map((lim, idx) => (
                          <li key={idx}>{lim}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                  <div className="gov-action-buttons">
                    <button type="button" className="gov-action-btn" onClick={handleDownloadSubmission}>
                      <Download size={13} />{t("Download complaint package")}
                    </button>
                    {caseData.follow_up?.official_guidance?.official_portal_url && (
                      <a className="gov-action-btn primary" href={caseData.follow_up.official_guidance.official_portal_url} target="_blank" rel="noopener noreferrer">
                        <ExternalLink size={13} />{t("Open official portal")}
                      </a>
                    )}
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

function DetectionWorkspace({ currentUser, onOpenAuth }) {
  const { t } = useLanguage();
  const [cameraOpen, setCameraOpen] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState('');
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [location, setLocation] = useState(null);
  const [locationState, setLocationState] = useState('idle');
  const [locationError, setLocationError] = useState('');
  const [showLocationPicker, setShowLocationPicker] = useState(false);
  const locationLookup = useRef(0);
  const [authority, setAuthority] = useState(null);
  const [authorityError, setAuthorityError] = useState('');
  const [complaint, setComplaint] = useState(null);
  const [complaintText, setComplaintText] = useState('');
  const [complaintTitle, setComplaintTitle] = useState('');
  const [complaintLanguage, setComplaintLanguage] = useState('en');
  const [category, setCategory] = useState('');
  const [subcategory, setSubcategory] = useState('');
  const [isGeneratingComplaint, setIsGeneratingComplaint] = useState(false);
  const [complaintError, setComplaintError] = useState('');
  const [copyStatus, setCopyStatus] = useState('');
  const [cvkiCase, setCvkiCase] = useState(null);
  const [caseStatus, setCaseStatus] = useState(null);
  const [caseError, setCaseError] = useState('');
  const [isCreatingCase, setIsCreatingCase] = useState(false);
  const [liveIntelligence, setLiveIntelligence] = useState(null);
  const [isLoadingIntelligence, setIsLoadingIntelligence] = useState(false);
  const [intelligenceWarning, setIntelligenceWarning] = useState('');
  const intelligenceRequest = useRef(0);
  const reportBusy = isAnalyzing || isGeneratingComplaint || isCreatingCase;
  const selectedIssue = issueCategories.find((issue) => issue.id === category);
  const strongestDetection = result?.detections.reduce((best, current) => (
    !best || current.confidence > best.confidence ? current : best
  ), null);

  function reportLocation() {
    if (!location) return null;
    const { address, coordinates } = location;
    return {
      road: address?.road,
      area: address?.area,
      city: address?.city,
      district: address?.district,
      state: address?.state,
      latitude: coordinates.latitude,
      longitude: coordinates.longitude,
      accuracy_m: coordinates.accuracy_meters,
    };
  }

  useEffect(() => () => {
    if (previewUrl) URL.revokeObjectURL(previewUrl);
  }, [previewUrl]);

  function handleFileChange(event) {
    intelligenceRequest.current++;
    setIsLoadingIntelligence(false);
    setCameraOpen(false);
    const file = event.target.files?.[0] || null;
    const validationError = validateFile(file);
    setResult(null);
    setComplaint(null);
    setComplaintText('');
    setComplaintTitle('');
    setComplaintError('');
    setCvkiCase(null);
    setCaseStatus(null);
    setCaseError('');
    setLiveIntelligence(null);
    setIntelligenceWarning('');
    setError(validationError || '');
    if (validationError) {
      setSelectedFile(null);
      setPreviewUrl((currentUrl) => {
        if (currentUrl) URL.revokeObjectURL(currentUrl);
        return '';
      });
      return;
    }

    setSelectedFile(file);
    setPreviewUrl((currentUrl) => {
      if (currentUrl) URL.revokeObjectURL(currentUrl);
      return URL.createObjectURL(file);
    });
  }

  function resetWorkspace() {
    intelligenceRequest.current++;
    setCameraOpen(false);
    setSelectedFile(null);
    setResult(null);
    setError('');
    setComplaint(null);
    setComplaintText('');
    setComplaintTitle('');
    setComplaintError('');
    setCvkiCase(null);
    setCaseStatus(null);
    setCaseError('');
    setLiveIntelligence(null);
    setIsLoadingIntelligence(false);
    setIntelligenceWarning('');
    setPreviewUrl((currentUrl) => {
      if (currentUrl) URL.revokeObjectURL(currentUrl);
      return '';
    });
  }

  async function handleAnalyze(file = selectedFile) {
    const validationError = validateFile(file);
    if (validationError) {
      setError(validationError);
      return;
    }

    intelligenceRequest.current++;
    setIsAnalyzing(true);
    setError('');
    setResult(null);
    setComplaint(null);
    setComplaintText('');
    setComplaintTitle('');
    setComplaintError('');
    setCvkiCase(null);
    setCaseStatus(null);
    setCaseError('');
    setLiveIntelligence(null);
    setIsLoadingIntelligence(false);
    setIntelligenceWarning('');
    try {
      const pixels = await getImagePixelCount(file);
      if (pixels > 16000000) throw new DetectionApiError('Image dimensions exceed 16 megapixels.', 413);
      const payload = await predictImage(file);
      setResult(payload);
      setComplaint(null);
      setComplaintText('');
      setComplaintTitle('');
      setCvkiCase(null);
      setCaseStatus(null);
    } catch (caughtError) {
      const message = caughtError instanceof DetectionApiError
        ? caughtError.message
        : 'The image could not be analyzed. Try again.';
      setError(message);
      setResult(null);
    } finally {
      setIsAnalyzing(false);
    }
  }

  async function fetchLiveIntelligence(title, description, issueCat, cvConfidence, locPayload, authPayload) {
    const request = ++intelligenceRequest.current;
    setIsLoadingIntelligence(true);
    setIntelligenceWarning('');
    try {
      const nlp = await analyzeNlpComplaint({
        title,
        description,
        language: complaintLanguage,
        issue_class: issueCat,
      });

      let dup = null;
      if (currentUser) {
        try {
          dup = await checkDuplicateComplaint({
            complaint_text: `${title} ${description}`.trim(),
            issue_category: issueCat,
            latitude: locPayload?.latitude ?? null,
            longitude: locPayload?.longitude ?? null,
          });
        } catch {
          dup = null;
          if (request === intelligenceRequest.current) setIntelligenceWarning('Duplicate analysis is unavailable; priority analysis may omit duplicate signals.');
        }
      }

      const prio = await scorePriority({
        issue_category: issueCat,
        cv_confidence: cvConfidence,
        nlp_analysis: nlp,
        duplicate_analysis: dup,
        location_context: locPayload,
        authority_context: authPayload,
      });

      if (request === intelligenceRequest.current) setLiveIntelligence({ nlp, dup, prio });
    } catch {
      if (request === intelligenceRequest.current) setIntelligenceWarning('Additional complaint intelligence could not be loaded. The draft remains available.');
    } finally {
      if (request === intelligenceRequest.current) setIsLoadingIntelligence(false);
    }
  }

  async function handleGenerateComplaint() {
    if (reportBusy || cameraOpen || (!category && !strongestDetection)) return;
    intelligenceRequest.current++;
    setIsLoadingIntelligence(false);
    const detection = category
      ? { class_name: category, confidence: 0, source: 'manual' }
      : { class_name: strongestDetection.class_name, confidence: strongestDetection.confidence, source: 'vision' };
    setIsGeneratingComplaint(true);
    setComplaintError('');
    setCopyStatus('');
    setComplaint(null);
    setComplaintText('');
    setComplaintTitle('');
    setCvkiCase(null);
    setCaseStatus(null);
    setLiveIntelligence(null);
    setIntelligenceWarning('');
    try {
      const locationPayload = reportLocation();
      const payload = await generateComplaintDraft({
        detection,
        subcategory: subcategory || null,
        location: locationPayload,
        authority: authority?.authority || null,
        language: complaintLanguage,
        imageAttached: false,
      });
      setComplaint({ ...payload, detection, subcategory: subcategory || null, locationPayload });
      setComplaintTitle(payload.title);
      setComplaintText(payload.description);
      setCvkiCase(null);
      setCaseStatus(null);
      fetchLiveIntelligence(payload.title, payload.description, detection.class_name, detection.confidence, locationPayload, authority?.authority || null);
    } catch (caughtError) {
      setComplaintError(caughtError instanceof ComplaintApiError ? caughtError.message : 'The complaint draft could not be generated.');
    } finally {
      setIsGeneratingComplaint(false);
    }
  }

  async function handleCopyComplaint() {
    try {
      await navigator.clipboard.writeText(complaintText);
      setCopyStatus('Copied');
    } catch {
      setCopyStatus('Copy unavailable');
    }
  }

  async function handleCreateCase() {
    if (!complaint || cvkiCase || reportBusy || cameraOpen || locationState === 'loading') return;

    if (!currentUser) {
      setCaseError('Please sign in or register to create and track your CVKI case.');
      onOpenAuth('login');
      return;
    }

    if (!complaint.locationPayload) {
      setCaseError('Add the issue location, then update the draft before submitting.');
      return;
    }
    if (complaint.locationPayload.latitude !== location?.coordinates.latitude || complaint.locationPayload.longitude !== location?.coordinates.longitude) {
      setCaseError('The issue location changed. Update the draft before submitting.');
      return;
    }
    if (!complaintTitle.trim() || !complaintText.trim()) {
      setCaseError('Enter a title and description for your report.');
      return;
    }
    setIsCreatingCase(true);
    setCaseError('');
    try {
      const payload = {
        issue: { ...complaint.detection, subcategory: complaint.subcategory, label: complaint.issue_label, severity: complaint.severity },
        location: complaint.locationPayload,
        complaint: { language: complaint.language, title: complaintTitle.trim(), description: complaintText.trim() },
      };
      const created = selectedFile ? await createCvkiCaseWithPhoto(payload, selectedFile) : await createCvkiCase(payload);
      setCvkiCase(created);
      setCaseStatus(null);
    } catch (caughtError) {
      if (caughtError instanceof ComplaintCaseApiError && caughtError.status === 401) {
        setCaseError('Your session has expired. Please sign in again.');
        onOpenAuth('login');
      } else {
        setCaseError(caughtError instanceof ComplaintCaseApiError ? caughtError.message : 'The CVKI case could not be created.');
      }
    } finally {
      setIsCreatingCase(false);
    }
  }

  async function handleViewCaseStatus() {
    if (!cvkiCase) return;
    try {
      setCaseStatus(await getCvkiCaseStatus(cvkiCase.reference_id));
      setCaseError('');
    } catch (caughtError) {
      setCaseError(caughtError instanceof ComplaintCaseApiError ? caughtError.message : 'The CVKI case status could not be loaded.');
    }
  }

  async function lookupLocation(coordinates, requestId) {
    setLocation({ coordinates, address: null });
    try {
      const address = await reverseGeocode(coordinates);
      if (requestId !== locationLookup.current) return;
      setLocation({ coordinates, address });
      setLocationState('ready');
      try {
        const result = await resolveAuthority({ coordinates, address });
        if (requestId === locationLookup.current) setAuthority(result);
      } catch (caughtError) {
        if (requestId === locationLookup.current) setAuthorityError(caughtError.message || 'Authority information is temporarily unavailable.');
      }
    } catch (caughtError) {
      if (requestId !== locationLookup.current) return;
      setLocationState('partial');
      setLocationError(caughtError.message || 'Coordinates available, but road information could not be resolved.');
    }
  }

  function beginLocationLookup() {
    const requestId = ++locationLookup.current;
    setLocationState('loading');
    setLocationError('');
    setAuthority(null);
    setAuthorityError('');
    return requestId;
  }

  async function handleUseLocation() {
    if (reportBusy) return;
    const requestId = beginLocationLookup();
    try {
      const position = await getCurrentLocation();
      const coordinates = normalizePosition(position);
      if (requestId === locationLookup.current) await lookupLocation(coordinates, requestId);
    } catch (caughtError) {
      if (requestId !== locationLookup.current) return;
      setLocationState(location ? 'partial' : 'error');
      setLocationError(locationErrorMessage(caughtError));
    }
  }

  function handleMapLocation(coordinates) {
    if (reportBusy) return;
    lookupLocation(coordinates, beginLocationLookup());
  }

  return (
    <section className="workspace" aria-labelledby="workspace-title">
      <div className="workspace-intro">
        <div>
          <h1 id="workspace-title">{t('Report a civic issue')}</h1>
          <p className="intro-copy">{t("Analyze a photo for an open or damaged manhole, a damaged or missing road sign, or road waterlogging. Report garbage overflow or open and blocked drains by choosing the category manually.")}</p>
        </div>
      </div>

      <div className="workspace-grid">
        <div className="control-column">
          <div className="panel upload-panel">
            <div className="panel-heading">
              <div className="icon-box"><Upload size={18} /></div>
              <div>
                <h3>{t("Inspect an image")}</h3>
                <p>{t("JPG, PNG, or WEBP · up to 10 MB")}</p>
              </div>
            </div>
            <label className="file-drop" htmlFor="image-upload">
              <FileImage size={30} strokeWidth={1.5} />
              <strong>{selectedFile ? t("Choose a different image") : t('Upload image')}</strong>
              <span>{selectedFile ? selectedFile.name : t("Select an optional report photo")}</span>
              <input
                id="image-upload"
                type="file"
                accept=".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"
                onChange={handleFileChange}
                disabled={reportBusy}
              />
            </label>
            <button type="button" className="secondary-button" disabled={reportBusy || cameraOpen} onClick={() => setCameraOpen(true)}>{t('Capture using camera')}</button>
            {cameraOpen && <CameraCapture t={t} onClose={() => setCameraOpen(false)} onConfirm={file => {
              setCameraOpen(false);
              handleFileChange({ target: { files: [file] } });
              handleAnalyze(file);
            }} />}
            {previewUrl && (
              <div className="preview-frame">
                <img src={previewUrl} alt={t("Selected civic inspection")} />
              </div>
            )}
            <div className="action-row">
              <button className="primary-button" type="button" onClick={() => handleAnalyze()} disabled={!selectedFile || reportBusy || cameraOpen}>
                {isAnalyzing ? <LoaderCircle className="spin" size={18} /> : <ScanSearch size={18} />}
                {t(isAnalyzing ? 'Analyzing image' : 'Analyze image')}
                {!isAnalyzing && <ArrowRight size={16} />}
              </button>
              {(selectedFile || result || error) && (
                <button className="icon-button" type="button" onClick={resetWorkspace} disabled={reportBusy} title={t("Reset inspection")}>
                  <RotateCcw size={18} />
                  <span className="sr-only">{t("Reset inspection")}</span>
                </button>
              )}
            </div>
            {error && (
              <div className="message error-message" role="alert">
                <AlertCircle size={18} /> <span>{t(error)}</span>
              </div>
            )}
          </div>
          <div className="privacy-note"><Shield size={16} />{" " + t("Submitted report photos are visible to you and authorized reviewers.")}</div>
          <div className="panel location-panel">
            <div className="panel-heading">
              <div className="icon-box"><LocateFixed size={18} /></div>
              <div>
                <h3>{t("Location")}</h3>
                <p>{t("Only requested when you choose to use it")}</p>
              </div>
            </div>
            <button className="location-button" type="button" onClick={handleUseLocation} disabled={reportBusy || locationState === 'loading'}>
              {locationState === 'loading' ? <LoaderCircle className="spin" size={17} /> : <LocateFixed size={17} />}
              {locationState === 'loading' ? t("Finding your location") : location ? t("Refresh current location") : t("Use My Current Location")}
            </button>
            <button className="text-button" type="button" onClick={() => setShowLocationPicker((show) => !show)} aria-expanded={showLocationPicker}>
              <MapPin size={15} /> {showLocationPicker ? t("Hide map") : t("Choose location on map")}
            </button>
            {showLocationPicker && (
              <>
                <LocationPicker coordinates={location?.coordinates} onSelect={handleMapLocation} />
                <form className="civic-report-fields" onSubmit={(event) => {
                  event.preventDefault();
                  const values = new FormData(event.currentTarget);
                  handleMapLocation({ latitude: Number(values.get('latitude')), longitude: Number(values.get('longitude')) });
                }}>
                  <label className="form-label">{t("Latitude")}<input className="form-input" name="latitude" type="number" step="any" min="-90" max="90" required /></label>
                  <label className="form-label">{t("Longitude")}<input className="form-input" name="longitude" type="number" step="any" min="-180" max="180" required /></label>
                  <button className="secondary-button" type="submit" disabled={reportBusy}>{t("Use these coordinates")}</button>
                </form>
              </>
            )}
            {location && (
              <div className="location-details">
                <p><span>{t("Road")}</span><strong>{location.address?.road || 'Unavailable'}</strong></p>
                <p><span>{t("Area")}</span><strong>{location.address?.area || 'Unavailable'}</strong></p>
                <p><span>{t("City")}</span><strong>{location.address?.city || 'Unavailable'}</strong></p>
                <p><span>{t("District")}</span><strong>{location.address?.district || 'Unavailable'}</strong></p>
                <p><span>{t("State")}</span><strong>{location.address?.state || 'Unavailable'}</strong></p>
                <p><span>{t("Country")}</span><strong>{location.address?.country || 'Unavailable'}</strong></p>
                <p><span>{t("Jurisdiction context")}</span><strong>{location.address?.jurisdiction?.name || 'Unknown'}</strong></p>
                <p><span>{t("Source")}</span><strong>{location.address?.source || 'Unavailable'}</strong></p>
                <p><span>{t("Resolution")}</span><strong>{location.address?.resolution_status || 'Unresolved'}</strong></p>
                {!location.address?.road && <div className="location-inline-message">{location.address?.message || 'Coordinates available, but road information could not be resolved.'}</div>}
                <p><span>{t("Coordinates")}</span><strong>{location.coordinates.latitude.toFixed(5)}, {location.coordinates.longitude.toFixed(5)}</strong></p>
                {Number.isFinite(location.coordinates.accuracy_meters) && <p><span>{t("Accuracy")}</span><strong>±{Math.round(location.coordinates.accuracy_meters)}{" " + t("m")}</strong></p>}
              </div>
            )}
            {locationError && <div className="message error-message" role="alert"><AlertCircle size={17} /><span>{t(locationError)}</span></div>}
            {(locationState === 'error' || locationState === 'partial') && (
              <button className="text-button" type="button" onClick={handleUseLocation}>{t("Try again")}</button>
            )}
            {authority && (
              <div className="authority-panel">
                <div className="authority-title">
                  <strong>{t("Responsible Authority")}</strong>
                  <div className="authority-badges-wrap">
                    <span className={`authority-status ${authority.authority.authority_status}`}>
                      {authority.authority.authority_status.replaceAll('_', ' ')}
                    </span>
                    {authority.authority.source_status === 'conflict' ? (
                      <span className="authority-badge conflict">{t("Conflicting Official Sources")}</span>
                    ) : authority.authority.freshness === 'stale' || authority.authority.source_status === 'cached_stale' ? (
                      <span className="authority-badge stale">{t("Stale Evidence")}</span>
                    ) : authority.authority.source_status === 'cached_fresh' ? (
                      <span className="authority-badge cached_fresh">{t("Cached (Fresh)")}</span>
                    ) : authority.authority.source_status === 'live' ? (
                      <span className="authority-badge live">{t("Live Source")}</span>
                    ) : authority.authority.source_status === 'unavailable' ? (
                      <span className="authority-badge unavailable">{t("Source Unavailable")}</span>
                    ) : null}
                  </div>
                </div>

                {authority.authority.citizen_explanation && (
                  <p className="authority-explanation">{authority.authority.citizen_explanation}</p>
                )}

                {authority.authority.conflicts && authority.authority.conflicts.length > 0 && (
                  <div className="authority-conflict-alert">
                    <strong>{t("Discrepancy in Official Records:")}</strong>
                    {authority.authority.conflicts.map((conf, cIdx) => (
                      <p key={`conf-${cIdx}`}>
                        {conf.conflicting_attribute?.replaceAll('_', ' ')}{" " + t("conflict between") + " "}{conf.source_a} ({conf.claim_a}{t(") and") + " "}{conf.source_b} ({conf.claim_b}).
                      </p>
                    ))}
                  </div>
                )}

                {authority.authority.authority_status === 'not_verified' && !authority.authority.conflicts?.length && (
                  <p className="authority-warning">{t("CVKI could not verify the responsible authority from available official sources. Please verify the authority before submitting a government complaint.")}</p>
                )}

                <div className="authority-role-item">
                  <span>{t("Road Owner")}</span>
                  <strong>{authority.authority.road_owner?.name || 'Unverified'}</strong>
                </div>
                <div className="authority-role-item">
                  <span>{t("Maintenance Authority")}</span>
                  <strong>
                    {authority.authority.maintenance_authority?.name || (
                      authority.authority.conflicts?.some((c) => c.conflicting_attribute === 'maintenance_authority')
                        ? 'Conflicting Official Records'
                        : 'Unverified'
                    )}
                  </strong>
                </div>
                <div className="authority-role-item">
                  <span>{t("Builder / Contractor")}</span>
                  <strong>
                    {authority.authority.builder_or_contractor?.name || 'None on record (Explicit tender/contract required)'}
                  </strong>
                </div>

                {(authority.authority.sources?.length > 0 || authority.authority.evidence?.length > 0) && (
                  <details className="authority-details">
                    <summary>{t("Official Source Provenance (")}{authority.authority.evidence?.length || 0}{" " + t("records)")}</summary>
                    {authority.authority.sources && authority.authority.sources.length > 0 && (
                      <div className="authority-sources-block" style={{ marginTop: '8px' }}>
                        <span className="section-mini-heading">{t("Official Sources")}</span>
                        {authority.authority.sources.map((src) => (
                          <div key={src.source_id} className="official-source-item">
                            <strong>{src.source_name}</strong>
                            <small>{src.source_type?.replaceAll('_', ' ')}</small>
                            {src.source_url && (
                              <a href={src.source_url} target="_blank" rel="noopener noreferrer" className="official-source-link">
                                {src.source_url} <ExternalLink size={11} />
                              </a>
                            )}
                          </div>
                        ))}
                      </div>
                    )}
                    {authority.authority.evidence && authority.authority.evidence.length > 0 && (
                      <div className="authority-evidence" style={{ marginTop: '8px' }}>
                        <span className="section-mini-heading">{t("Evidence Trail")}</span>
                        {authority.authority.evidence.map((item, idx) => (
                          <div className="authority-evidence-item" key={`${item.source_name}-${idx}`}>
                            <div className="authority-evidence-meta">
                              <span>{item.matched_attribute?.replaceAll('_', ' ') || 'Unlinked source record'}</span>
                              <span className={`authority-evidence-state ${item.verification_state || 'not_verified'}`}>
                                {(item.verification_state || 'not_verified').replaceAll('_', ' ')}
                                {item.freshness && item.freshness !== 'unknown' ? ` (${item.freshness})` : ''}
                              </span>
                            </div>
                            <strong>{item.source_name}: {item.claim}</strong>
                            {item.reference && <small>{t("Reference:") + " "}{item.reference}</small>}
                            {item.explanation && <p>{item.explanation}</p>}
                          </div>
                        ))}
                      </div>
                    )}
                  </details>
                )}

                {authority.authority.limitations && authority.authority.limitations.length > 0 && (
                  <div className="authority-limitations">
                    <span className="section-mini-heading">{t("Limitations")}</span>
                    {authority.authority.limitations.map((item) => (
                      <strong key={item}>{item}</strong>
                    ))}
                  </div>
                )}
              </div>
            )}
            {authorityError && <div className="message error-message" role="alert"><AlertCircle size={17} /><span>{t(authorityError)}</span></div>}
          </div>
        </div>

        <div className="panel result-panel">
          <div className="panel-heading result-heading">
            <div>
              <p className="eyebrow">{t("Analysis output")}</p>
              <h3>{result ? `${result.total_detections} issue${result.total_detections === 1 ? '' : 's'} found` : t("Annotated result")}</h3>
            </div>
            {result && <span className="result-version">{result.model_version}</span>}
          </div>
          {result ? (
            <>
              <div className="annotated-frame">
                <img src={result.annotated_image} alt={t("Annotated detection result")} />
              </div>
              {result.total_detections === 0 ? (
                <div className="message success-message"><CheckCircle2 size={18} /><span>{t("No civic issue detected in this image.")}</span></div>
              ) : (
                <div className="detection-list">
                  {result.detections.map((detection, index) => (
                    <div className="detection-row" key={`${detection.class_id}-${index}`}>
                      <div className="detection-marker" />
                      <div className="detection-info">
                        <strong>{t(formatClassName(detection.class_name))}</strong>
                        <span>{detection.class_name}</span>
                      </div>
                      <div className="confidence-value">{Math.round(detection.confidence * 100)}%</div>
                      <div className="bbox-value">{detection.bbox.x1}, {detection.bbox.y1} → {detection.bbox.x2}, {detection.bbox.y2}</div>
                    </div>
                  ))}
                </div>
              )}
            </>
          ) : (
            <div className="result-empty">
              <div className="empty-icon"><ScanSearch size={28} /></div>
              <h4>{t("Image analysis is optional")}</h4>
              <p>{t("Run analysis to see an annotated image or choose a reporting category below.")}</p>
            </div>
          )}
                <div className="complaint-panel">
                  <div className="complaint-heading">
                    <div><p className="eyebrow">{t("Citizen draft")}</p><h3>{t("Prepare a complaint")}</h3></div>
                    <span className="draft-only-badge">{t("Draft only")}</span>
                  </div>
                  <div className="civic-report-fields">
                    <label className="form-label">{t("Issue category")}<select className="form-input" value={category} disabled={reportBusy || cameraOpen} onChange={(event) => {
                        setCategory(event.target.value);
                        setSubcategory('');
                        setComplaint(null);
                      }}>
                        <option value="">{strongestDetection ? `${t("Use AI suggestion")} – ${t(formatClassName(strongestDetection.class_name))}` : t("Select a category")}</option>
                        {issueCategories.map((issue) => <option value={issue.id} key={issue.id}>{t(issue.name)}</option>)}
                      </select>
                    </label>
                    {selectedIssue?.subcategories && (
                      <>
                        <label className="form-label">{t("Subcategory")}<select className="form-input" value={subcategory} disabled={reportBusy || cameraOpen} onChange={(event) => {
                            setSubcategory(event.target.value);
                            setComplaint(null);
                          }}>
                            <option value="">{t("Select a subcategory")}</option>
                            {selectedIssue.subcategories.map((item) => <option key={item} value={item}>{t(item)}</option>)}
                          </select>
                        </label>
                        <p>{t("AI detection for this category is pending. You can submit a manual report.")}</p>
                      </>
                    )}
                  </div>
                  <div className="complaint-controls">
                    <label htmlFor="complaint-language">{t("Language")}</label>
                    <select id="complaint-language" value={complaintLanguage} onChange={(event) => setComplaintLanguage(event.target.value)} disabled={reportBusy || cameraOpen}>
                      <option value="en">{t("English")}</option>
                      <option value="hi">{t("Hindi")}</option>
                      <option value="hinglish">{t("Hinglish")}</option>
                    </select>
                    <button className="secondary-button" type="button" onClick={handleGenerateComplaint} disabled={reportBusy || cameraOpen || locationState === 'loading' || (!category && !strongestDetection) || (Boolean(selectedIssue?.subcategories) && !subcategory)}>
                      {isGeneratingComplaint ? <LoaderCircle className="spin" size={16} /> : <FileImage size={16} />}
                      {complaint ? t("Update draft") : t("Prepare report draft")}
                    </button>
                  </div>
                  {complaint && (
                    <>
                      <div className="complaint-meta"><span>{complaint.issue_label}</span><span>{t(complaint.severity)}{" " + t("priority")}</span><span>{complaint.authority_status.replaceAll('_', ' ')}</span></div>
                      <input className="complaint-title-input" value={complaintTitle} maxLength={250} onChange={(event) => setComplaintTitle(event.target.value)} aria-label={t("Editable complaint title")} />
                      <textarea className="complaint-text" value={complaintText} maxLength={5000} onChange={(event) => setComplaintText(event.target.value)} aria-label={t("Editable complaint draft")} />
                      <div className="complaint-actions">
                        <button className="secondary-button" type="button" onClick={handleCopyComplaint}>
                          <CheckCircle2 size={16} /> {copyStatus || 'Copy Complaint'}
                        </button>
                        <button className="secondary-button case-create-button" type="button" onClick={handleCreateCase} disabled={reportBusy || cameraOpen || locationState === 'loading' || Boolean(cvkiCase)}>
                          {isCreatingCase ? <LoaderCircle className="spin" size={16} /> : <CheckCircle2 size={16} />}
                          {isCreatingCase ? t("Submitting report") : cvkiCase ? t("Report submitted") : t("Submit CVKI report")}
                        </button>
                      </div>
                      <span className="draft-note">{t("For an official grievance, file separately using the government portal guidance.")}</span>

                      {isLoadingIntelligence && (
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '11px', color: 'var(--muted)', marginTop: '8px' }}>
                          <LoaderCircle className="spin" size={13} />{" " + t("Analyzing complaint intelligence and priority triage...")}</div>
                      )}

                      {liveIntelligence && (
                        <div className="intelligence-card">
                          <div className="intelligence-header-row">
                            <span className="intelligence-title">
                              <Sparkles size={15} />{" " + t("Civic Intelligence & Triage")}</span>
                            {liveIntelligence.prio && (
                              <span className={`priority-badge-tag ${liveIntelligence.prio.priority_level.toLowerCase()}`}>
                                {liveIntelligence.prio.priority_level} — {liveIntelligence.prio.risk_level}{" " + t("Priority")}</span>
                            )}
                            {intelligenceWarning && (
                              <div className="location-inline-message" role="status">{intelligenceWarning}</div>
                            )}
                          </div>

                          {liveIntelligence.prio && (
                            <div className="priority-preview-block">
                              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <strong style={{ fontSize: '11px', color: 'var(--forest)' }}>{t("Decision-Support Priority Score:")}</strong>
                                <span className="priority-score-pill">{liveIntelligence.prio.priority_score} / 100</span>
                              </div>
                              {liveIntelligence.prio.reasons?.length > 0 && (
                                <div className="priority-reasons-box" style={{ marginTop: '6px' }}>
                                  <span style={{ fontSize: '11px', fontWeight: '600' }}>{t("Why this priority?")}</span>
                                  <ul className="reasons-list">
                                    {liveIntelligence.prio.reasons.map((r, idx) => (
                                      <li key={idx}>{r}</li>
                                    ))}
                                  </ul>
                                </div>
                              )}
                            </div>
                          )}

                          {liveIntelligence.dup && (
                            <div className="duplicate-preview-block" style={{ borderTop: '1px solid #eef3ec', paddingTop: '8px' }}>
                              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <strong style={{ fontSize: '11px', color: 'var(--forest)' }}>{t("Duplicate Report Analysis:")}</strong>
                                <span className={`duplicate-badge ${liveIntelligence.dup.classification}`}>
                                  {liveIntelligence.dup.classification.replaceAll('_', ' ')}
                                </span>
                              </div>
                              <p className="intelligence-explanation" style={{ marginTop: '4px' }}>
                                {liveIntelligence.dup.reason}
                              </p>
                            </div>
                          )}

                          {liveIntelligence.nlp && (
                            <div className="nlp-preview-block" style={{ borderTop: '1px solid #eef3ec', paddingTop: '8px' }}>
                              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                                <strong style={{ fontSize: '11px', color: 'var(--forest)' }}>{t("NLP Text Intelligence:")}</strong>
                                <span style={{ fontSize: '11px', color: 'var(--muted)', background: '#f1f5f9', padding: '2px 6px', borderRadius: '4px' }}>{t("Text analysis:") + " "}{liveIntelligence.nlp.nlp_status?.replaceAll('_', ' ')}
                                </span>
                              </div>
                              {(liveIntelligence.nlp.severity_signals?.length > 0 || liveIntelligence.nlp.risk_signals?.length > 0) && (
                                <div className="signals-tag-row" style={{ marginBottom: '6px' }}>
                                  <span>{t("Signals Detected:")}</span>
                                  {liveIntelligence.nlp.severity_signals.map((s, idx) => (
                                    <span key={`sev-${idx}`} className="signal-chip severity">{s}</span>
                                  ))}
                                  {liveIntelligence.nlp.risk_signals.map((s, idx) => (
                                    <span key={`risk-${idx}`} className="signal-chip risk">{s}</span>
                                  ))}
                                </div>
                              )}
                              {liveIntelligence.nlp.extracted_entities?.length > 0 && (
                                <div className="extracted-entities-box" style={{ marginBottom: '6px' }}>
                                  <span style={{ fontSize: '11px', color: 'var(--muted)' }}>{t("Extracted Text Entities:")}</span>
                                  <div className="entity-chips">
                                    {liveIntelligence.nlp.extracted_entities.map((e, idx) => (
                                      <span key={idx} className="entity-chip">{e.name} ({e.type})</span>
                                    ))}
                                  </div>
                                </div>
                              )}
                              <p className="intelligence-explanation">
                                {liveIntelligence.nlp.explanation}
                              </p>
                            </div>
                          )}
                        </div>
                      )}

                      {complaint.guidance && (
                        <div className="official-guidance-card">
                          <div className="guidance-header-row">
                            <div>
                              <span className="eyebrow-accent">{t("M3.5 Citizen Guidance")}</span>
                              <h4>{t("Official Government Submission Process")}</h4>
                            </div>
                            <span className="guidance-status-tag">{t("Official portal submission: Not submitted")}</span>
                          </div>
                          <p className="guidance-channel">
                            <span>{t("Recommended Channel:")}</span>
                            <strong>{complaint.guidance.recommended_channel}</strong>
                          </p>
                          {complaint.guidance.official_portal_url && (
                            <p className="guidance-portal">
                              <span>{t("Official website")}</span>
                              <a
                                href={complaint.guidance.official_portal_url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="official-portal-link"
                              >
                                {complaint.guidance.official_portal_url} <ExternalLink size={12} />
                              </a>
                            </p>
                          )}
                          <Link className="civic-text-link" to={`/directory?${new URLSearchParams({ state: complaint.location?.state || '', city: complaint.location?.city || '' })}`}>{t("Browse official grievance portals") + " "}<ArrowRight size={15} /></Link>
                          <div className="guidance-steps-box">
                            <strong>{t("Step-by-Step Instructions (")}{complaint.guidance.language?.toUpperCase()}):</strong>
                            <ol className="guidance-steps-ordered">
                              {complaint.guidance.steps.map((st, idx) => (
                                <li key={idx}>{st}</li>
                              ))}
                            </ol>
                          </div>
                          <div className="guidance-prep-columns">
                            <div className="guidance-prep-col">
                              <strong>{t("What to Attach:")}</strong>
                              <ul>
                                {complaint.guidance.what_to_attach.map((item, idx) => (
                                  <li key={idx}>{item}</li>
                                ))}
                              </ul>
                            </div>
                            <div className="guidance-prep-col">
                              <strong>{t("What to Write:")}</strong>
                              <ul>
                                {complaint.guidance.what_to_write.map((item, idx) => (
                                  <li key={idx}>{item}</li>
                                ))}
                              </ul>
                            </div>
                          </div>
                        </div>
                      )}
                      {cvkiCase && (
                        <div className="case-summary">
                          <p><span>{t("CVKI Reference ID")}</span><strong>{cvkiCase.reference_id}</strong></p>
                          <p><span>{t("Status")}</span><strong>{t("Submitted to CVKI")}</strong></p>
                          <p><span>{t("Official portal status:")}</span><strong>{t(caseData.government_submission?.submission_status || "Not Submitted")}</strong></p>
                          <p><span>{t("Follow-up")}</span><strong>{cvkiCase.follow_up?.guidance || 'Track status in My Complaints'}</strong></p>
                          <button className="text-button" type="button" onClick={handleViewCaseStatus}>{t("View Case Status")}</button>
                          <Link className="civic-text-link" to={`/reports/${cvkiCase.reference_id}`}>{t("Open saved report") + " "}<ArrowRight size={15} /></Link>
                          {caseStatus && (
                            <div className="case-status-result">
                              <strong>{t(caseStatus.status.replaceAll('_', ' '))}</strong>
                              <span>{caseStatus.status_description}</span>
                            </div>
                          )}
                        </div>
                      )}
                    </>
                  )}
                  {complaintError && <div className="message error-message" role="alert"><AlertCircle size={17} /><span>{t(complaintError)}</span></div>}
                  {caseError && <div className="message error-message" role="alert"><AlertCircle size={17} /><span>{t(caseError)}</span></div>}
                </div>
        </div>
      </div>
    </section>
  );
}

function MyComplaintsView({ currentUser, onOpenAuth, onLogout, dashboard = false }) {
  const { t } = useLanguage();
  const [cases, setCases] = useState([]);
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(Boolean(currentUser));
  const [error, setError] = useState('');
  const [selectedReferenceId, setSelectedReferenceId] = useState(null);

  const limit = 5;

  async function fetchHistory(pageNum = page) {
    if (!currentUser) return;
    setLoading(true);
    setError('');
    try {
      const response = await getMyCvkiCases(pageNum, limit);
      setCases(response.items || []);
      setPage(response.page || pageNum);
      setTotal(response.total || 0);
      setTotalPages(response.pages || 1);
    } catch (err) {
      if (err instanceof ComplaintCaseApiError && err.message.includes('Authentication')) {
        setError('Your session has expired. Please sign in again.');
      } else {
        setError(err instanceof ComplaintCaseApiError ? err.message : 'Could not retrieve complaint history.');
      }
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    let isMounted = true;
    if (!currentUser) return undefined;

    getMyCvkiCases(1, limit)
      .then((response) => {
        if (!isMounted) return;
        setCases(response.items || []);
        setPage(1);
        setTotal(response.total || 0);
        setTotalPages(response.pages || 1);
      })
      .catch((err) => {
        if (!isMounted) return;
        if (err instanceof ComplaintCaseApiError && err.message.includes('Authentication')) {
          setError('Your session has expired. Please sign in again.');
        } else {
          setError(err instanceof ComplaintCaseApiError ? err.message : 'Could not retrieve complaint history.');
        }
      })
      .finally(() => {
        if (isMounted) setLoading(false);
      });

    return () => {
      isMounted = false;
    };
  }, [currentUser]);

  if (!currentUser) {
    return (
      <div className="simple-page unauthorized-page">
        <p className="eyebrow"><User size={16} />{" " + t("Citizen Authentication Required")}</p>
        <h2>{dashboard ? t("Your dashboard") : t("My Reports")}</h2>
        <p className="intro-copy">{t("Please sign in to view your CVKI complaint history and track your reported cases.")}</p>
        <div className="auth-prompt-actions">
          <button className="primary-button" type="button" onClick={() => onOpenAuth('login')}>
            <LogIn size={16} />{" " + t("Sign In")}</button>
          <button className="secondary-button" type="button" onClick={() => onOpenAuth('register')}>
            <UserPlus size={16} />{" " + t("Register")}</button>
        </div>
      </div>
    );
  }

  return (
    <div className="history-page">
      <div className="history-header">
        <div>
          <h2>{dashboard ? t("Your dashboard") : t("My Reports")}</h2>
          <p className="user-indicator">{currentUser.full_name || currentUser.email}</p>
        </div>
        <div className="history-header-actions">
          <button
            className="secondary-button"
            type="button"
            onClick={() => fetchHistory(page)}
            disabled={loading}
            title={t("Reload cases")}
          >
            <RefreshCw className={loading ? 'spin' : ''} size={15} />
            <span>{t("Refresh")}</span>
          </button>
          <button
            className="secondary-button logout-btn"
            type="button"
            onClick={onLogout}
            title={t("Sign out of your account")}
          >
            <LogOut size={15} />
            <span>{t("Logout")}</span>
          </button>
        </div>
      </div>

      {dashboard && (
        <div className="civic-dashboard-summary">
          <div><strong>{loading ? '…' : error ? t("Unavailable") : total}</strong><span>{t("Reports submitted")}</span></div>
          <Link className="civic-button civic-button-primary" to="/report">{t('Report an issue')}</Link>
          <Link className="civic-button civic-button-light" to="/my-complaints">{t("My Reports")}</Link>
          <Link className="civic-button civic-button-light" to="/map">{t("View report locations")}</Link>
          <Link className="civic-button civic-button-light" to="/profile">{t("Manage profile")}</Link>
        </div>
      )}
      {error && (
        <div className="message error-message" role="alert">
          <AlertCircle size={18} />
          <span>{t(error)}</span>
          <button className="text-button retry-btn" type="button" onClick={() => fetchHistory(page)}>{t("Try again")}</button>
        </div>
      )}

      {loading && cases.length === 0 ? (
        <div className="history-loading">
          <LoaderCircle className="spin" size={32} />
          <p>{t("Loading your complaint history...")}</p>
        </div>
      ) : cases.length === 0 && !error ? (
        <div className="history-empty-card">
          <div className="empty-icon"><ScanSearch size={28} /></div>
          <h3>{t("You have not created any CVKI cases yet.")}</h3>
          <p>{t("When you inspect a street problem and create a case, it will appear here for you to track.")}</p>
          <Link to="/report" className="primary-button empty-action">
            <ScanSearch size={16} />{" " + t("Report an issue")}</Link>
        </div>
      ) : cases.length > 0 ? (
        <div className="history-table-container">
          <div className="cases-grid">
            {cases.map((c) => (
              <div key={c.reference_id} className="case-card">
                <div className="case-card-header">
                  <span className="case-ref-tag">{c.reference_id}</span>
                  <span className="case-date-tag">{formatDate(c.created_at)}</span>
                </div>

                <div className="case-card-body">
                  <h4 className="case-issue-title">{t(c.issue_label || formatClassName(c.issue_class || 'Civic Issue'))}</h4>
                  <p className="case-loc-summary">
                    📍 {formatLocationSummary(c.location_summary)}
                  </p>
                  <p className="case-complaint-title">
                    &ldquo;{c.title}&rdquo;
                  </p>
                </div>

                <div className="case-card-meta">
                  <div className="status-pill-group">
                    <span className="status-pill submitted">
                      {t(formatReadinessStatus(c.status))}
                    </span>
                    <span className="status-pill external-not-submitted">{t("Government Submission:") + " "}{t(formatReadinessStatus(c.external_submission_status))}
                    </span>
                  </div>
                  <button
                    className="secondary-button view-detail-btn"
                    type="button"
                    onClick={() => setSelectedReferenceId(c.reference_id)}
                  >{t("View Details")}</button>
                </div>
              </div>
            ))}
          </div>

          <div className="pagination-bar">
            <span className="pagination-info">{t("Showing page") + " "}<strong>{page}</strong>{" " + t("of") + " "}<strong>{totalPages}</strong> ({total}{" " + t("total case")}{total === 1 ? '' : t("s")})
            </span>
            <div className="pagination-buttons">
              <button
                className="icon-button"
                type="button"
                onClick={() => fetchHistory(page - 1)}
                disabled={page <= 1 || loading}
                title={t("Previous page")}
              >
                <ChevronLeft size={16} />
                <span className="sr-only">{t("Previous page")}</span>
              </button>
              <button
                className="icon-button"
                type="button"
                onClick={() => fetchHistory(page + 1)}
                disabled={page >= totalPages || loading}
                title={t("Next page")}
              >
                <ChevronRight size={16} />
                <span className="sr-only">{t("Next page")}</span>
              </button>
            </div>
          </div>
        </div>
      ) : null}

      {selectedReferenceId && (
        <CaseDetailModal
          referenceId={selectedReferenceId}
          onClose={() => setSelectedReferenceId(null)}
        />
      )}
    </div>
  );
}

function RoleProtectedRoute({ currentUser, allowedRoles, children, onOpenAuth }) {
  const { t } = useLanguage();
  if (!currentUser) {
    return (
      <div className="role-access-state auth-required">
        <div className="role-access-card">
          <AlertCircle size={44} className="role-access-icon warning" />
          <h2>{t("Sign In Required")}</h2>
          <p>{t("Authentication is required to access this portal.")}</p>
          <div className="role-access-actions">
            <button
              type="button"
              className="primary-button"
              onClick={() => onOpenAuth('login')}
            >
              <LogIn size={15} /> {t("Sign In")}
            </button>
            <Link to="/" className="ghost-button">{t("Return to Field Vision")}</Link>
          </div>
        </div>
      </div>
    );
  }

  const role = currentUser.role || 'citizen';
  if (!allowedRoles.includes(role)) {
    return (
      <div className="role-access-state access-denied">
        <div className="role-access-card">
          <AlertCircle size={44} className="role-access-icon error" />
          <h2>{t("Access Denied")}</h2>
          <p className="access-denied-message">{t("Your account (")}<strong>{currentUser.email}</strong>{t(") has the") + " "}<strong>{role}</strong>{" " + t("role and is not authorized to access this portal.")}</p>
          <p className="access-denied-subtext">{t("Required role:") + " "}<strong>{allowedRoles.join(' or ')}</strong>.
          </p>
          <div className="role-access-actions">
            <Link to="/" className="primary-button">{t("Return to Field Vision")}</Link>
          </div>
        </div>
      </div>
    );
  }

  return children;
}

function AdminCaseDetailModal({ referenceId, onClose, onAssignmentChanged }) {
  const { t } = useLanguage();
  const [caseData, setCaseData] = useState(null);
  const [intelligence, setIntelligence] = useState(null);
  const [authorities, setAuthorities] = useState([]);
  const [selectedAuthorityId, setSelectedAuthorityId] = useState('');
  const [targetStatus, setTargetStatus] = useState('');
  const [statusReason, setStatusReason] = useState('');
  const [resolutionEvidence, setResolutionEvidence] = useState('');
  const [statusUpdating, setStatusUpdating] = useState(false);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [error, setError] = useState(null);
  const [actionMessage, setActionMessage] = useState(null);
  const [showInspectionModal, setShowInspectionModal] = useState(false);

  useEffect(() => {
    let isMounted = true;
    async function loadData() {
      setLoading(true);
      setError(null);
      try {
        const [cData, authList, caseIntelligence] = await Promise.all([
          fetchAdminCaseDetail(referenceId),
          fetchAuthorities().catch(() => []),
          fetchAdminCaseIntelligence(referenceId).catch(() => null),
        ]);
        if (!isMounted) return;
        setCaseData(cData);
        setIntelligence(caseIntelligence);
        setAuthorities(authList);
        if (cData.assignment?.assigned_to_user_id) {
          setSelectedAuthorityId(cData.assignment.assigned_to_user_id);
        } else if (authList.length > 0) {
          setSelectedAuthorityId(authList[0].user_id);
        }
      } catch (err) {
        if (!isMounted) return;
        setError(err instanceof AdminApiError ? err.message : 'Failed to load case details.');
      } finally {
        if (isMounted) setLoading(false);
      }
    }
    loadData();
    return () => { isMounted = false; };
  }, [referenceId]);

  async function handleAssign() {
    if (!selectedAuthorityId) {
      setError('Please select an authority account.');
      return;
    }
    const targetAuth = authorities.find((a) => a.user_id === selectedAuthorityId);
    const label = targetAuth ? targetAuth.email : selectedAuthorityId;
    if (!window.confirm(`Are you sure you want to assign case ${referenceId} to ${label}?`)) {
      return;
    }

    setActionLoading(true);
    setActionMessage(null);
    setError(null);
    try {
      const updated = await assignCase(referenceId, selectedAuthorityId);
      setCaseData(updated);
      setActionMessage(`Case successfully assigned to ${updated.assignment?.assigned_to_email || label}.`);
      if (onAssignmentChanged) onAssignmentChanged(updated);
    } catch (err) {
      setError(err instanceof AdminApiError ? err.message : 'Assignment operation failed.');
    } finally {
      setActionLoading(false);
    }
  }

  async function handleUnassign() {
    if (!window.confirm(`Are you sure you want to remove assignment from case ${referenceId}?`)) {
      return;
    }

    setActionLoading(true);
    setActionMessage(null);
    setError(null);
    try {
      const updated = await unassignCase(referenceId);
      setCaseData(updated);
      setActionMessage('Case successfully unassigned.');
      if (onAssignmentChanged) onAssignmentChanged(updated);
    } catch (err) {
      setError(err instanceof AdminApiError ? err.message : 'Unassign operation failed.');
    } finally {
      setActionLoading(false);
    }
  }

  async function handleStatusUpdate(e) {
    e?.preventDefault();
    if (!targetStatus) {
      setError('Please select a target status.');
      return;
    }
    if (targetStatus === 'closed' && !statusReason.trim()) {
      setError('A reason is required when closing a case.');
      return;
    }
    setStatusUpdating(true);
    setActionMessage(null);
    setError(null);
    try {
      const statusResult = await updateCaseStatus(
        referenceId,
        targetStatus,
        statusReason.trim(),
        resolutionEvidence.trim(),
      );
      const refreshedCase = await fetchAdminCaseDetail(referenceId);
      setCaseData(refreshedCase);
      setIntelligence(await fetchAdminCaseIntelligence(referenceId).catch(() => null));
      setActionMessage(`Case status successfully updated to "${statusResult.new_status}".`);
      setTargetStatus('');
      setStatusReason('');
      setResolutionEvidence('');
      if (onAssignmentChanged) onAssignmentChanged(updated);
    } catch (err) {
      setError(err instanceof AdminApiError ? err.message : 'Status update failed.');
    } finally {
      setStatusUpdating(false);
    }
  }

  const isAssigned = caseData?.assignment?.assignment_status === 'assigned' && Boolean(caseData?.assignment?.assigned_to_user_id);
  const allowedTransitions = caseData ? ({
    submitted_to_cvki: ['assigned', 'under_review', 'in_progress', 'closed'],
    under_review: ['assigned', 'in_progress', 'resolved', 'closed'],
    assigned: ['in_progress', 'submitted_to_cvki', 'closed'],
    in_progress: ['resolved', 'assigned', 'closed'],
    resolved: ['closed', 'in_progress'],
    closed: [],
    draft: ['submitted_to_cvki', 'closed'],
  }[caseData.status] || []) : [];

  return (
    <div className="modal-backdrop" onClick={onClose} role="dialog" aria-modal="true" aria-labelledby="admin-case-detail-title">
      <div className="modal-card admin-case-modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div className="admin-modal-title-group">
            <h3 id="admin-case-detail-title">{t("Case Operational Review")}</h3>
            <span className="reference-pill">{referenceId}</span>
          </div>
          <button className="icon-close-btn" type="button" onClick={onClose} aria-label={t("Close dialog")}>
            <X size={18} />
          </button>
        </div>

        {loading ? (
          <div className="modal-loading-state">
            <LoaderCircle size={24} className="spin-slow" />
            <span>{t("Loading operational case details...")}</span>
          </div>
        ) : error && !caseData ? (
          <div className="error-banner">
            <AlertCircle size={16} />
            <span>{t(error)}</span>
          </div>
        ) : caseData ? (
          <div className="admin-case-body">
            <LifecycleProgressBar currentStatus={caseData.status} />

            {error && (
              <div className="error-banner">
                <AlertCircle size={16} />
                <span>{t(error)}</span>
              </div>
            )}
            {actionMessage && (
              <div className="success-banner">
                <CheckCircle2 size={16} />
                <span>{actionMessage}</span>
              </div>
            )}

            {/* Status Workflow Section (M4.5) */}
            <div className="admin-section-box status-workflow-box">
              <div className="section-box-header">
                <div className="section-title-wrap">
                  <Clock size={18} />
                  <h4>{t("Status Workflow & Lifecycle Transition (M4.5)")}</h4>
                </div>
                <span className="status-chip font-bold">{t(caseData.status?.replaceAll("_", " "))}</span>
              </div>

              {caseData.status === 'closed' ? (
                <p className="text-muted" style={{ margin: '8px 0 0', fontSize: '12px' }}>{t("This case is closed (terminal state). Lifecycle is complete and immutable.")}</p>
              ) : allowedTransitions.length === 0 ? (
                <p className="text-muted" style={{ margin: '8px 0 0', fontSize: '12px' }}>{t("No transitions currently available for this status.")}</p>
              ) : (
                <form onSubmit={handleStatusUpdate} className="status-controls-row">
                  <select
                    className="status-select"
                    value={targetStatus}
                    onChange={(e) => setTargetStatus(e.target.value)}
                    disabled={statusUpdating}
                    required
                  >
                    <option value="">{t("Choose Next Status...")}</option>
                    {allowedTransitions.map((st) => (
                      <option key={st} value={st}>{t("Transition to:") + " "}{st.replaceAll('_', ' ').toUpperCase()}
                      </option>
                    ))}
                  </select>
                  <input
                    type="text"
                    className="status-reason-input"
                    placeholder={targetStatus === 'closed' ? 'Reason for closing (required)...' : 'Operational reason (optional)...'}
                    value={statusReason}
                    onChange={(e) => setStatusReason(e.target.value)}
                    disabled={statusUpdating}
                  />
                  {targetStatus === 'resolved' && (
                    <input
                      type="text"
                      className="status-reason-input"
                      placeholder={t("Optional staff resolution note (not repair verification)...")}
                      value={resolutionEvidence}
                      onChange={(e) => setResolutionEvidence(e.target.value)}
                      disabled={statusUpdating}
                      maxLength={500}
                      aria-label={t("Optional staff-authored resolution note")}
                    />
                  )}
                  <button
                    type="submit"
                    className="primary-button small-btn"
                    disabled={statusUpdating || !targetStatus || (targetStatus === 'closed' && !statusReason.trim())}
                  >
                    {statusUpdating ? <LoaderCircle size={14} className="spin-slow" /> : <CheckCircle2 size={14} />}{" " + t("Transition Status")}</button>
                </form>
              )}
            </div>

            {/* Assignment Section (M4.4) */}
            <div className="admin-section-box assignment-section-box">
              <div className="section-box-header">
                <div className="section-title-wrap">
                  <UserCheck size={18} />
                  <h4>{t("Case Assignment & Routing (M4.4)")}</h4>
                </div>
                <span className={`assignment-status-badge ${isAssigned ? 'assigned' : 'unassigned'}`}>
                  {isAssigned ? t("Assigned") : t("Unassigned")}
                </span>
              </div>

              {isAssigned ? (
                <div className="assignment-current-info">
                  <div className="info-grid-2">
                    <div>
                      <span className="info-label">{t("Assigned Authority:")}</span>
                      <strong className="info-value text-accent">{caseData.assignment.assigned_to_email || caseData.assignment.assigned_to_user_id}</strong>
                    </div>
                    <div>
                      <span className="info-label">{t("Assigned At:")}</span>
                      <span className="info-value">{formatDate(caseData.assignment.assigned_at)}</span>
                    </div>
                  </div>

                  <div className="reassign-controls">
                    <label htmlFor="reassign-authority-select" className="control-label">{t("Reassign to another Authority:")}</label>
                    <div className="inline-action-row">
                      <select
                        id="reassign-authority-select"
                        className="admin-select"
                        value={selectedAuthorityId}
                        onChange={(e) => setSelectedAuthorityId(e.target.value)}
                        disabled={actionLoading || authorities.length === 0}
                      >
                        {authorities.map((a) => (
                          <option key={a.user_id} value={a.user_id}>
                            {a.email} ({a.user_id})
                          </option>
                        ))}
                      </select>
                      <button
                        type="button"
                        className="primary-button small-btn"
                        onClick={handleAssign}
                        disabled={actionLoading || authorities.length === 0 || selectedAuthorityId === caseData.assignment.assigned_to_user_id}
                      >
                        {actionLoading ? <LoaderCircle size={14} className="spin-slow" /> : <RefreshCw size={14} />}{" " + t("Reassign")}</button>
                      <button
                        type="button"
                        className="ghost-button danger small-btn"
                        onClick={handleUnassign}
                        disabled={actionLoading}
                      >
                        {actionLoading ? <LoaderCircle size={14} className="spin-slow" /> : <UserX size={14} />}{" " + t("Unassign")}</button>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="assignment-assign-form">
                  <p className="section-hint">{t("This case is currently unassigned. Route to an operational authority team member:")}</p>
                  <div className="inline-action-row">
                    <select
                      id="assign-authority-select"
                      className="admin-select"
                      value={selectedAuthorityId}
                      onChange={(e) => setSelectedAuthorityId(e.target.value)}
                      disabled={actionLoading || authorities.length === 0}
                    >
                      {authorities.length === 0 && <option value="">{t("No authority accounts available")}</option>}
                      {authorities.map((a) => (
                        <option key={a.user_id} value={a.user_id}>
                          {a.email} ({a.user_id})
                        </option>
                      ))}
                    </select>
                    <button
                      type="button"
                      className="primary-button small-btn"
                      onClick={handleAssign}
                      disabled={actionLoading || authorities.length === 0 || !selectedAuthorityId}
                    >
                      {actionLoading ? <LoaderCircle size={14} className="spin-slow" /> : <UserCheck size={14} />}{" " + t("Assign Case")}</button>
                  </div>
                </div>
              )}
            </div>

            {/* Case Overview Grid */}
            <div className="admin-case-details-grid">
              {/* Left Column: Issue & Complaint */}
              <div className="details-col">
                <div className="admin-section-box">
                  <h4>{t("Civic Issue")}</h4>
                  <div className="detail-row">
                    <span className="detail-key">{t("Category:")}</span>
                    <strong className="detail-val">{t(formatClassName(caseData.issue.class_name))}</strong>
                  </div>
                  <div className="detail-row">
                    <span className="detail-key">{t("Label:")}</span>
                    <span className="detail-val">{caseData.issue.label}</span>
                  </div>
                  <div className="detail-row">
                    <span className="detail-key">{t("CV Confidence:")}</span>
                    <span className="detail-val">{caseData.issue.source === 'manual' ? t("Citizen-selected category") : `${(caseData.issue.confidence * 100).toFixed(1)}%`}</span>
                  </div>
                  <div className="detail-row">
                    <span className="detail-key">{t("Reported Severity:")}</span>
                    <span className="detail-val">{t(caseData.issue.severity)}</span>
                  </div>
                  <div className="detail-row">
                    <span className="detail-key">{t("Status:")}</span>
                    <span className="detail-val"><strong className="status-chip">{t(caseData.status?.replaceAll("_", " "))}</strong></span>
                  </div>
                </div>

                <div className="admin-section-box">
                  <h4>{t("Citizen Complaint")}</h4>
                  <p className="complaint-title-text">{caseData.complaint.title}</p>
                  {caseData.has_photo && <img className="civic-evidence-photo" src={getCasePhotoUrl(caseData.reference_id)} alt={t("Photo provided with the civic report")} />}
                  <p className="complaint-desc-text">{caseData.complaint.description}</p>
                  <div className="detail-row">
                    <span className="detail-key">{t("Language:")}</span>
                    <span className="detail-val">{caseData.complaint.language?.toUpperCase() || 'EN'}</span>
                  </div>
                </div>

                <div className="admin-section-box">
                  <h4>{t("Location & Authority")}</h4>
                  <p className="location-text">{formatLocationSummary(caseData.location)}</p>
                  <div className="detail-row">
                    <span className="detail-key">{t("Jurisdiction:")}</span>
                    <span className="detail-val">{caseData.authority?.authority_name || 'Unassigned Jurisdiction'}</span>
                  </div>
                  <div className="detail-row">
                    <span className="detail-key">{t("Department:")}</span>
                    <span className="detail-val">{caseData.authority?.department || 'Municipal Operations'}</span>
                  </div>
                </div>
              </div>

              {/* Right Column: AI Intelligence & Submission */}
              <div className="details-col">
                <div className="admin-section-box">
                  <h4>{t("Triage Priority (M3.8)")}</h4>
                  {caseData.priority_analysis ? (
                    <div>
                      <div className="priority-indicator-row">
                        <span className={`priority-badge priority-${caseData.priority_analysis.priority_level}`}>
                          {caseData.priority_analysis.priority_level}
                        </span>
                        <span className="priority-score-text">{t("Score:") + " "}<strong>{caseData.priority_analysis.priority_score.toFixed(1)}/100</strong> ({caseData.priority_analysis.risk_level})
                        </span>
                      </div>
                      {caseData.priority_analysis.reasons?.length > 0 && (
                        <ul className="reasons-list">
                          {caseData.priority_analysis.reasons.map((r, i) => (
                            <li key={i}>{r}</li>
                          ))}
                        </ul>
                      )}
                    </div>
                  ) : (
                    <p className="text-muted">{t("No priority analysis recorded.")}</p>
                  )}
                </div>

                <div className="admin-section-box">
                  <h4>{t("Duplicate Intelligence (M3.7)")}</h4>
                  {caseData.duplicate_analysis ? (
                    <div>
                      <div className="detail-row">
                        <span className="detail-key">{t("Classification:")}</span>
                        <span className="detail-val"><strong>{caseData.duplicate_analysis.classification}</strong></span>
                      </div>
                      <div className="detail-row">
                        <span className="detail-key">{t("Similarity:")}</span>
                        <span className="detail-val">{(caseData.duplicate_analysis.similarity_score * 100).toFixed(1)}%</span>
                      </div>
                      {caseData.duplicate_analysis.matched_reference_id && (
                        <div className="detail-row">
                          <span className="detail-key">{t("Matched Reference:")}</span>
                          <span className="detail-val font-mono">{caseData.duplicate_analysis.matched_reference_id}</span>
                        </div>
                      )}
                    </div>
                  ) : (
                    <p className="text-muted">{t("No duplicate evaluation stored.")}</p>
                  )}
                </div>

                <AuthorityDecisionPanel
                  referenceId={caseData.reference_id}
                  onOpenInspection={() => setShowInspectionModal(true)}
                />

                {showInspectionModal && (
                  <div className="fixed inset-0 bg-black/75 z-50 flex items-center justify-center p-4 overflow-y-auto">
                    <div className="w-full max-w-3xl my-8">
                      <FieldInspectionPanel
                        referenceId={caseData.reference_id}
                        onClose={() => setShowInspectionModal(false)}
                      />
                    </div>
                  </div>
                )}

                <GeospatialContextPanel
                  referenceId={caseData.reference_id}
                  initialLocation={caseData.location}
                  isStaff={true}
                />

                <EvidenceProvenancePanel
                  referenceId={caseData.reference_id}
                  isStaff={true}
                />

                <KnowledgeGraphPanel
                  referenceId={caseData.reference_id}
                  isStaff={true}
                />

                <div className="admin-section-box">
                  <h4>{t("Advanced Civic Intelligence (M5.2)")}</h4>
                  {intelligence ? (
                    <div className="case-intelligence-content">
                      <p><strong>{t("Recurrence:")}</strong> {intelligence.recurrence.recurrence_detected ? `${intelligence.recurrence.recurrence_count}${intelligence.recurrence.history_scan_complete ? '' : '+'} historical case(s)` : t("Not detected")}</p>
                      <p className="intelligence-explanation">{intelligence.recurrence.recurrence_explanation}</p>
                      {intelligence.recurrence.related_historical_case_ids?.length > 0 && (
                        <p><strong>{t("Related case references:")}</strong> {intelligence.recurrence.related_historical_case_ids.join(', ')}</p>
                      )}
                      <p><strong>{t("Local concentration:")}</strong> {intelligence.hotspot_detected ? `${intelligence.recent_location_case_count} reports in ${intelligence.hotspot_window_days} days; ${intelligence.recent_location_unresolved_count} open` : t("No hotspot indicated")}</p>
                      <p className="intelligence-explanation">{intelligence.hotspot_explanation}</p>
                      <p><strong>{t("Resolution evidence:")}</strong> {intelligence.resolution_evidence_state.replaceAll('_', ' ')}</p>
                      <p className="intelligence-explanation">{intelligence.resolution_evidence_explanation}</p>
                      {intelligence.recommendations?.length > 0 && (
                        <div>
                          <strong>{t("Recommendations for review")}</strong>
                          <ul className="reasons-list">
                            {intelligence.recommendations.map((item, index) => (
                              <li key={`${item.kind}-${index}`}>
                                {item.message}<small className="recommendation-basis">{t("Basis:") + " "}{item.basis}</small>
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                      {intelligence.limitations?.length > 0 && (
                        <div style={{ marginTop: '8px', borderTop: '1px solid var(--border-color, #e2e8f0)', paddingTop: '6px' }}>
                          {intelligence.limitations.map((lim, idx) => (
                            <p key={idx} className="text-muted" style={{ fontSize: '11px', margin: '2px 0' }}>{lim}</p>
                          ))}
                        </div>
                      )}
                    </div>
                  ) : (
                    <p className="text-muted">{t("Case intelligence is unavailable for this case.")}</p>
                  )}
                </div>

                <div className="admin-section-box">
                  <h4>{t("Government Dispatch (M3.10)")}</h4>
                  <div className="detail-row">
                    <span className="detail-key">{t("Dispatch Status:")}</span>
                    <span className="detail-val">{caseData.government_submission ? t("Prepared") : t("Not Prepared")}</span>
                  </div>
                  <div className="detail-row">
                    <span className="detail-key">{t("External Portal Status:")}</span>
                    <span className="detail-val">{caseData.external_submission_status || 'not_submitted'}</span>
                  </div>
                </div>

                <GovernmentIntegrationPanel
                  referenceId={caseData.reference_id}
                  isStaff={true}
                />
              </div>
            </div>
          </div>
        ) : null}
      </div>
    </div>
  );
}

function AdminMapView({ onInspectCase, fetchCases = fetchMapCases }) {
  const { t } = useLanguage();
  const [mapCases, setMapCases] = useState([]);
  const [totalMapped, setTotalMapped] = useState(0);
  const [unmappedCount, setUnmappedCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [priorityFilter, setPriorityFilter] = useState('');
  const [issueFilter, setIssueFilter] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [daysBack, setDaysBack] = useState('');

  const mapContainerRef = useRef(null);
  const mapObjRef = useRef(null);
  const markersLayerRef = useRef(null);

  useEffect(() => {
    let isMounted = true;
    setLoading(true);
    setError(null);

    let createdFrom = undefined;
    if (daysBack) {
      const d = new Date();
      d.setDate(d.getDate() - parseInt(daysBack, 10));
      createdFrom = d.toISOString();
    }

    fetchCases({
      priority: priorityFilter || undefined,
      issue: issueFilter || undefined,
      status: statusFilter || undefined,
      created_from: createdFrom,
      limit: 300,
    })
      .then((res) => {
        if (!isMounted) return;
        const items = res.mapped_cases || [];
        setMapCases(items);
        setTotalMapped(res.total_mapped ?? items.length);
        setUnmappedCount(res.unmapped_cases_count ?? 0);
        setLoading(false);
      })
      .catch((err) => {
        if (!isMounted) return;
        setMapCases([]);
        setTotalMapped(0);
        setUnmappedCount(0);
        setError(err?.message || 'Failed to fetch map data.');
        setLoading(false);
      });

    return () => { isMounted = false; };
  }, [fetchCases, priorityFilter, issueFilter, statusFilter, daysBack]);

  useEffect(() => {
    if (!mapContainerRef.current) return;
    if (!mapObjRef.current) {
      const map = L.map(mapContainerRef.current).setView([20.5937, 78.9629], 5);
      addOsmTiles(map);
      const markersLayer = L.layerGroup().addTo(map);
      mapObjRef.current = map;
      markersLayerRef.current = markersLayer;
    }

    return () => {
      if (mapObjRef.current) {
        mapObjRef.current.remove();
        mapObjRef.current = null;
        markersLayerRef.current = null;
      }
    };
  }, []);

  useEffect(() => {
    if (!mapObjRef.current || !markersLayerRef.current) return;
    const map = mapObjRef.current;
    const layer = markersLayerRef.current;
    layer.clearLayers();

    if (mapCases.length === 0) return;

    const priorityColors = {
      P1: '#dc2626',
      P2: '#ea580c',
      P3: '#d97706',
      P4: '#16a34a',
    };

    const latLngs = [];

    mapCases.forEach((c) => {
      const lat = c.latitude;
      const lon = c.longitude;
      if (!hasUsableMapCoordinates(c)) return;
      latLngs.push([lat, lon]);

      const pLevel = c.priority || 'P3';
      const color = priorityColors[pLevel] || '#164b3a';

      const circle = L.circleMarker([lat, lon], {
        radius: 9,
        fillColor: color,
        color: '#ffffff',
        weight: 2,
        opacity: 1,
        fillOpacity: 0.9,
      });

      const popupDiv = document.createElement('div');
      popupDiv.style.minWidth = '180px';
      const popupContent = document.createElement('div');
      popupContent.style.fontFamily = 'inherit';
      popupContent.style.fontSize = '12px';
      popupContent.style.lineHeight = '1.4';

      const reference = document.createElement('div');
      reference.textContent = c.reference_id || 'CVKI case';
      Object.assign(reference.style, {
        fontWeight: '800',
        fontFamily: 'monospace',
        color: '#0f172a',
        marginBottom: '2px',
      });
      popupContent.appendChild(reference);

      const issue = document.createElement('div');
      issue.textContent = c.issue_label || c.issue || 'Civic Issue';
      Object.assign(issue.style, {
        fontWeight: '700',
        color: '#1e293b',
        marginBottom: '4px',
      });
      popupContent.appendChild(issue);

      const address = document.createElement('div');
      address.textContent = [c.road, c.city].filter(Boolean).join(', ');
      Object.assign(address.style, {
        fontSize: '11px',
        color: '#64748b',
        marginBottom: '6px',
      });
      popupContent.appendChild(address);

      const badges = document.createElement('div');
      Object.assign(badges.style, { display: 'flex', gap: '6px', marginBottom: '8px' });
      const priorityBadge = document.createElement('span');
      priorityBadge.textContent = pLevel;
      Object.assign(priorityBadge.style, {
        background: color,
        color: '#fff',
        padding: '2px 6px',
        borderRadius: '4px',
        fontSize: '10px',
        fontWeight: '800',
      });
      const statusBadge = document.createElement('span');
      statusBadge.textContent = c.status || 'Unknown status';
      Object.assign(statusBadge.style, {
        background: '#e2e8f0',
        color: '#1e293b',
        padding: '2px 6px',
        borderRadius: '4px',
        fontSize: '10px',
        fontWeight: '600',
      });
      badges.append(priorityBadge, statusBadge);
      popupContent.appendChild(badges);

      const inspectButton = document.createElement('button');
      inspectButton.type = 'button';
      inspectButton.textContent = 'Inspect Case Details';
      Object.assign(inspectButton.style, {
        width: '100%',
        background: '#164b3a',
        color: '#ffffff',
        border: '0',
        padding: '5px 8px',
        borderRadius: '5px',
        fontSize: '11px',
        fontWeight: '700',
        cursor: 'pointer',
      });
      inspectButton.addEventListener('click', () => {
        if (onInspectCase) onInspectCase(c.reference_id);
      });
      popupContent.appendChild(inspectButton);
      popupDiv.appendChild(popupContent);

      circle.bindPopup(popupDiv);
      circle.addTo(layer);
    });

    if (latLngs.length > 0) {
      const bounds = L.latLngBounds(latLngs);
      map.fitBounds(bounds, { padding: [40, 40], maxZoom: 14 });
    }
  }, [mapCases, onInspectCase]);

  function handleResetFilters() {
    setPriorityFilter('');
    setIssueFilter('');
    setStatusFilter('');
    setDaysBack('');
  }

  return (
    <div className="map-view-container">
      <div className="map-controls-card">
        <div className="section-head-bar" style={{ margin: 0 }}>
          <div>
            <h3>{t("Civic Operations Spatial Map (M4.6)")}</h3>
            <p className="section-desc">{t("Real-time geospatial dispatch map plotting confirmed civic complaints with coordinate validation.")}</p>
          </div>
          <div className="map-stats-row">
            <span className="map-stat-badge">{t("Plotted:") + " "}<strong>{totalMapped}</strong></span>
            <span className="map-stat-badge" title={t("Cases missing GPS or coordinates outside valid bounding box")}>{t("Unmapped / No GPS:") + " "}<strong>{unmappedCount}</strong>
            </span>
          </div>
        </div>

        <div className="map-filter-row">
          <select
            className="admin-filter-select"
            value={priorityFilter}
            onChange={(e) => setPriorityFilter(e.target.value)}
          >
            <option value="">{t("All Priorities")}</option>
            <option value="P1">{t("P1 Critical")}</option>
            <option value="P2">{t("P2 High")}</option>
            <option value="P3">{t("P3 Medium")}</option>
            <option value="P4">{t("P4 Low")}</option>
          </select>

          <select
            className="admin-filter-select"
            value={issueFilter}
            onChange={(e) => setIssueFilter(e.target.value)}
          >
            <option value="">{t("All Issues")}</option>
            <option value="open_damaged_manhole">{t("Open Manhole")}</option>
            <option value="damaged_missing_road_sign">{t("Road Sign")}</option>
            <option value="road_waterlogging">{t("Waterlogging")}</option>
            <option value="garbage_overflow">{t("Garbage overflow / dumping")}</option>
            <option value="open_blocked_drain">{t("Open / blocked drains")}</option>
            <option value="other_civic_issue">{t("Other")}</option>
          </select>

          <select
            className="admin-filter-select"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
          >
            <option value="">{t("All Statuses")}</option>
            <option value="submitted_to_cvki">{t("Submitted")}</option>
            <option value="assigned">{t("Assigned")}</option>
            <option value="in_progress">{t("In Progress")}</option>
            <option value="resolved">{t("Resolved")}</option>
            <option value="closed">{t("Closed")}</option>
            <option value="under_review">{t("Under Review")}</option>
          </select>

          <select
            className="admin-filter-select"
            value={daysBack}
            onChange={(e) => setDaysBack(e.target.value)}
          >
            <option value="">{t("All Time")}</option>
            <option value="7">{t("Last 7 Days")}</option>
            <option value="30">{t("Last 30 Days")}</option>
            <option value="90">{t("Last 90 Days")}</option>
          </select>

          {(priorityFilter || issueFilter || statusFilter || daysBack) && (
            <button
              type="button"
              className="ghost-button small-btn"
              onClick={handleResetFilters}
            >{t("Reset Filters")}</button>
          )}

          {loading && <LoaderCircle size={16} className="spin-slow" />}
        </div>
      </div>

      {error && (
        <div className="error-banner">
          <AlertCircle size={16} />
          <span>{t(error)}</span>
        </div>
      )}

      <div className="map-leaflet-wrapper">
        <div ref={mapContainerRef} style={{ height: '100%', width: '100%' }} />
      </div>
      {!loading && !error && !mapCases.some(hasUsableMapCoordinates) && (
        <div className="cases-empty-state">
          <MapPin size={28} className="text-muted" />
          <h3>{t("No mappable cases found")}</h3>
          <p>{t("No cases with valid coordinates match the selected filters.")}</p>
        </div>
      )}
    </div>
  );
}

function AnalyticsBars({ title, items = [], displayPercentage = true }) {
  const { t } = useLanguage();
  return (
    <div className="chart-card">
      <h4>{title}</h4>
      {items.length ? (
        <div className="chart-bars-list">
          {items.map(({ key, label, count, percentage }) => (
            <div className="chart-bar-item" key={key}>
              <div className="chart-bar-header"><span>{label}</span><span>{count}{displayPercentage && ` (${percentage.toFixed(1)}%)`}</span></div>
              <div className="chart-bar-track" aria-hidden="true"><div className="chart-bar-fill" style={{ width: `${percentage}%` }} /></div>
            </div>
          ))}
        </div>
      ) : <p className="text-muted">{t("No reports in this view.")}</p>}
    </div>
  );
}

function AdminAnalyticsView() {
  const { t } = useLanguage();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [exporting, setExporting] = useState(false);

  useEffect(() => {
    let isMounted = true;
    fetchOperationalAnalytics()
      .then((res) => {
        if (!isMounted) return;
        setData(res);
        setLoading(false);
      })
      .catch((err) => {
        if (!isMounted) return;
        setError(err instanceof AdminApiError ? err.message : 'Failed to fetch operational analytics.');
        setLoading(false);
      });
    return () => { isMounted = false; };
  }, []);

  async function handleExportCsv() {
    setExporting(true);
    try {
      await downloadAnalyticsCsv();
    } catch {
      alert('Failed to download CSV report.');
    } finally {
      setExporting(false);
    }
  }

  if (loading) {
    return (
      <div className="summary-loading-placeholder">
        <LoaderCircle size={28} className="spin-slow" />
        <span>{t("Aggregating analytics across MongoDB collections...")}</span>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="error-banner">
        <AlertCircle size={16} />
        <span>{error || 'Unable to load operational analytics.'}</span>
      </div>
    );
  }

  const summary = data.summary;
  const trendMax = Math.max(1, ...data.time_series.map((point) => point.count));

  return (
    <div className="analytics-view-container">
      <div className="analytics-header-actions">
        <div>
          <h3>{t("Report analytics")}</h3>
          <p className="section-desc">{t("Counts are calculated from saved CVKI cases.")}</p>
        </div>
        <button
          type="button"
          className="primary-button small-btn"
          onClick={handleExportCsv}
          disabled={exporting}
        >
          {exporting ? <LoaderCircle size={14} className="spin-slow" /> : <Download size={14} />}{" " + t("Export Clean CSV")}</button>
      </div>

      <div className="stats-kpi-grid">
        {[
          ['Total reports', summary.total_cases],
          ['Open reports', summary.open_cases],
          ['Resolved reports', summary.resolved_cases],
          ['Resolution rate', data.resolution_metrics.resolution_rate_pct.toFixed(1) + '%'],
        ].map(([label, value]) => (
          <div className="kpi-card" key={label}><span className="kpi-label">{label}</span><span className="kpi-value">{value}</span></div>
        ))}
      </div>

      <div className="analytics-charts-grid">
        <AnalyticsBars title={t("Reports by category")} items={data.issue_distribution} />
        <AnalyticsBars title={t("Report severity")} items={data.severity_distribution} />
        <AnalyticsBars title={t("Priority distribution")} items={data.priority_distribution} />
        <AnalyticsBars title={t("Case status")} items={data.status_distribution} />
        <AnalyticsBars title={t("Reports by city")} items={data.city_distribution} />
        <AnalyticsBars title={t("Duplicate review")} items={data.duplicate_distribution} />
        <AnalyticsBars title={t("Report trend")} items={data.time_series.slice(-14).map((point) => ({
          key: point.date, label: point.date, count: point.count, percentage: point.count / trendMax * 100,
        }))} displayPercentage={false} />
      </div>

      {(
        <div className="chart-card">
          <h4>{t("Recent Road/City Concentrations ·") + " "}{data.hotspots?.[0]?.time_window_days || 30}{" " + t("days")}</h4>
          {data.hotspots?.length > 0 ? (
            <table className="hotspot-table">
              <thead>
                <tr>
                  <th>{t("Road / Corridor")}</th>
                  <th>{t("City")}</th>
                  <th>{t("Reports")}</th>
                  <th>{t("Leading category")}</th>
                  <th>{t("Open")}</th>
                  <th>{t("Interpretation")}</th>
                </tr>
              </thead>
              <tbody>
                {data.hotspots.slice(0, 8).map((hotspot) => (
                  <tr key={`${hotspot.road}-${hotspot.city || ''}`}>
                    <td>{hotspot.road}</td>
                    <td>{hotspot.city || 'City unavailable'}</td>
                    <td><strong>{hotspot.count}</strong></td>
                    <td>{t(formatClassName(hotspot.dominant_issue_category))}</td>
                    <td>{hotspot.unresolved_count}</td>
                    <td>{hotspot.explanation}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p className="text-muted">{t("No road/city group met the minimum recent-report threshold. Sparse reports are not labeled as hotspots.")}</p>
          )}
        </div>
      )}
    </div>
  );
}

function AdminAuditView() {
  const { t } = useLanguage();
  const [overview, setOverview] = useState(null);
  const [logs, setLogs] = useState([]);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalLogs, setTotalLogs] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [actionFilter, setActionFilter] = useState('');
  const [resultFilter, setResultFilter] = useState('');
  const [selectedLog, setSelectedLog] = useState(null);

  useEffect(() => {
    let isMounted = true;
    fetchSecurityOverview()
      .then((res) => {
        if (isMounted) setOverview(res);
      })
      .catch(() => {});
    return () => { isMounted = false; };
  }, []);

  useEffect(() => {
    let isMounted = true;
    setLoading(true);
    setError(null);

    fetchAuditLogs({
      action: actionFilter || undefined,
      result: resultFilter || undefined,
      page,
      page_size: 15,
    })
      .then((res) => {
        if (!isMounted) return;
        setLogs(res.items || []);
        setTotalLogs(res.total || 0);
        setPage(res.page || 1);
        setTotalPages(res.total_pages || 1);
        setLoading(false);
      })
      .catch((err) => {
        if (!isMounted) return;
        setError(err instanceof AdminApiError ? err.message : 'Failed to fetch audit trail.');
        setLoading(false);
      });

    return () => { isMounted = false; };
  }, [actionFilter, resultFilter, page]);

  function handleReset() {
    setActionFilter('');
    setResultFilter('');
    setPage(1);
  }

  return (
    <div className="audit-view-container">
      <div className="section-head-bar" style={{ margin: 0 }}>
        <div>
          <h3>{t("Audit Trail & Security Monitoring (M4.8)")}</h3>
          <p className="section-desc">{t("Tamper-evident system activity log with recursive credential redaction.")}</p>
        </div>
        <span className="cases-total-counter">{t("Total Logged Events:") + " "}<strong>{totalLogs}</strong>
        </span>
      </div>

      {overview && (
        <div className="audit-kpi-grid">
          <div className="audit-kpi-card">
            <span className="audit-kpi-title">{t("Total Audit Events")}</span>
            <span className="audit-kpi-num">{overview.total_events}</span>
          </div>
          <div className={`audit-kpi-card ${overview.failed_events > 0 ? 'alert-card' : ''}`}>
            <span className="audit-kpi-title">{t("Failed Actions")}</span>
            <span className={`audit-kpi-num ${overview.failed_events > 0 ? 'danger' : ''}`}>
              {overview.failed_events}
            </span>
          </div>
          <div className={`audit-kpi-card ${overview.access_denied_events > 0 ? 'alert-card' : ''}`}>
            <span className="audit-kpi-title">{t("Access Denied (403)")}</span>
            <span className={`audit-kpi-num ${overview.access_denied_events > 0 ? 'danger' : ''}`}>
              {overview.access_denied_events}
            </span>
          </div>
          <div className="audit-kpi-card">
            <span className="audit-kpi-title">{t("Auth Logins")}</span>
            <span className="audit-kpi-num">{overview.login_events}</span>
          </div>
        </div>
      )}

      <div className="admin-filters-card" style={{ padding: '12px 16px' }}>
        <div className="filter-dropdowns-row">
          <div className="filter-item">
            <label htmlFor="audit-action-filter">{t("Action:")}</label>
            <select
              id="audit-action-filter"
              className="admin-filter-select"
              value={actionFilter}
              onChange={(e) => { setActionFilter(e.target.value); setPage(1); }}
            >
              <option value="">{t("All Actions")}</option>
              <option value="login">{t("Login")}</option>
              <option value="access_denied">{t("Access Denied")}</option>
              <option value="case_status_change">{t("Case Status Change")}</option>
              <option value="case_assigned">{t("Case Assigned")}</option>
              <option value="case_unassigned">{t("Case Unassigned")}</option>
              <option value="submission_prepared">{t("Submission Prepared")}</option>
            </select>
          </div>

          <div className="filter-item">
            <label htmlFor="audit-result-filter">{t("Result:")}</label>
            <select
              id="audit-result-filter"
              className="admin-filter-select"
              value={resultFilter}
              onChange={(e) => { setResultFilter(e.target.value); setPage(1); }}
            >
              <option value="">{t("All Results")}</option>
              <option value="success">{t("Success")}</option>
              <option value="failure">{t("Failure")}</option>
              <option value="denied">{t("Denied")}</option>
            </select>
          </div>

          {(actionFilter || resultFilter) && (
            <button
              type="button"
              className="ghost-button small-btn reset-filters-btn"
              onClick={handleReset}
            >{t("Reset Filters")}</button>
          )}
        </div>
      </div>

      {error && (
        <div className="error-banner">
          <AlertCircle size={16} />
          <span>{t(error)}</span>
        </div>
      )}

      {loading ? (
        <div className="cases-loading-state">
          <LoaderCircle size={28} className="spin-slow" />
          <span>{t("Loading audit log entries...")}</span>
        </div>
      ) : logs.length === 0 ? (
        <div className="cases-empty-state">
          <ShieldAlert size={32} className="text-muted" />
          <h3>{t("No Audit Records Found")}</h3>
          <p>{t("No logged security actions matched the selected filters.")}</p>
        </div>
      ) : (
        <div className="cases-table-wrap">
          <table className="admin-cases-table">
            <thead>
              <tr>
                <th>{t("Timestamp")}</th>
                <th>{t("Actor")}</th>
                <th>{t("Action")}</th>
                <th>{t("Result")}</th>
                <th>{t("Resource Reference")}</th>
                <th>{t("IP Address")}</th>
                <th>{t("Request ID")}</th>
                <th>{t("Metadata")}</th>
              </tr>
            </thead>
            <tbody>
              {logs.map((item) => (
                <tr key={item.event_id}>
                  <td className="font-mono text-bold" style={{ fontSize: '11px' }}>
                    {new Date(item.timestamp).toLocaleString('en-GB', {
                      day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit', second: '2-digit'
                    })}
                  </td>
                  <td>
                    <div style={{ fontSize: '12px', fontWeight: 600 }}>{item.actor_email || item.actor_user_id || 'System'}</div>
                    <span className="role-tag" style={{ fontSize: '9px', padding: '1px 5px' }}>{item.actor_role}</span>
                  </td>
                  <td>
                    <span className="issue-label-text" style={{ fontSize: '12px' }}>
                      {item.action}
                    </span>
                  </td>
                  <td>
                    <span className={`result-pill ${item.result}`}>
                      {item.result}
                    </span>
                  </td>
                  <td className="font-mono" style={{ fontSize: '11px' }}>
                    {item.resource_reference_id || '—'}
                  </td>
                  <td style={{ fontSize: '11px', color: '#64748b' }}>
                    {item.ip_address || '—'}
                  </td>
                  <td className="font-mono" style={{ fontSize: '10px' }}>
                    {item.request_id || '—'}
                  </td>
                  <td>
                    <button
                      type="button"
                      className="table-action-btn"
                      onClick={() => setSelectedLog(selectedLog?.event_id === item.event_id ? null : item)}
                    >
                      {selectedLog?.event_id === item.event_id ? t("Hide") : t("Inspect")}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          {selectedLog && (
            <div style={{ marginTop: '14px', background: '#f8fafc', border: '1px solid #cbd5e1', borderRadius: '8px', padding: '14px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                <strong style={{ fontSize: '13px' }}>{t("Redacted Audit Metadata (")}{selectedLog.event_id}):</strong>
                <button
                  type="button"
                  className="icon-close-btn"
                  onClick={() => setSelectedLog(null)}
                  aria-label={t("Close metadata")}
                >
                  <X size={14} />
                </button>
              </div>
              <p><strong>{t("Request ID:")}</strong> {selectedLog.request_id || '—'}</p>
              <p><strong>{t("User-Agent:")}</strong> {selectedLog.user_agent || '—'}</p>
              <pre className="metadata-code-block">
                {JSON.stringify(selectedLog.metadata || {}, null, 2)}
              </pre>
            </div>
          )}

          {totalPages > 1 && (
            <div className="pagination-bar">
              <span className="pagination-page-indicator">{t("Page") + " "}<strong>{page}</strong>{" " + t("of") + " "}<strong>{totalPages}</strong>
              </span>
              <div className="pagination-buttons">
                <button
                  type="button"
                  className="icon-button"
                  onClick={() => setPage((p) => Math.max(1, p - 1))}
                  disabled={page <= 1 || loading}
                >
                  <ChevronLeft size={16} />
                </button>
                <button
                  type="button"
                  className="icon-button"
                  onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                  disabled={page >= totalPages || loading}
                >
                  <ChevronRight size={16} />
                </button>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

function AdminDashboardView({ currentUser }) {
  const { t } = useLanguage();
  const [activeTab, setActiveTab] = useState('overview');
  const [summary, setSummary] = useState(null);
  const [loadingSummary, setLoadingSummary] = useState(true);
  const [summaryError, setSummaryError] = useState(null);

  const [cases, setCases] = useState([]);
  const [totalCases, setTotalCases] = useState(0);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [loadingCases, setLoadingCases] = useState(true);
  const [casesError, setCasesError] = useState(null);

  const [search, setSearch] = useState('');
  const [priorityFilter, setPriorityFilter] = useState('');
  const [issueFilter, setIssueFilter] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [assignmentFilter, setAssignmentFilter] = useState('');
  const [sortBy, setSortBy] = useState('newest');

  const [refreshTrigger, setRefreshTrigger] = useState(0);

  const [selectedCaseRef, setSelectedCaseRef] = useState(null);

  useEffect(() => {
    let isMounted = true;
    fetchDashboardSummary()
      .then((data) => {
        if (isMounted) {
          setSummary(data);
          setLoadingSummary(false);
        }
      })
      .catch((err) => {
        if (isMounted) {
          setSummaryError(err instanceof AdminApiError ? err.message : 'Failed to load summary statistics.');
          setLoadingSummary(false);
        }
      });

    return () => {
      isMounted = false;
    };
  }, [refreshTrigger]);

  useEffect(() => {
    let isMounted = true;
    fetchAdminCases({
      search: search.trim() || undefined,
      priority: priorityFilter || undefined,
      issue: issueFilter || undefined,
      status: statusFilter || undefined,
      assignment: assignmentFilter || undefined,
      sort_by: sortBy,
      page,
      page_size: 15,
    })
      .then((res) => {
        if (isMounted) {
          setCases(res.items);
          setTotalCases(res.total);
          setPage(res.page);
          setTotalPages(res.total_pages);
          setLoadingCases(false);
        }
      })
      .catch((err) => {
        if (isMounted) {
          setCasesError(err instanceof AdminApiError ? err.message : 'Failed to load cases list.');
          setLoadingCases(false);
        }
      });

    return () => {
      isMounted = false;
    };
  }, [search, priorityFilter, issueFilter, statusFilter, assignmentFilter, sortBy, page, refreshTrigger]);

  function handleSearchSubmit(e) {
    e.preventDefault();
    setLoadingCases(true);
    setPage(1);
    setRefreshTrigger((c) => c + 1);
  }

  function handleResetFilters() {
    setSearch('');
    setPriorityFilter('');
    setIssueFilter('');
    setStatusFilter('');
    setAssignmentFilter('');
    setSortBy('newest');
    setPage(1);
    setLoadingCases(true);
    setRefreshTrigger((c) => c + 1);
  }

  function handleFilterChange(setter, val) {
    setter(val);
    setPage(1);
    setLoadingCases(true);
  }

  function handlePageChange(newPage) {
    setPage(newPage);
    setLoadingCases(true);
  }

  function handleAssignmentChanged() {
    setLoadingSummary(true);
    setLoadingCases(true);
    setRefreshTrigger((c) => c + 1);
  }

  return (
    <div className="admin-dashboard-container">
      {/* Top Banner */}
      <div className="admin-banner-card">
        <div className="admin-banner-left">
          <div className="portal-badge admin-badge">
            <Shield size={14} />{" " + t("Admin Command Center (M4.2 - M4.8)")}</div>
          <h1>{t("Operational Administration & Case Routing")}</h1>
          <p className="admin-banner-desc">{t("Signed in as") + " "}<strong>{currentUser?.email}</strong>{" " + t("· Role:") + " "}<span className="role-tag admin">{t("admin")}</span>
          </p>
        </div>
        <div className="admin-banner-actions">
          <button
            type="button"
            className="ghost-button small-btn"
            onClick={() => {
              setLoadingSummary(true);
              setLoadingCases(true);
              setRefreshTrigger((c) => c + 1);
            }}
            disabled={loadingSummary || loadingCases}
            title={t("Refresh dashboard data")}
          >
            <RefreshCw size={14} className={loadingSummary || loadingCases ? 'spin-slow' : ''} />{" " + t("Refresh")}</button>
        </div>
      </div>

      {/* Navigation Tabs (M4.2 - M4.8) */}
      <div className="admin-nav-tabs">
        <button
          type="button"
          className={`admin-tab-btn ${activeTab === 'overview' ? 'active' : ''}`}
          onClick={() => setActiveTab('overview')}
        >
          <BarChart3 size={15} />{" " + t("Overview & Cases")}</button>
        <button
          type="button"
          className={`admin-tab-btn ${activeTab === 'map' ? 'active' : ''}`}
          onClick={() => setActiveTab('map')}
        >
          <MapPin size={15} />{" " + t("Operations Map (M4.6)")}</button>
        <button
          type="button"
          className={`admin-tab-btn ${activeTab === 'analytics' ? 'active' : ''}`}
          onClick={() => setActiveTab('analytics')}
        >
          <Layers size={15} />{" " + t("Operational Analytics (M4.7)")}</button>
        <button
          type="button"
          className={`admin-tab-btn ${activeTab === 'audit' ? 'active' : ''}`}
          onClick={() => setActiveTab('audit')}
        >
          <ShieldAlert size={15} />{" " + t("Audit & Security (M4.8)")}</button>
      </div>

      {activeTab === 'overview' && (
        <>
          {/* Summary KPI Cards */}
      {summaryError ? (
        <div className="error-banner">
          <AlertCircle size={16} />
          <span>{t(summaryError)}</span>
        </div>
      ) : loadingSummary ? (
        <div className="summary-loading-placeholder">
          <LoaderCircle size={24} className="spin-slow" />
          <span>{t("Aggregating operational statistics from MongoDB...")}</span>
        </div>
      ) : summary ? (
        <>
          <div className="stats-kpi-grid">
            <div className="kpi-card">
              <span className="kpi-label">{t("Total Cases")}</span>
              <span className="kpi-value">{summary.total_cases}</span>
              <span className="kpi-subtext">{t("All submitted civic reports")}</span>
            </div>
            <div className="kpi-card kpi-open">
              <span className="kpi-label">{t("Open Cases")}</span>
              <span className="kpi-value text-amber">{summary.open_cases}</span>
              <span className="kpi-subtext">{t("Active triage / under review")}</span>
            </div>
            <div className="kpi-card kpi-resolved">
              <span className="kpi-label">{t("Resolved Cases")}</span>
              <span className="kpi-value text-emerald">{summary.resolved_cases}</span>
              <span className="kpi-subtext">{t("Closed / completed")}</span>
            </div>
            <div className="kpi-card kpi-unassigned">
              <span className="kpi-label">{t("Unassigned Cases")}</span>
              <span className="kpi-value text-rose">{summary.unassigned_cases}</span>
              <span className="kpi-subtext">{t("Awaiting authority routing")}</span>
            </div>
          </div>

          {/* Breakdown Distributions */}
          <div className="distribution-cards-grid">
            {/* Priority Overview */}
            <div className="admin-breakdown-card">
              <h3>{t("Priority Overview (M3.8 Triage)")}</h3>
              <div className="pill-metric-grid">
                <div className="metric-pill p1">
                  <span className="pill-name">{t("P1 Critical")}</span>
                  <span className="pill-count">{summary.priority_counts?.P1 || 0}</span>
                </div>
                <div className="metric-pill p2">
                  <span className="pill-name">{t("P2 High")}</span>
                  <span className="pill-count">{summary.priority_counts?.P2 || 0}</span>
                </div>
                <div className="metric-pill p3">
                  <span className="pill-name">{t("P3 Medium")}</span>
                  <span className="pill-count">{summary.priority_counts?.P3 || 0}</span>
                </div>
                <div className="metric-pill p4">
                  <span className="pill-name">{t("P4 Low")}</span>
                  <span className="pill-count">{summary.priority_counts?.P4 || 0}</span>
                </div>
              </div>
            </div>

            {/* Issue Distribution */}
            <div className="admin-breakdown-card">
              <h3>{t("Reports by category")}</h3>
              <div className="pill-metric-grid">
                <div className="metric-pill issue">
                  <span className="pill-name">{t("Manholes")}</span>
                  <span className="pill-count">{summary.issue_counts?.open_damaged_manhole || 0}</span>
                </div>
                <div className="metric-pill issue">
                  <span className="pill-name">{t("Road Signs")}</span>
                  <span className="pill-count">{summary.issue_counts?.damaged_missing_road_sign || 0}</span>
                </div>
                <div className="metric-pill issue">
                  <span className="pill-name">{t("Waterlogging")}</span>
                  <span className="pill-count">{summary.issue_counts?.road_waterlogging || 0}</span>
                </div>
                {issueCategories.slice(3).map(({ id, name }) => <div key={id} className="metric-pill issue"><span className="pill-name">{name}</span><span className="pill-count">{summary.issue_counts?.[id] || 0}</span></div>)}
                <div className="metric-pill issue">
                  <span className="pill-name">{t("Other Civic")}</span>
                  <span className="pill-count">{summary.issue_counts?.other_civic_issue || 0}</span>
                </div>
              </div>
            </div>

            {/* Case Status Overview */}
            <div className="admin-breakdown-card">
              <h3>{t("Status Overview")}</h3>
              <div className="pill-metric-grid">
                <div className="metric-pill status">
                  <span className="pill-name">{t("Submitted")}</span>
                  <span className="pill-count">{summary.status_counts?.submitted_to_cvki || 0}</span>
                </div>
                <div className="metric-pill status">
                  <span className="pill-name">{t("Under Review")}</span>
                  <span className="pill-count">{summary.status_counts?.under_review || 0}</span>
                </div>
                <div className="metric-pill status">
                  <span className="pill-name">{t("Resolved")}</span>
                  <span className="pill-count">{summary.status_counts?.resolved || 0}</span>
                </div>
                <div className="metric-pill status">
                  <span className="pill-name">{t("Duplicates")}</span>
                  <span className="pill-count">{(summary.duplicate_counts?.duplicate || 0) + (summary.duplicate_counts?.possible_duplicate || 0)}</span>
                </div>
              </div>
            </div>
          </div>
        </>
      ) : null}

      {/* Case Management Section (M4.3) */}
      <div className="case-management-section">
        <div className="section-head-bar">
          <div>
            <h2>{t("Case Management & Assignment (M4.3 - M4.4)")}</h2>
            <p className="section-desc">{t("Search, inspect, filter, and assign cases across the platform.")}</p>
          </div>
          <span className="cases-total-counter">{t("Total Matching Cases:") + " "}<strong>{totalCases}</strong>
          </span>
        </div>

        {/* Filter & Search Bar */}
        <div className="admin-filters-card">
          <form onSubmit={handleSearchSubmit} className="search-form-row">
            <div className="search-input-wrap">
              <Search size={16} className="search-icon" />
              <input
                type="text"
                className="admin-search-input"
                placeholder={t("Search reference ID, title, road, city...")}
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
              {search && (
                <button
                  type="button"
                  className="clear-search-btn"
                  onClick={() => { setSearch(''); }}
                  aria-label={t("Clear search")}
                >
                  <X size={14} />
                </button>
              )}
            </div>
            <button type="submit" className="primary-button small-btn">{t("Search")}</button>
          </form>

          <div className="filter-dropdowns-row">
            <div className="filter-item">
              <label htmlFor="filter-priority">{t("Priority:")}</label>
              <select
                id="filter-priority"
                className="admin-filter-select"
                value={priorityFilter}
                onChange={(e) => handleFilterChange(setPriorityFilter, e.target.value)}
              >
                <option value="">{t("All Priorities")}</option>
                <option value="P1">{t("P1 Critical")}</option>
                <option value="P2">{t("P2 High")}</option>
                <option value="P3">{t("P3 Medium")}</option>
                <option value="P4">{t("P4 Low")}</option>
              </select>
            </div>

            <div className="filter-item">
              <label htmlFor="filter-issue">{t("Issue:")}</label>
              <select
                id="filter-issue"
                className="admin-filter-select"
                value={issueFilter}
                onChange={(e) => handleFilterChange(setIssueFilter, e.target.value)}
              >
                <option value="">{t("All Issues")}</option>
                <option value="open_damaged_manhole">{t("Open Manhole")}</option>
                <option value="damaged_missing_road_sign">{t("Road Sign")}</option>
                <option value="road_waterlogging">{t("Waterlogging")}</option>
                <option value="garbage_overflow">{t("Garbage overflow / dumping")}</option>
                <option value="open_blocked_drain">{t("Open / blocked drains")}</option>
                <option value="other_civic_issue">{t("Other")}</option>
              </select>
            </div>

            <div className="filter-item">
              <label htmlFor="filter-status">{t("Status:")}</label>
              <select
                id="filter-status"
                className="admin-filter-select"
                value={statusFilter}
                onChange={(e) => handleFilterChange(setStatusFilter, e.target.value)}
              >
                <option value="">{t("All Statuses")}</option>
                <option value="submitted_to_cvki">{t("Submitted")}</option>
                <option value="under_review">{t("Under Review")}</option>
                <option value="resolved">{t("Resolved")}</option>
                <option value="closed">{t("Closed")}</option>
              </select>
            </div>

            <div className="filter-item">
              <label htmlFor="filter-assignment">{t("Assignment:")}</label>
              <select
                id="filter-assignment"
                className="admin-filter-select"
                value={assignmentFilter}
                onChange={(e) => handleFilterChange(setAssignmentFilter, e.target.value)}
              >
                <option value="">{t("All Assignments")}</option>
                <option value="assigned">{t("Assigned")}</option>
                <option value="unassigned">{t("Unassigned")}</option>
              </select>
            </div>

            <div className="filter-item">
              <label htmlFor="filter-sort">{t("Sort:")}</label>
              <select
                id="filter-sort"
                className="admin-filter-select"
                value={sortBy}
                onChange={(e) => handleFilterChange(setSortBy, e.target.value)}
              >
                <option value="newest">{t("Newest First")}</option>
                <option value="oldest">{t("Oldest First")}</option>
                <option value="highest_priority">{t("Highest Priority")}</option>
              </select>
            </div>

            {(search || priorityFilter || issueFilter || statusFilter || assignmentFilter || sortBy !== 'newest') && (
              <button
                type="button"
                className="ghost-button small-btn reset-filters-btn"
                onClick={handleResetFilters}
              >{t("Reset Filters")}</button>
            )}
          </div>
        </div>

        {/* Cases Table */}
        {casesError ? (
          <div className="error-banner">
            <AlertCircle size={16} />
            <span>{t(casesError)}</span>
          </div>
        ) : loadingCases ? (
          <div className="cases-loading-state">
            <LoaderCircle size={28} className="spin-slow" />
            <span>{t("Loading cases...")}</span>
          </div>
        ) : cases.length === 0 ? (
          <div className="cases-empty-state">
            <AlertCircle size={32} className="text-muted" />
            <h3>{t("No Complaint Cases Found")}</h3>
            <p>{t("No operational cases matched the specified criteria or no cases exist in the database yet.")}</p>
            {(search || priorityFilter || issueFilter || statusFilter || assignmentFilter) && (
              <button
                type="button"
                className="ghost-button small-btn"
                onClick={handleResetFilters}
              >{t("Clear all filters")}</button>
            )}
          </div>
        ) : (
          <div className="cases-table-wrap">
            <table className="admin-cases-table">
              <thead>
                <tr>
                  <th>{t("Reference")}</th>
                  <th>{t("Date")}</th>
                  <th>{t("Issue")}</th>
                  <th>{t("Location")}</th>
                  <th>{t("Priority")}</th>
                  <th>{t("Assignment (M4.4)")}</th>
                  <th>{t("Status")}</th>
                  <th>{t("Actions")}</th>
                </tr>
              </thead>
              <tbody>
                {cases.map((c) => {
                  const isAssigned = c.assignment?.assignment_status === 'assigned' && Boolean(c.assignment?.assigned_to_user_id);
                  const pLevel = c.priority_analysis?.priority_level || '—';
                  return (
                    <tr key={c.reference_id} onClick={() => setSelectedCaseRef(c.reference_id)} className="clickable-row">
                      <td className="font-mono text-bold">{c.reference_id}</td>
                      <td>{formatDate(c.created_at)}</td>
                      <td>
                        <div className="table-issue-cell">
                          <span className="issue-label-text">{c.issue.label}</span>
                          <span className="complaint-title-preview">{c.complaint.title}</span>
                        </div>
                      </td>
                      <td className="table-loc-cell">{formatLocationSummary(c.location)}</td>
                      <td>
                        <span className={`priority-tag priority-${pLevel}`}>
                          {pLevel}
                        </span>
                      </td>
                      <td>
                        <span className={`assignment-pill ${isAssigned ? 'assigned' : 'unassigned'}`}>
                          {isAssigned ? (c.assignment?.assigned_to_email || 'Assigned') : t("Unassigned")}
                        </span>
                      </td>
                      <td>
                        <span className="table-status-tag">{t(c.status.replaceAll("_", " "))}</span>
                      </td>
                      <td>
                        <button
                          type="button"
                          className="table-action-btn primary"
                          onClick={(e) => {
                            e.stopPropagation();
                            setSelectedCaseRef(c.reference_id);
                          }}
                        >{t("Inspect")}</button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>

            {/* Pagination Controls */}
            {totalPages > 1 && (
              <div className="pagination-bar">
                <span className="pagination-page-indicator">{t("Page") + " "}<strong>{page}</strong>{" " + t("of") + " "}<strong>{totalPages}</strong> ({totalCases}{" " + t("total)")}</span>
                <div className="pagination-buttons">
                  <button
                    type="button"
                    className="icon-button"
                    onClick={() => handlePageChange(page - 1)}
                    disabled={page <= 1 || loadingCases}
                  >
                    <ChevronLeft size={16} />
                  </button>
                  <button
                    type="button"
                    className="icon-button"
                    onClick={() => handlePageChange(page + 1)}
                    disabled={page >= totalPages || loadingCases}
                  >
                    <ChevronRight size={16} />
                  </button>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
      </>
      )}

      {activeTab === 'map' && (
        <AdminMapView onInspectCase={(ref) => setSelectedCaseRef(ref)} />
      )}

      {activeTab === 'analytics' && (
        <AdminAnalyticsView />
      )}

      {activeTab === 'audit' && (
        <AdminAuditView />
      )}

      {/* Case Detail & Assignment Modal */}
      {selectedCaseRef && (
        <AdminCaseDetailModal
          referenceId={selectedCaseRef}
          onClose={() => setSelectedCaseRef(null)}
          onAssignmentChanged={handleAssignmentChanged}
        />
      )}
    </div>
  );
}

function AuthorityCaseSummaryModal({ caseData, onClose }) {
  const { t } = useLanguage();
  const [intelligenceState, setIntelligenceState] = useState(null);
  const referenceId = caseData?.reference_id;

  useEffect(() => {
    let isMounted = true;
    if (!referenceId) return () => { isMounted = false; };
    fetchAuthorityCaseIntelligence(referenceId)
      .then((result) => { if (isMounted) setIntelligenceState({ referenceId, result }); })
      .catch(() => { if (isMounted) setIntelligenceState({ referenceId, result: null }); });
    return () => { isMounted = false; };
  }, [referenceId]);
  const intelligenceLoading = Boolean(referenceId && intelligenceState?.referenceId !== referenceId);
  const intelligence = intelligenceState?.referenceId === referenceId ? intelligenceState.result : null;

  return (
    <div className="modal-backdrop" onClick={onClose} role="dialog" aria-modal="true" aria-labelledby="authority-case-summary-title">
      <div className="modal-card" onClick={(event) => event.stopPropagation()}>
        <div className="modal-header">
          <div>
            <p className="eyebrow">{t("Authority case summary")}</p>
            <h3 id="authority-case-summary-title">{caseData?.reference_id || 'Case summary unavailable'}</h3>
          </div>
          <button className="icon-close-btn" type="button" onClick={onClose} aria-label={t("Close case summary")}>
            <X size={18} />
          </button>
        </div>
        {caseData ? (
          <div className="admin-case-body">
            <div className="admin-section-box">
              <h4>{t("Assigned case")}</h4>
              <p><strong>{t("Issue:")}</strong> {caseData.issue_label || caseData.issue}</p>
              <p><strong>{t("Status:")}</strong> {t(formatReadinessStatus(caseData.status))}</p>
              <p><strong>{t("Priority:")}</strong> {caseData.priority || 'Unavailable'}</p>
              <p><strong>{t("Location:")}</strong> {formatLocationSummary([caseData.road, caseData.city].filter(Boolean).join(', '))}</p>
              <p><strong>{t("Coordinates:")}</strong> {caseData.latitude}, {caseData.longitude}</p>
              <p><strong>{t("Created:")}</strong> {formatDate(caseData.created_at)}</p>
            </div>
            <div className="admin-section-box">
              <h4>{t("Case Intelligence")}</h4>
              {intelligenceLoading ? <p className="text-muted">{t("Loading assigned-case intelligence...")}</p> : intelligence ? (
                <>
                  <p><strong>{t("Recurrence:")}</strong> {intelligence.recurrence.recurrence_detected ? `${intelligence.recurrence.recurrence_count}${intelligence.recurrence.history_scan_complete ? '' : '+'} historical case(s)` : t("Not detected")}</p>
                  <p className="intelligence-explanation">{intelligence.recurrence.recurrence_explanation}</p>
                  <p><strong>{t("Resolution evidence:")}</strong> {intelligence.resolution_evidence_state.replaceAll('_', ' ')}</p>
                  <p className="intelligence-explanation">{intelligence.resolution_evidence_explanation}</p>
                  {intelligence.recommendations?.map((item, index) => (
                    <div className="intelligence-explanation" key={`${item.kind}-${index}`}>
                      <p style={{ margin: 0 }}><strong>{t("Recommendation:")}</strong> {item.message}</p>
                      {item.basis && <small className="recommendation-basis">{t("Basis:") + " "}{item.basis}</small>}
                    </div>
                  ))}
                  {intelligence.limitations?.length > 0 && (
                    <div style={{ marginTop: '8px', borderTop: '1px solid var(--border-color, #e2e8f0)', paddingTop: '6px' }}>
                      {intelligence.limitations.map((lim, idx) => (
                        <p key={idx} className="text-muted" style={{ fontSize: '11px', margin: '2px 0' }}>{lim}</p>
                      ))}
                    </div>
                  )}
                </>
              ) : <p className="text-muted">{t("No intelligence is available for this assigned case.")}</p>}
            </div>
          </div>
        ) : (
          <div className="admin-case-body">
            <div className="error-banner" role="alert">{t("This case is no longer available in the assigned-case list. Refresh and try again.")}</div>
          </div>
        )}
      </div>
    </div>
  );
}

function AuthorityPortalView({ currentUser }) {
  const { t } = useLanguage();
  const [activeTab, setActiveTab] = useState('cases');
  const [cases, setCases] = useState([]);
  const [totalAssigned, setTotalAssigned] = useState(0);
  const [unmappedCount, setUnmappedCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [actionMessage, setActionMessage] = useState(null);
  const [selectedCaseRef, setSelectedCaseRef] = useState(null);
  const [actionLoading, setActionLoading] = useState(false);

  async function loadAuthorityCases() {
    setLoading(true);
    setError(null);
    try {
      const res = await fetchAuthorityMapCases({ limit: 2000 });
      setCases(res.mapped_cases || []);
      setTotalAssigned(res.total_matching ?? (res.mapped_cases || []).length);
      setUnmappedCount(res.unmapped_cases_count ?? 0);
    } catch (err) {
      setError(err?.message || 'Failed to load assigned authority cases.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadAuthorityCases();
  }, []);

  async function handleStatusTransition(referenceId, nextStatus) {
    if (!window.confirm(`Advance case ${referenceId} status to "${nextStatus.replaceAll('_', ' ')}"?`)) {
      return;
    }
    let resolutionEvidence;
    if (nextStatus === 'resolved') {
      const note = window.prompt('Optional staff-authored resolution note. This records a report; it does not independently verify physical repair.');
      if (note === null) return;
      resolutionEvidence = note.trim() || undefined;
    }
    setActionLoading(true);
    setActionMessage(null);
    setError(null);
    try {
      await updateAuthorityCaseStatus(
        referenceId,
        nextStatus,
        `Authority operator ${currentUser?.email} executed transition`,
        resolutionEvidence,
      );
      setActionMessage(`Case ${referenceId} successfully updated to "${nextStatus}".`);
      await loadAuthorityCases();
    } catch (err) {
      setError(err?.message || 'Status transition failed.');
    } finally {
      setActionLoading(false);
    }
  }

  return (
    <div className="admin-dashboard-container">
      {/* Banner */}
      <div className="admin-banner-card">
        <div className="admin-banner-left">
          <div className="portal-badge authority-badge">
            <Shield size={14} />{" " + t("Authority Operations Portal (M4.5)")}</div>
          <h1>{t("Assigned Field Cases & Remediation Workflow")}</h1>
          <p className="admin-banner-desc">{t("Signed in as") + " "}<strong>{currentUser?.email}</strong>{" " + t("· Role:") + " "}<span className="role-tag authority">{t("authority")}</span>
          </p>
        </div>
        <div className="admin-banner-actions">
          <button
            type="button"
            className="ghost-button small-btn"
            onClick={loadAuthorityCases}
            disabled={loading || actionLoading}
          >
            <RefreshCw size={14} className={loading ? 'spin-slow' : ''} />{" " + t("Refresh")}</button>
        </div>
      </div>

      {/* Tabs */}
      <div className="admin-nav-tabs">
        <button
          type="button"
          className={`admin-tab-btn ${activeTab === 'cases' ? 'active' : ''}`}
          onClick={() => setActiveTab('cases')}
        >
          <Clock size={15} />{" " + t("My Assigned Cases (")}{totalAssigned})
        </button>
        <button
          type="button"
          className={`admin-tab-btn ${activeTab === 'map' ? 'active' : ''}`}
          onClick={() => setActiveTab('map')}
        >
          <MapPin size={15} />{" " + t("Authority Field Map")}</button>
      </div>

      {actionMessage && (
        <div className="success-banner">
          <CheckCircle2 size={16} />
          <span>{actionMessage}</span>
        </div>
      )}

      {error && (
        <div className="error-banner">
          <AlertCircle size={16} />
          <span>{t(error)}</span>
        </div>
      )}

      {activeTab === 'cases' ? (
        <div className="case-management-section">
          {loading ? (
            <div className="cases-loading-state">
              <LoaderCircle size={28} className="spin-slow" />
              <span>{t("Loading assigned cases...")}</span>
            </div>
          ) : cases.length === 0 && !error ? (
            <div className="cases-empty-state">
              <CheckCircle2 size={32} className="text-muted" />
              <h3>{totalAssigned > 0 ? t("No Mappable Assigned Cases") : t("No Assigned Cases Pending")}</h3>
              <p>
                {totalAssigned > 0
                  ? `${unmappedCount} assigned case${unmappedCount === 1 ? '' : 's'} in this response lack valid coordinates and are not shown in the map-based queue.`
                  : t("You have no cases currently assigned to your authority profile.")}
              </p>
            </div>
          ) : cases.length > 0 ? (
            <div className="cases-table-wrap">
              {unmappedCount > 0 && (
                <div className="location-inline-message" role="status">
                  {unmappedCount}{" " + t("assigned case")}{unmappedCount === 1 ? '' : t("s")}{" " + t("without valid coordinates are omitted from this map-based queue.")}</div>
              )}
              <table className="admin-cases-table">
                <thead>
                  <tr>
                    <th>{t("Reference")}</th>
                    <th>{t("Issue")}</th>
                    <th>{t("Location")}</th>
                    <th>{t("Priority")}</th>
                    <th>{t("Status")}</th>
                    <th>{t("Workflow Action")}</th>
                    <th>{t("Details")}</th>
                  </tr>
                </thead>
                <tbody>
                  {cases.map((c) => {
                    const pLevel = c.priority || 'P3';
                    const canStart = c.status === 'assigned';
                    const canResolve = c.status === 'in_progress';
                    return (
                      <tr key={c.reference_id}>
                        <td className="font-mono text-bold">{c.reference_id}</td>
                        <td>
                          <div className="table-issue-cell">
                            <span className="issue-label-text">{c.issue_label || c.issue}</span>
                          </div>
                        </td>
                        <td className="table-loc-cell">{formatLocationSummary([c.road, c.city].filter(Boolean).join(', '))}</td>
                        <td>
                          <span className={`priority-tag priority-${pLevel}`}>
                            {pLevel}
                          </span>
                        </td>
                        <td>
                          <span className="table-status-tag">{t(c.status.replaceAll("_", " "))}</span>
                        </td>
                        <td>
                          {canStart ? (
                            <button
                              type="button"
                              className="table-action-btn primary"
                              onClick={() => handleStatusTransition(c.reference_id, 'in_progress')}
                              disabled={actionLoading}
                            >{t("Start Work")}</button>
                          ) : canResolve ? (
                            <button
                              type="button"
                              className="table-action-btn primary"
                              style={{ background: '#16a34a' }}
                              onClick={() => handleStatusTransition(c.reference_id, 'resolved')}
                              disabled={actionLoading}
                            >{t("Mark Resolved")}</button>
                          ) : (
                            <span className="text-muted" style={{ fontSize: '11px' }}>{c.status === 'resolved' ? t("Resolved") : t("No Action")}</span>
                          )}
                        </td>
                        <td>
                          <button
                            type="button"
                            className="table-action-btn"
                            onClick={() => setSelectedCaseRef(c.reference_id)}
                          >{t("Inspect")}</button>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          ) : null}
        </div>
      ) : (
        <AdminMapView
          fetchCases={fetchAuthorityMapCases}
          onInspectCase={(ref) => setSelectedCaseRef(ref)}
        />
      )}

      {selectedCaseRef && (
        <AuthorityCaseSummaryModal
          caseData={cases.find((item) => item.reference_id === selectedCaseRef)}
          onClose={() => setSelectedCaseRef(null)}
        />
      )}
    </div>
  );
}

function NavLinks({ currentUser }) {
  const { t } = useLanguage();
  const role = currentUser?.role || 'citizen';
  return (
    <nav className="site-nav" aria-label={t("Primary navigation")}>
      <NavLink to="/" end>{t('Home')}</NavLink>
      <NavLink to="/report">{t('Report an issue')}</NavLink>
      <NavLink to={currentUser ? '/dashboard' : '/my-complaints'}>{t(currentUser ? 'Dashboard' : 'My Reports')}</NavLink>
      {currentUser && <NavLink to="/map">{t('Map')}</NavLink>}
      <NavLink to="/directory">{t('Grievance directory')}</NavLink>
      {role === 'admin' && (
        <NavLink to="/admin">{t('Admin')}</NavLink>
      )}
      {role === 'authority' && (
        <NavLink to="/authority">{t('Authority')}</NavLink>
      )}
    </nav>
  );
}

function AccountPage({ currentUser, mode, onSuccess }) {
  const { t } = useLanguage();
  const navigate = useNavigate();
  const isSignup = mode === 'register';
  if (currentUser) return <Navigate to="/dashboard" replace />;
  return (
    <PageIntro title={t(isSignup ? 'Create an account' : 'Sign in')} description={t("Save civic reports and follow their status in CVKI.")}>
      <AuthModal key={mode} initialMode={mode} inline onSuccess={onSuccess} onClose={() => navigate('/dashboard', { replace: true })} />
      <Link className="civic-text-link civic-section" to={isSignup ? '/login' : '/signup'}>
        {isSignup ? t("Already have an account? Sign in") : t("Create an account")}
      </Link>
    </PageIntro>
  );
}

function ComplaintDetailsRoute() {
  const { referenceId } = useParams();
  const navigate = useNavigate();
  return <CaseDetailModal referenceId={referenceId} onClose={() => navigate('/my-complaints')} />;
}

function CitizenMapPage() {
  const { t } = useLanguage();
  const navigate = useNavigate();
  return <PageIntro title={t("My civic map")} description={t("Explore locations from the reports you submitted.")}>
    <AdminMapView fetchCases={getMyReportMap} onInspectCase={(referenceId) => navigate(`/reports/${referenceId}`)} />
  </PageIntro>;
}

function App() {
  const { language, setLanguage, t } = useLanguage();
  const [languageError, setLanguageError] = useState('');
  const [languageSaving, setLanguageSaving] = useState(false);
  const [currentUser, setCurrentUser] = useState(null);
  const [authReady, setAuthReady] = useState(false);
  const [authRestoreError, setAuthRestoreError] = useState('');
  const [activeModalReferenceId, setActiveModalReferenceId] = useState(null);
  const [isAuthModalOpen, setIsAuthModalOpen] = useState(false);
  const [authModalMode, setAuthModalMode] = useState('login');

  useEffect(() => {
    getCurrentUser()
      .then(setCurrentUser)
      .catch((error) => {
        clearAuthSession();
        setCurrentUser(null);
        if (error instanceof AuthApiError && (error.status === 0 || error.status >= 500)) {
          setAuthRestoreError(error.message);
        }
      })
      .finally(() => setAuthReady(true));
  }, []);

  useEffect(() => {
    if (currentUser?.preferred_language) setLanguage(currentUser.preferred_language === "hinglish" ? "en" : currentUser.preferred_language);
  }, [currentUser?.preferred_language, setLanguage]);

  async function changeWebsiteLanguage(code) {
    setLanguageError('');
    if (languageSaving) return;
    if (currentUser) {
      setLanguageSaving(true);
      try { setCurrentUser(await updateProfile({ preferred_language: code })); }
      catch (error) { setLanguageError(error.message); return; }
      finally { setLanguageSaving(false); }
    }
    setLanguage(code);
  }

  function handleOpenAuth(mode = 'login') {
    setAuthModalMode(mode);
    setIsAuthModalOpen(true);
  }

  function handleAuthSuccess(user) {
    setCurrentUser(user);
  }

  async function handleLogout() {
    try {
      await logout();
      setCurrentUser(null);
    } catch (error) {
      window.alert(error?.message || 'Logout failed. Please try again.');
    }
  }

  return (
    <Router>
      <div className="app-shell">
        <a className="civic-skip" href="#main-content">{t("Skip to content")}</a>
        <header className="site-header">
          <Link to="/" className="brand">
            <span className="brand-mark">C</span>
            <span>CVKI <small>{t("Civic reporting")}</small></span>
          </Link>

          <NavLinks currentUser={currentUser} />
          <label className="website-language"><span>{t('Language')}</span><select value={language} disabled={languageSaving} onChange={event => changeWebsiteLanguage(event.target.value)}>{languages.map(item => <option key={item.code} value={item.code}>{item.name}{item.partial ? t("· Beta") : ""}</option>)}</select></label>
          {languageError && <span role="alert">{t(languageError)}</span>}

          <div className="header-auth-section">
            {currentUser ? (
              <div className="user-badge-group">
                <NotificationDropdown
                  currentUser={currentUser}
                  onSelectCase={(ref) => setActiveModalReferenceId(ref)}
                />
                <Link to="/profile" className="user-email-chip" title={currentUser.email}>
                  <User size={13} />
                  <span className="user-email-text">{t("Logged in as:") + " "}<strong>{currentUser.email}</strong>
                    {currentUser.role && currentUser.role !== 'citizen' && (
                      <span className={`role-chip role-chip-${currentUser.role}`}>[{t(currentUser.role)}]</span>
                    )}
                  </span>
                </Link>
                <button
                  className="icon-button logout-header-btn"
                  type="button"
                  onClick={handleLogout}
                  title={t("Logout")}
                >
                  <LogOut size={15} />
                  <span className="sr-only">{t("Logout")}</span>
                </button>
              </div>
            ) : (
              <div className="auth-nav-buttons">
                <Link className="text-auth-button" to="/login">
                  <LogIn size={14} /> {t("Sign In")}
                </Link>
                <Link className="civic-button civic-button-primary" to="/signup">
                  <UserPlus size={14} /> {t("Register")}
                </Link>
              </div>
            )}
          </div>
        </header>

        <main id="main-content">
          <Routes>
            <Route path="/" element={<LandingPage currentUser={currentUser} />} />
            <Route path="/about" element={<AboutPage />} />
            <Route path="/features" element={<FeaturesPage />} />
            <Route path="/technology" element={<TechnologyPage />} />
            <Route path="/architecture" element={<ArchitecturePage />} />
            <Route path="/help" element={<HelpPage />} />
            <Route path="/privacy" element={<PrivacyPage />} />
            <Route path="/directory" element={<DirectoryPage currentUser={currentUser} />} />
            <Route path="/login" element={authReady && <AccountPage mode="login" currentUser={currentUser} onSuccess={handleAuthSuccess} />} />
            <Route path="/signup" element={authReady && <AccountPage mode="register" currentUser={currentUser} onSuccess={handleAuthSuccess} />} />
            <Route
              path="/inspect"
              element={
                <DetectionWorkspace
                  currentUser={currentUser}
                  onOpenAuth={handleOpenAuth}
                />
              }
            />
            <Route path="/reports/:referenceId" element={authReady && (currentUser ? <ComplaintDetailsRoute /> : <Navigate to="/login" replace />)} />
            <Route path="/map" element={authReady && (currentUser ? <CitizenMapPage /> : <Navigate to="/login" replace />)} />
            <Route path="/profile" element={authReady && (currentUser ? <ProfilePage user={currentUser} onUpdated={setCurrentUser} onPasswordChanged={() => setCurrentUser(null)} /> : <Navigate to="/login" replace />)} />
            <Route
              path="/report"
              element={
                <DetectionWorkspace
                  currentUser={currentUser}
                  onOpenAuth={handleOpenAuth}
                />
              }
            />
            <Route
              path="/my-complaints"
              element={
                <MyComplaintsView
                  currentUser={currentUser}
                  onOpenAuth={handleOpenAuth}
                  onLogout={handleLogout}
                />
              }
            />
            <Route
              path="/dashboard"
              element={
                <MyComplaintsView
                  dashboard
                  currentUser={currentUser}
                  onOpenAuth={handleOpenAuth}
                  onLogout={handleLogout}
                />
              }
            />
            <Route
              path="/admin"
              element={
                <RoleProtectedRoute
                  currentUser={currentUser}
                  allowedRoles={['admin']}
                  onOpenAuth={handleOpenAuth}
                >
                  <AdminDashboardView currentUser={currentUser} />
                </RoleProtectedRoute>
              }
            />
            <Route
              path="/authority"
              element={
                <RoleProtectedRoute
                  currentUser={currentUser}
                  allowedRoles={['authority']}
                  onOpenAuth={handleOpenAuth}
                >
                  <AuthorityPortalView currentUser={currentUser} />
                </RoleProtectedRoute>
              }
            />
            <Route path="/analytics" element={
              <RoleProtectedRoute currentUser={currentUser} allowedRoles={['admin']} onOpenAuth={handleOpenAuth}>
                <PageIntro title={t("Operational analytics")} description={t("Report volume, trends, and issue distribution from CVKI case records.")}><AdminAnalyticsView /></PageIntro>
              </RoleProtectedRoute>
            } />
            <Route path="*" element={<PageIntro title={t("Page not found")} description={t("This address has no CVKI page.")}><Link className="civic-text-link" to="/">{t("Go to the home page")}</Link></PageIntro>} />
          </Routes>
          {authReady && authRestoreError && (
            <div className="error-banner" role="alert">
              <AlertCircle size={16} />
              <span>{t(authRestoreError)}{" " + t("Protected features remain unavailable until your session can be verified.")}</span>
            </div>
          )}
        </main>

        <footer className="site-footer civic-footer">
          <span>{t("CVKI / Civic Vision & Knowledge Intelligence")}</span>
          <nav aria-label={t("Footer navigation")}>
            <Link to="/about">{t("About")}</Link><Link to="/features">{t("Features")}</Link>
            <Link to="/technology">{t("Technology")}</Link><Link to="/help">{t("Help")}</Link>
            <Link to="/privacy">{t("Privacy")}</Link>
          </nav>
        </footer>

        {isAuthModalOpen && (
          <AuthModal
            key={authModalMode}
            initialMode={authModalMode}
            onClose={() => setIsAuthModalOpen(false)}
            onSuccess={handleAuthSuccess}
          />
        )}

        {activeModalReferenceId && (
          <CaseDetailModal
            referenceId={activeModalReferenceId}
            onClose={() => setActiveModalReferenceId(null)}
          />
        )}
      </div>
    </Router>
  );
}

export default App;
