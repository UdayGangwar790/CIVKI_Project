import { useLanguage, languages } from '../i18n/LanguageProvider';
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import { changePassword, readProfile, updateProfile } from '../services/authApi';
import { PageIntro } from './PublicPages';

export function ProfileInputs({ user = {}, required = false }) {
  const { language, t } = useLanguage();
  return (
    <>
      <label className="form-label">{t('Full name')}<input className="form-input" name="full_name" autoComplete="name" defaultValue={user.full_name ?? ''} maxLength={120} required={required} /></label>
      <label className="form-label">{t('Mobile number (optional)')}<input className="form-input" name="mobile" type="tel" autoComplete="tel" defaultValue={user.mobile ?? ''} pattern="[+]?[0-9]{7,15}" title={t("Enter 7 to 15 digits with an optional + prefix.")} /></label>
      <label className="form-label">{t('City')}<input className="form-input" name="city" autoComplete="address-level2" defaultValue={user.city ?? ''} maxLength={100} required={required} /></label>
      <label className="form-label">{t('Area or locality')}<input className="form-input" name="locality" autoComplete="address-level3" defaultValue={user.locality ?? ''} maxLength={120} required={required} /></label>
      <label className="form-label">{t('Preferred language')}
        <select key={user.preferred_language ?? language} className="form-input" name="preferred_language" defaultValue={user.preferred_language ?? language}>
          {languages.map(item => <option key={item.code} value={item.code}>{item.name}{item.partial ? t("· Beta") : ""}</option>)}<option value="hinglish">{t("Hinglish")}</option>
        </select>
      </label>
    </>
  );
}

export function ProfilePage({ user, onUpdated, onPasswordChanged }) {
  const { t } = useLanguage();
  const [profileMessage, setProfileMessage] = useState('');
  const [profileError, setProfileError] = useState(false);
  const [savingProfile, setSavingProfile] = useState(false);
  const [passwordError, setPasswordError] = useState('');
  const [savingPassword, setSavingPassword] = useState(false);

  async function saveProfile(event) {
    event.preventDefault();
    setSavingProfile(true);
    setProfileMessage('');
    setProfileError(false);
    try {
      onUpdated(await updateProfile(readProfile(event.currentTarget)));
      setProfileMessage('Profile updated.');
    } catch (error) {
      setProfileError(true);
      setProfileMessage(error.message);
    } finally {
      setSavingProfile(false);
    }
  }

  async function savePassword(event) {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    if (values.get('new_password') !== values.get('confirm_password')) {
      setPasswordError('The new passwords do not match.');
      return;
    }
    setSavingPassword(true);
    setPasswordError('');
    try {
      await changePassword(values.get('current_password'), values.get('new_password'));
      onPasswordChanged();
    } catch (error) {
      setPasswordError(error.message);
    } finally {
      setSavingPassword(false);
    }
  }

  return <PageIntro title={t("Your profile")} description={user.email}>
    <div className="civic-account-grid">
      <form className="civic-card civic-form" onSubmit={saveProfile}>
        <h2>{t("Personal details")}</h2>
        <ProfileInputs user={user} required />
        {profileMessage && <p role={profileError ? 'alert' : 'status'}>{t(profileMessage)}</p>}
        <button className="civic-button civic-button-primary" disabled={savingProfile}>{savingProfile ? t("Saving…") : t("Save profile")}</button>
      </form>
      <form className="civic-card civic-form" onSubmit={savePassword}>
        <h2>{t("Change password")}</h2>
        <p>{t("You will be signed out after you save.")}</p>
        <label className="form-label">{t("Current password")}<input className="form-input" type="password" name="current_password" autoComplete="current-password" maxLength={128} required /></label>
        <label className="form-label">{t("New password")}<input className="form-input" type="password" name="new_password" autoComplete="new-password" minLength={8} maxLength={72} required /></label>
        <label className="form-label">{t("Confirm new password")}<input className="form-input" type="password" name="confirm_password" autoComplete="new-password" minLength={8} maxLength={72} required /></label>
        {passwordError && <p role="alert">{t(passwordError)}</p>}
        <button className="civic-button civic-button-primary" disabled={savingPassword}>{savingPassword ? t("Saving…") : t("Update password")}</button>
      </form>
    </div>
    <Link className="civic-text-link civic-section" to="/my-complaints">{t("View your reports") + " "}<ArrowRight size={16} /></Link>
  </PageIntro>;
}
