import { useLanguage } from '../i18n/LanguageProvider';
import { ArrowDown, ArrowRight, Camera, ClipboardList, GitBranch, Layers3, MapPin, Route, ScanSearch, ShieldCheck } from 'lucide-react';
import { Link } from 'react-router-dom';
import { issueCategories } from '../services/complaintApi';
import './PublicPages.css';

const steps = [
  { Icon: Camera, title: 'Capture the issue', text: 'Add a street-level photo and describe what needs attention.' },
  { Icon: MapPin, title: 'Locate the problem', text: 'Add the location so CVKI can look for the responsible authority.' },
  { Icon: ClipboardList, title: 'Track your report', text: 'Save the report to your account and follow updates in My Reports.' },
];

export function LandingPage({ currentUser }) {
  const { t } = useLanguage();
  return (
    <div className="civic-public">
      <section className="civic-hero">
        <div className="civic-hero-copy">
          <h1>{t('A clearer way to report local issues.')}</h1>
          <p>{t('Document a street problem, find the right authority, and follow your report from one place.')}</p>
          <div className="civic-actions">
            <Link className="civic-button civic-button-primary" to="/report">{t("Report an issue") + " "}<ArrowRight size={18} /></Link>
            <a className="civic-button civic-button-light" href="#how-it-works">{t("How it works") + " "}<ArrowDown size={17} /></a>
          </div>
        </div>
        <div className="civic-hero-visual" role="img" aria-label={t("A neighborhood street in northern India")} />
      </section>
      <section className="civic-section" id="how-it-works">
        <div className="civic-section-heading">
          <h2>{t('From observation to a report')}</h2>
          <Link className="civic-text-link" to="/features">{t("Explore features") + " "}<ArrowRight size={16} /></Link>
        </div>
        <div className="civic-grid">{steps.map(({ Icon, title, text }) => (
          <article className="civic-card" key={title}>
            <span className="civic-icon"><Icon size={22} /></span><h3>{t(title)}</h3><p>{t(text)}</p>
          </article>
        ))}</div>
      </section>
      <section className="civic-section civic-band">
        <div><h2>{t(currentUser ? 'Pick up where you left off' : 'Keep a record of what you report')}</h2>
          <p>{t('Your CVKI account gives you a reference number and status history for each report.')}</p></div>
        <Link className="civic-button civic-button-primary" to={currentUser ? '/my-complaints' : '/signup'}>
          {t(currentUser ? 'View my reports' : 'Create an account')} <ArrowRight size={18} />
        </Link>
      </section>
    </div>
  );
}

export function PageIntro({ title, description, children }) {
  return (
    <section className="civic-public civic-inner">
      <header className="civic-page-intro"><h1>{title}</h1><p>{description}</p></header>
      {children}
    </section>
  );
}

export function AboutPage() {
  const { t } = useLanguage();
  return <PageIntro title={t("About CVKI")} description={t("Civic Visual Knowledge Intelligence helps residents document public-space problems and find a verified channel to raise them.")}>
    <div className="civic-grid">
      <article className="civic-card"><span className="civic-icon"><Camera /></span><h3>{t("For residents")}</h3><p>{t("Turn a photo and location into an editable complaint draft and keep a record of follow-up.")}</p></article>
      <article className="civic-card"><span className="civic-icon"><Layers3 /></span><h3>{t("For reviewers")}</h3><p>{t("Review cases, nearby reports, supporting evidence, and official jurisdiction records.")}</p></article>
      <article className="civic-card"><span className="civic-icon"><ShieldCheck /></span><h3>{t("For accountable decisions")}</h3><p>{t("CVKI shows the evidence and uncertainty behind its recommendations. Official filing takes place on the relevant government portal.")}</p></article>
    </div>
  </PageIntro>;
}

export function FeaturesPage({ categories = issueCategories }) {
  const { t } = useLanguage();
  return <PageIntro title={t("Features")} description={t("Use photo inspection, location context, and case tracking to prepare a civic report.")}>
    <div className="civic-grid">{steps.map(({ Icon, title, text }) => <article key={title} className="civic-card"><span className="civic-icon"><Icon /></span><h3>{t(title)}</h3><p>{t(text)}</p></article>)}</div>
    <section className="civic-section"><h2>{t("Issue categories")}</h2>
      <ul className="civic-list">{categories.map(({ id, name, description }) => <li key={id}><strong>{t(name)}</strong><span>{t(description)}</span></li>)}</ul>
    </section>
  </PageIntro>;
}

