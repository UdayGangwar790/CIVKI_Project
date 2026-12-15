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
  return (
    <div className="civic-public">
      <section className="civic-hero">
        <div className="civic-hero-copy">
          <h1>A clearer way to report local issues.</h1>
          <p>Document a street problem, find the right authority, and follow your report from one place.</p>
          <div className="civic-actions">
            <Link className="civic-button civic-button-primary" to="/report">Report an issue <ArrowRight size={18} /></Link>
            <a className="civic-button civic-button-light" href="#how-it-works">How it works <ArrowDown size={17} /></a>
          </div>
        </div>
        <div className="civic-hero-visual" role="img" aria-label="A neighborhood street in northern India" />
      </section>
      <section className="civic-section" id="how-it-works">
        <div className="civic-section-heading">
          <h2>From observation to a report</h2>
          <Link className="civic-text-link" to="/features">Explore features <ArrowRight size={16} /></Link>
        </div>
        <div className="civic-grid">{steps.map(({ Icon, title, text }) => (
          <article className="civic-card" key={title}>
            <span className="civic-icon"><Icon size={22} /></span><h3>{title}</h3><p>{text}</p>
          </article>
        ))}</div>
      </section>
      <section className="civic-section civic-band">
        <div><h2>{currentUser ? 'Pick up where you left off' : 'Keep a record of what you report'}</h2>
          <p>Your CVKI account gives you a reference number and status history for each report.</p></div>
        <Link className="civic-button civic-button-primary" to={currentUser ? '/my-complaints' : '/signup'}>
          {currentUser ? 'View my reports' : 'Create an account'} <ArrowRight size={18} />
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
  return <PageIntro title="About CVKI" description="Civic Visual Knowledge Intelligence helps residents document public-space problems and find a verified channel to raise them.">
    <div className="civic-grid">
      <article className="civic-card"><span className="civic-icon"><Camera /></span><h3>For residents</h3><p>Turn a photo and location into an editable complaint draft and keep a record of follow-up.</p></article>
      <article className="civic-card"><span className="civic-icon"><Layers3 /></span><h3>For reviewers</h3><p>Review cases, nearby reports, supporting evidence, and official jurisdiction records.</p></article>
      <article className="civic-card"><span className="civic-icon"><ShieldCheck /></span><h3>For accountable decisions</h3><p>CVKI shows the evidence and uncertainty behind its recommendations. Official filing takes place on the relevant government portal.</p></article>
    </div>
  </PageIntro>;
}

export function FeaturesPage({ categories = issueCategories }) {
  return <PageIntro title="Features" description="Use photo inspection, location context, and case tracking to prepare a civic report.">
    <div className="civic-grid">{steps.map(({ Icon, title, text }) => <article key={title} className="civic-card"><span className="civic-icon"><Icon /></span><h3>{title}</h3><p>{text}</p></article>)}</div>
    <section className="civic-section"><h2>Issue categories</h2>
      <ul className="civic-list">{categories.map(({ id, name, description }) => <li key={id}><strong>{name}</strong><span>{description}</span></li>)}</ul>
    </section>
  </PageIntro>;
}

export function TechnologyPage() {
  return <PageIntro title="Technology" description="CVKI combines computer vision, language analysis, and GIS to help people review civic reports.">
    <div className="civic-grid">
      <article className="civic-card"><span className="civic-icon"><ScanSearch /></span><h3>Computer vision</h3><p>The frozen M1.13 YOLOv8n checkpoint detects open or damaged manholes, damaged or missing road signs, and road waterlogging.</p></article>
      <article className="civic-card"><span className="civic-icon"><ClipboardList /></span><h3>Language analysis</h3><p>The fine-tuned MuRIL model estimates category, severity, and risk. These scores assist review.</p></article>
      <article className="civic-card"><span className="civic-icon"><MapPin /></span><h3>Location intelligence</h3><p>GPS, OpenStreetMap geocoding, and local jurisdiction records help identify the road and possible maintenance authority.</p></article>
    </div>
    <Link className="civic-text-link civic-section" to="/architecture">View system architecture <ArrowRight size={16} /></Link>
  </PageIntro>;
}

export function ArchitecturePage() {
  return <PageIntro title="System architecture" description="The React client connects to FastAPI, which coordinates reporting, identity, spatial lookup, and model inference.">
    <ol className="civic-flow">
      <li><span className="civic-icon"><Layers3 /></span><div><h3>React client</h3><p>Report intake, account views, case review, and Leaflet maps.</p></div></li>
      <li><span className="civic-icon"><Route /></span><div><h3>FastAPI services</h3><p>Session checks, role enforcement, report validation, and authority lookup.</p></div></li>
      <li><span className="civic-icon"><GitBranch /></span><div><h3>Persistence and models</h3><p>MongoDB stores case and account records. Model providers process photo and text inputs.</p></div></li>
    </ol>
  </PageIntro>;
}

export function HelpPage() {
  return <PageIntro title="Help with CVKI" description="Find answers about preparing and tracking a civic report.">
    <div className="civic-questions">
      <details><summary>How do I track a CVKI report?</summary><p>Sign in, open <Link to="/my-complaints">My Reports</Link>, and choose a reference number to see the latest status.</p></details>
      <details><summary>How do I file an official grievance?</summary><p>Follow the portal guidance for your location. Submit there to receive a government reference number.</p></details>
      <details><summary>Who can I contact about an official filing?</summary><p>Use the help or contact channel on the government portal where you filed the complaint. Keep your government reference number available.</p></details>
      <details><summary>What belongs in a report photo?</summary><p>Frame the issue and enough street context to identify it. Avoid including faces, license plates, or private documents.</p></details>
    </div>
    <Link className="civic-button civic-button-primary civic-section" to="/report">Open the reporting workspace <ArrowRight size={16} /></Link>
  </PageIntro>;
}

export function PrivacyPage() {
  return <PageIntro title="Privacy" description="Understand the information CVKI uses when you sign in and submit a civic report.">
    <div className="civic-questions">
      <article><h2>Account and case data</h2><p>CVKI uses account details to sign you in and associate your reports with your account. Submitted reports are available to you and to authorized reviewers for case handling.</p></article>
      <article><h2>Location and photos</h2><p>CVKI requests location access when you ask to use your device position. Coordinates may be shared with a geocoding provider to identify the street. Photos sent for detection are processed by the CVKI inference service.</p></article>
      <article><h2>Official grievance websites</h2><p>Government portals have their own privacy policies and may ask for additional details during filing.</p></article>
    </div>
  </PageIntro>;
}
