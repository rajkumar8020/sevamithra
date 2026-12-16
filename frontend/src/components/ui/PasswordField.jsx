import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import Icon from '../Icon';
import styles from './PasswordField.module.css';

export default function PasswordField({
  id,
  label,
  value,
  onChange,
  required = false,
  autoComplete,
  error,
  helper,
  matchStatus,
  inputRef,
}) {
  const { t } = useTranslation();
  const [visible, setVisible] = useState(false);
  const [capsLockOn, setCapsLockOn] = useState(false);

  const errorId = error ? `${id}-error` : undefined;
  const helperId = helper ? `${id}-helper` : undefined;
  const describedBy = [helperId, errorId].filter(Boolean).join(' ') || undefined;

  function checkCapsLock(event) {
    if (typeof event.getModifierState === 'function') {
      setCapsLockOn(event.getModifierState('CapsLock'));
    }
  }

  return (
    <div className={styles.field}>
      <label htmlFor={id} className={styles.label}>
        {label}
      </label>

      <div className={styles.inputRow}>
        <input
          ref={inputRef}
          id={id}
          type={visible ? 'text' : 'password'}
          className={styles.input}
          value={value}
          onChange={onChange}
          onKeyDown={checkCapsLock}
          onKeyUp={checkCapsLock}
          required={required}
          autoComplete={autoComplete}
          aria-invalid={Boolean(error)}
          aria-describedby={describedBy}
        />
        <button
          type="button"
          className={styles.toggleBtn}
          aria-pressed={visible}
          aria-label={
            visible
              ? t('admin.hideCharacters', 'Hide characters')
              : t('admin.showCharacters', 'Show characters')
          }
          onClick={() => setVisible((prev) => !prev)}
        >
          <Icon name={visible ? 'eyeOff' : 'eye'} size={22} />
        </button>
      </div>

      {capsLockOn && (
        <div className={styles.capsWarning} role="status">
          <Icon name="alert" size={18} />
          <span>{t('admin.capsLockOn', 'Caps Lock is on')}</span>
        </div>
      )}

      {matchStatus && (
        <div
          className={
            matchStatus === 'match' ? styles.matchOk : styles.matchBad
          }
          role="status"
        >
          <Icon name={matchStatus === 'match' ? 'check' : 'alert'} size={18} />
          <span>
            {matchStatus === 'match'
              ? t('admin.passwordsMatch', 'Passwords match')
              : t('admin.passwordsMismatch', 'Passwords do not match.')}
          </span>
        </div>
      )}

      {helper && (
        <p id={helperId} className={styles.helper}>
          {helper}
        </p>
      )}

      {error && (
        <div id={errorId} role="alert" className={styles.error}>
          <Icon name="alert" size={18} />
          <span>{error}</span>
        </div>
      )}
    </div>
  );
}
