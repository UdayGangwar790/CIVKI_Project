import { useLanguage } from "../i18n/LanguageProvider";
import { useEffect, useState } from 'react';
import { ExternalLink } from 'lucide-react';
import { useSearchParams } from 'react-router-dom';
import { PageIntro } from './PublicPages';
import { API_BASE_URL_VALUE } from '../services/detectionApi';
import { apiFetch } from '../services/apiFetch';

const endpoint = API_BASE_URL_VALUE + '/api/v1/departments';

export default function DirectoryPage({ currentUser }) {
  const { t } = useLanguage();
  const [params, setParams] = useSearchParams();
  const state = params.get('state') || '';
  const city = params.get('city') || '';
  const [entries, setEntries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState('');
  const [editing, setEditing] = useState(null);
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState('');
  const [revision, setRevision] = useState(0);
  const isAdmin = currentUser?.role === 'admin';

  useEffect(() => {
    const controller = new AbortController();
    const query = '?' + new URLSearchParams({ state, city });
    apiFetch(endpoint + query, { signal: controller.signal })
      .then(async (response) => {
        if (!response.ok) throw new Error('The grievance directory is unavailable.');
        const data = await response.json();
        if (!controller.signal.aborted) {
          setEntries(data);
          setLoadError('');
        }
      })
      .catch((error) => {
        if (!controller.signal.aborted) setLoadError(error.message || 'The grievance directory is unavailable.');
      })
      .finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, [state, city, revision]);

  async function save(event) {
    event.preventDefault();
    setSaving(true);
    setSaveError('');
    const entry = Object.fromEntries(new FormData(event.currentTarget));
    entry.state = entry.state.trim() || null;
    entry.city = entry.city.trim() || null;
    try {
      const response = await apiFetch(endpoint + '/' + encodeURIComponent(entry.slug), {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(entry),
      });
      if (!response.ok) {
        const { detail } = await response.json().catch(() => ({}));
        throw new Error(Array.isArray(detail) ? detail.map((item) => item.msg).join(' ') : detail || 'The directory entry could not be saved.');
      }
      setEditing(null);
      setLoading(true);
      setRevision((value) => value + 1);
    } catch (error) {
      setSaveError(error.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <PageIntro title={t("Grievance directory")} description={t("Use your report’s jurisdiction guidance to identify the department. The directory lists official grievance channels and their verification sources.")}>
      <form className="civic-actions" onSubmit={(event) => {
        event.preventDefault();
        const fields = new FormData(event.currentTarget);
        const nextState = fields.get('state').trim();
        const nextCity = fields.get('city').trim();
        if (nextState !== state || nextCity !== city) {
          setLoading(true);
          setParams({ state: nextState, city: nextCity });
        }
      }}>
        <label className="form-label">{t("Filter by state")}<input className="form-input" name="state" key={state} defaultValue={state} maxLength={80} placeholder={t("Uttar Pradesh")} /></label>
        <label className="form-label">{t("Filter by city")}<input className="form-input" name="city" key={city} defaultValue={city} maxLength={80} placeholder={t("Modinagar")} /></label>
        <button className="civic-button civic-button-light" type="submit">{t("Filter")}</button>
        {isAdmin && <button className="civic-button civic-button-primary" type="button" onClick={() => { setEditing({}); setSaveError(''); }}>{t("Add entry")}</button>}
      </form>
      <div className="civic-section">
        {loading && <p role="status">{t("Loading the grievance directory…")}</p>}
        {!loading && loadError && <p role="alert">{t(loadError)}</p>}
        {!loading && !loadError && (
          <div className="civic-grid">
            {entries.map((entry) => <article className="civic-card" key={entry.slug}>
              <span className="civic-icon"><ExternalLink /></span>
              <h3>{entry.name}</h3>
              <p>{entry.scope}</p>
              <a className="civic-text-link" href={entry.portal_url} target="_blank" rel="noreferrer">{t("Open official portal") + " "}<ExternalLink size={15} /></a>
              <p><a className="civic-text-link" href={entry.source_url} target="_blank" rel="noreferrer">{t("Checked") + " "}{entry.checked_on} <ExternalLink size={13} /></a></p>
              {isAdmin && <button className="text-button" type="button" onClick={() => { setEditing(entry); setSaveError(''); }}>{t("Edit")}</button>}
            </article>)}
          </div>
        )}
      </div>
      {isAdmin && editing && (
        <form className="civic-card civic-form civic-directory-editor" onSubmit={save} key={editing.slug || 'new'}>
          <h2>{editing.slug ? t("Edit directory entry") : t("Add directory entry")}</h2>
          <label className="form-label">{t("Identifier")}<input className="form-input" name="slug" defaultValue={editing.slug || ''} pattern="[a-z0-9][a-z0-9\-]{2,63}" placeholder={t("state-grievance")} readOnly={Boolean(editing.slug)} required /></label>
          <label className="form-label">{t("Department or portal name")}<input className="form-input" name="name" defaultValue={editing.name || ''} maxLength={120} required /></label>
          <label className="form-label">{t("Jurisdiction or service scope")}<input className="form-input" name="scope" defaultValue={editing.scope || ''} maxLength={160} required /></label>
          <label className="form-label">{t("State (optional)")}<input className="form-input" name="state" defaultValue={editing.state || ''} maxLength={80} /></label>
          <label className="form-label">{t("City (optional)")}<input className="form-input" name="city" defaultValue={editing.city || ''} maxLength={80} /></label>
          <label className="form-label">{t("Official filing URL")}<input className="form-input" name="portal_url" type="url" defaultValue={editing.portal_url || ''} required /></label>
          <label className="form-label">{t("Verification source URL")}<input className="form-input" name="source_url" type="url" defaultValue={editing.source_url || ''} required /></label>
          <label className="form-label">{t("Date you verified the filing URL")}<input className="form-input" name="checked_on" type="date" defaultValue={editing.checked_on || new Date().toISOString().slice(0, 10)} required /></label>
          {saveError && <p role="alert">{t(saveError)}</p>}
          <div className="civic-actions">
            <button className="civic-button civic-button-primary" disabled={saving}>{saving ? t("Saving…") : t("Save directory entry")}</button>
            <button className="civic-button civic-button-light" type="button" onClick={() => setEditing(null)}>{t("Cancel")}</button>
          </div>
        </form>
      )}
    </PageIntro>
  );
}
