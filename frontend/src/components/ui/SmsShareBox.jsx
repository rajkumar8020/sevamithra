import { useId, useState } from 'react';
import { useTranslation } from 'react-i18next';
import Button from '../Button';
import Icon from '../Icon';
import Notice from '../Notice';
import styles from './SmsShareBox.module.css';

function parseIndianMobile(raw) {
  let digits = (raw || '').replace(/[\s\-()]+/g, '').trim();
  if (digits.startsWith('+')) digits = digits.slice(1);
  if (digits.length === 12 && digits.startsWith('91')) digits = digits.slice(2);
  else if (digits.length === 11 && digits.startsWith('0')) digits = digits.slice(1);
  if (!/^[6-9]\d{9}$/.test(digits)) {
    return null;
  }
  return digits;
}

export default function SmsShareBox({ onSend, fallbackPdfUrl = '' }) {
  const { t } = useTranslation();
  const inputId = useId();
  const hintId = `${inputId}-hint`;

  const [mobile, setMobile] = useState('');
  const [sending, setSending] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');
  const [result, setResult] = useState(null);
  const [lastMobile, setLastMobile] = useState('');

  async function handleSubmit(event) {
    event.preventDefault();
    setErrorMsg('');
    setResult(null);
    setLastMobile('');

    const normalized = parseIndianMobile(mobile);
    if (!normalized) {
      setErrorMsg(
        t('sms.invalidMobile', 'Enter a valid 10-digit mobile number starting with 6-9.')
      );
      return;
    }

    setSending(true);
    setLastMobile(normalized);
    try {
      const response = await onSend(normalized);
      setResult(response);
      setMobile('');
      const targetPdf = response?.download_url || fallbackPdfUrl;
      if (targetPdf) {
        const waUrl = `https://wa.me/91${normalized}?text=${encodeURIComponent(
          `SevaMitra AI (Advisory Only): Download your PDF here: ${targetPdf}`
        )}`;
        try {
          window.open(waUrl, '_blank', 'noopener,noreferrer');
        } catch {
          /* ignore popup blockers in test/restricted environments */
        }
      }
    } catch (err) {
      const detail = err?.response?.data?.detail;
      setErrorMsg(
        detail || t('sms.error', 'Could not send SMS right now. Please try downloading the PDF directly.')
      );
    } finally {
      setSending(false);
    }
  }

  return (
    <form className={styles.box} onSubmit={handleSubmit} noValidate>
      <label htmlFor={inputId} className={styles.label}>
        <Icon name="message" size={18} />
        <span>{t('sms.label', 'Send PDF link to mobile via WhatsApp')}</span>
      </label>

      <input
        id={inputId}
        type="tel"
        inputMode="numeric"
        autoComplete="tel"
        className={styles.input}
        placeholder={t('sms.placeholder', '10-digit mobile number (e.g. 9876543210)')}
        value={mobile}
        onChange={(e) => setMobile(e.target.value)}
        aria-describedby={hintId}
        maxLength={16}
      />

      <p id={hintId} className={styles.hint}>
        {t('sms.privacyNote', 'Used once to send the PDF link — not saved in our database.')}
      </p>

      <Button type="submit" variant="secondary" disabled={sending}>
        {sending
          ? t('sms.sendingButton', 'Sending SMS...')
          : t('sms.sendButton', 'Send PDF via SMS')}
      </Button>

      {errorMsg && (
        <Notice variant="warm" icon="alert" role="alert">
          <div>
            <div>{errorMsg}</div>
            {(fallbackPdfUrl || lastMobile) && (
              <div style={{ marginTop: 6, fontSize: '0.95rem' }}>
                {fallbackPdfUrl && (
                  <a
                    href={fallbackPdfUrl}
                    target="_blank"
                    rel="noopener noreferrer"
                    className={styles.linkPreview}
                  >
                    {t('sms.openLink', 'Open SMS PDF link')}
                  </a>
                )}
                {lastMobile && fallbackPdfUrl && (
                  <>
                    {' · '}
                    <a
                      href={`https://wa.me/91${lastMobile}?text=${encodeURIComponent(
                        `SevaMitra AI (Advisory Only): Download your PDF here: ${fallbackPdfUrl}`
                      )}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className={styles.linkPreview}
                    >
                      {t('sms.sendWhatsApp', 'Send via WhatsApp (Free)')}
                    </a>
                  </>
                )}
              </div>
            )}
          </div>
        </Notice>
      )}

      {result && (
        <Notice variant="success" icon="check" role="status">
          <div>
            <div>
              {t('sms.sentSuccess', {
                mobile: result.masked_mobile,
                defaultValue: `WhatsApp link ready for ${result.masked_mobile}.`,
              })}
            </div>
            {(result.download_url || fallbackPdfUrl) && (
              <div style={{ marginTop: 6, fontSize: '0.95rem' }}>
                {lastMobile && (
                  <>
                    <a
                      href={`https://wa.me/91${lastMobile}?text=${encodeURIComponent(
                        `SevaMitra AI (Advisory Only): Download your PDF here: ${
                          result.download_url || fallbackPdfUrl
                        }`
                      )}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className={styles.linkPreview}
                    >
                      {t('sms.sendWhatsApp', 'Open WhatsApp')}
                    </a>
                    {' · '}
                  </>
                )}
                <a
                  href={result.download_url || fallbackPdfUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className={styles.linkPreview}
                >
                  {t('sms.openLink', 'Open PDF link')}
                </a>
              </div>
            )}
          </div>
        </Notice>
      )}
    </form>
  );
}
