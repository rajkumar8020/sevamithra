import { useEffect, useRef, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { adminResetPassword } from '../api/client';
import Button from '../components/Button';
import Icon from '../components/Icon';
import Notice from '../components/Notice';
import PasswordField from '../components/ui/PasswordField';
import { evaluatePassword } from '../components/ui/passwordPolicy';
import PasswordStrength from '../components/ui/PasswordStrength';
import styles from './ResetPasswordPage.module.css';

export default function ResetPasswordPage() {
  const { t } = useTranslation();
  const [token] = useState(() => {
    try {
      const params = new URLSearchParams(window.location.search);
      return params.get('token') || '';
    } catch {
      return '';
    }
  });

  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [done, setDone] = useState(false);
  const [tokenError, setTokenError] = useState(() => !token);
  const [fieldErrors, setFieldErrors] = useState({});

  const newPassRef = useRef(null);
  const confirmPassRef = useRef(null);

  useEffect(() => {
    // Strip token from browser address bar immediately after reading.
    try {
      if (window.location.search) {
        window.history.replaceState(null, '', window.location.pathname);
      }
    } catch {
      /* ignore history errors */
    }

    // Add Referrer-Policy: no-referrer meta tag on the reset page.
    let meta = document.querySelector('meta[name="referrer"]');
    const created = !meta;
    const prevContent = meta ? meta.getAttribute('content') : null;
    if (!meta) {
      meta = document.createElement('meta');
      meta.setAttribute('name', 'referrer');
      document.head.appendChild(meta);
    }
    meta.setAttribute('content', 'no-referrer');

    return () => {
      if (created && meta.parentNode) {
        meta.parentNode.removeChild(meta);
      } else if (meta && prevContent !== null) {
        meta.setAttribute('content', prevContent);
      }
    };
  }, []);

  async function handleSubmit(event) {
    event.preventDefault();
    const errors = {};
    const check = evaluatePassword(newPassword);
    if (!check.hasLength || !check.hasLetter || !check.hasNumber) {
      errors.newPassword = t('admin.ruleLength', 'At least 10 characters');
    }
    if (newPassword !== confirmPassword) {
      errors.confirmPassword = t(
        'admin.passwordsMismatch',
        'Passwords do not match.'
      );
    }
    setFieldErrors(errors);

    if (errors.newPassword) {
      newPassRef.current?.focus();
      return;
    }
    if (errors.confirmPassword) {
      confirmPassRef.current?.focus();
      return;
    }

    setSubmitting(true);
    try {
      await adminResetPassword(token, newPassword);
      setDone(true);
    } catch {
      setTokenError(true);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className={styles.grid}>
      <section className={styles.card}>
        <h1 className={styles.title}>
          {t('admin.resetTitle', 'Choose a new password')}
        </h1>
        <p className={styles.subtitle}>
          {t(
            'admin.resetSubtitle',
            'Set a strong password for your administrator account.'
          )}
        </p>

        {done ? (
          <div className={styles.stack}>
            <Notice variant="success" icon="check" role="status">
              {t(
                'admin.resetSuccess',
                'Your password has been updated. You can now sign in.'
              )}
            </Notice>
            <Button variant="primary" to="/admin">
              {t('admin.loginButton', 'Sign In')}
            </Button>
          </div>
        ) : tokenError ? (
          <div className={styles.stack}>
            <Notice variant="warm" icon="alert" role="alert">
              {t(
                'admin.resetInvalid',
                'This reset link is invalid or has expired.'
              )}
            </Notice>
            <Button variant="secondary" to="/admin?view=forgot">
              {t('admin.requestNewLink', 'Request a new link')}
            </Button>
          </div>
        ) : (
          <form className={styles.form} onSubmit={handleSubmit} noValidate>
            <PasswordField
              id="reset-new-password"
              label={t('admin.newPasswordLabel', 'New password')}
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              required
              autoComplete="new-password"
              error={fieldErrors.newPassword}
              inputRef={newPassRef}
            />

            <PasswordStrength password={newPassword} />

            <PasswordField
              id="reset-confirm-password"
              label={t('admin.confirmPasswordLabel', 'Confirm password')}
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              matchStatus={
                confirmPassword
                  ? newPassword === confirmPassword
                    ? 'match'
                    : 'mismatch'
                  : undefined
              }
              required
              autoComplete="new-password"
              error={fieldErrors.confirmPassword}
              inputRef={confirmPassRef}
            />

            <Button type="submit" variant="primary" disabled={submitting}>
              {submitting
                ? t('admin.resettingButton', 'Updating...')
                : t('admin.resetButton', 'Update password')}
            </Button>
          </form>
        )}
      </section>

      <aside className={styles.infoCard}>
        <h2 className={styles.infoTitle}>
          {t('admin.consoleInfoTitle', 'What you can do in the console')}
        </h2>
        <ul className={styles.infoList}>
          <li>
            <Icon name="check" size={20} />
            <span>
              {t(
                'admin.consoleInfo1',
                'Manage schemes and verify sample or official scheme records'
              )}
            </span>
          </li>
          <li>
            <Icon name="check" size={20} />
            <span>
              {t(
                'admin.consoleInfo2',
                'Manage local rules, NOCs, and permissions'
              )}
            </span>
          </li>
          <li>
            <Icon name="check" size={20} />
            <span>
              {t(
                'admin.consoleInfo3',
                'Review and resolve citizen feedback'
              )}
            </span>
          </li>
        </ul>
      </aside>
    </div>
  );
}
