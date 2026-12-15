import { useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import { changePassword, readProfile, updateProfile } from '../services/authApi';
import { PageIntro } from './PublicPages';

export function ProfileInputs({ user = {}, required = false }) {
  return (
    <>
      <label className="form-label">Full name<input className="form-input" name="full_name" autoComplete="name" defaultValue={user.full_name ?? ''} maxLength={120} required={required} /></label>
      <label className="form-label">Mobile number (optional)<input className="form-input" name="mobile" type="tel" autoComplete="tel" defaultValue={user.mobile ?? ''} pattern="[+]?[0-9]{7,15}" title="Enter 7 to 15 digits with an optional + prefix." /></label>
      <label className="form-label">City<input className="form-input" name="city" autoComplete="address-level2" defaultValue={user.city ?? ''} maxLength={100} required={required} /></label>
      <label className="form-label">Area or locality<input className="form-input" name="locality" autoComplete="address-level3" defaultValue={user.locality ?? ''} maxLength={120} required={required} /></label>
      <label className="form-label">Preferred language
        <select className="form-input" name="preferred_language" defaultValue={user.preferred_language ?? 'en'}>
          <option value="en">English</option><option value="hi">Hindi</option><option value="hinglish">Hinglish</option>
        </select>
      </label>
    </>
  );
}

export function ProfilePage({ user, onUpdated, onPasswordChanged }) {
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

  return <PageIntro title="Your profile" description={user.email}>
    <div className="civic-account-grid">
      <form className="civic-card civic-form" onSubmit={saveProfile}>
        <h2>Personal details</h2>
        <ProfileInputs user={user} required />
        {profileMessage && <p role={profileError ? 'alert' : 'status'}>{profileMessage}</p>}
        <button className="civic-button civic-button-primary" disabled={savingProfile}>{savingProfile ? 'Saving…' : 'Save profile'}</button>
      </form>
      <form className="civic-card civic-form" onSubmit={savePassword}>
        <h2>Change password</h2>
        <p>You will be signed out after you save.</p>
        <label className="form-label">Current password<input className="form-input" type="password" name="current_password" autoComplete="current-password" maxLength={128} required /></label>
        <label className="form-label">New password<input className="form-input" type="password" name="new_password" autoComplete="new-password" minLength={8} maxLength={72} required /></label>
        <label className="form-label">Confirm new password<input className="form-input" type="password" name="confirm_password" autoComplete="new-password" minLength={8} maxLength={72} required /></label>
        {passwordError && <p role="alert">{passwordError}</p>}
        <button className="civic-button civic-button-primary" disabled={savingPassword}>{savingPassword ? 'Saving…' : 'Update password'}</button>
      </form>
    </div>
    <Link className="civic-text-link civic-section" to="/my-complaints">View your reports <ArrowRight size={16} /></Link>
  </PageIntro>;
}