export function TechnologyPage() {
  const { t } = useLanguage();
  return <PageIntro title={t("Technology")} description={t("CVKI combines computer vision, language analysis, and GIS to help people review civic reports.")}>
    <div className="civic-grid">
      <article className="civic-card"><span className="civic-icon"><ScanSearch /></span><h3>{t("Computer vision")}</h3><p>{t("The frozen M1.13 YOLOv8n checkpoint detects open or damaged manholes, damaged or missing road signs, and road waterlogging.")}</p></article>
      <article className="civic-card"><span className="civic-icon"><ClipboardList /></span><h3>{t("Language analysis")}</h3><p>{t("The fine-tuned MuRIL model estimates category, severity, and risk. These scores assist review.")}</p></article>
      <article className="civic-card"><span className="civic-icon"><MapPin /></span><h3>{t("Location intelligence")}</h3><p>{t("GPS, OpenStreetMap geocoding, and local jurisdiction records help identify the road and possible maintenance authority.")}</p></article>
    </div>
    <Link className="civic-text-link civic-section" to="/architecture">{t("View system architecture") + " "}<ArrowRight size={16} /></Link>
  </PageIntro>;
}

export function ArchitecturePage() {
  const { t } = useLanguage();
  return <PageIntro title={t("System architecture")} description={t("The React client connects to FastAPI, which coordinates reporting, identity, spatial lookup, and model inference.")}>
    <ol className="civic-flow">
      <li><span className="civic-icon"><Layers3 /></span><div><h3>{t("React client")}</h3><p>{t("Report intake, account views, case review, and Leaflet maps.")}</p></div></li>
      <li><span className="civic-icon"><Route /></span><div><h3>{t("FastAPI services")}</h3><p>{t("Session checks, role enforcement, report validation, and authority lookup.")}</p></div></li>
      <li><span className="civic-icon"><GitBranch /></span><div><h3>{t("Persistence and models")}</h3><p>{t("MongoDB stores case and account records. Model providers process photo and text inputs.")}</p></div></li>
    </ol>
  </PageIntro>;
}

export function HelpPage() {
  const { t } = useLanguage();
  return <PageIntro title={t("Help with CVKI")} description={t("Find answers about preparing and tracking a civic report.")}>
    <div className="civic-questions">
      <details><summary>{t("How do I track a CVKI report?")}</summary><p>{t("Sign in, open") + " "}<Link to="/my-complaints">{t("My Reports")}</Link>{t(", and choose a reference number to see the latest status.")}</p></details>
      <details><summary>{t("How do I file an official grievance?")}</summary><p>{t("Follow the portal guidance for your location. Submit there to receive a government reference number.")}</p></details>
      <details><summary>{t("Who can I contact about an official filing?")}</summary><p>{t("Use the help or contact channel on the government portal where you filed the complaint. Keep your government reference number available.")}</p></details>
      <details><summary>{t("What belongs in a report photo?")}</summary><p>{t("Frame the issue and enough street context to identify it. Avoid including faces, license plates, or private documents.")}</p></details>
    </div>
    <Link className="civic-button civic-button-primary civic-section" to="/report">{t("Open the reporting workspace") + " "}<ArrowRight size={16} /></Link>
  </PageIntro>;
}

export function PrivacyPage() {
  const { t } = useLanguage();
  return <PageIntro title={t("Privacy")} description={t("Understand the information CVKI uses when you sign in and submit a civic report.")}>
    <div className="civic-questions">
      <article><h2>{t("Account and case data")}</h2><p>{t("CVKI uses account details to sign you in and associate your reports with your account. Submitted reports are available to you and to authorized reviewers for case handling.")}</p></article>
      <article><h2>{t("Location and photos")}</h2><p>{t("CVKI requests location access when you ask to use your device position. Coordinates may be shared with a geocoding provider to identify the street. Photos sent for detection are processed by the CVKI inference service.")}</p></article>
      <article><h2>{t("Official grievance websites")}</h2><p>{t("Government portals have their own privacy policies and may ask for additional details during filing.")}</p></article>
    </div>
  </PageIntro>;
}
