import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { fetchSchemes, submitFeedback } from '../api/client';
import { getOrCreateSessionId } from '../utils/session';
import styles from './FeedbackPage.module.css';

export default function FeedbackPage() {
  const { t } = useTranslation();
  const [schemes, setSchemes] = useState([]);
  const [category, setCategory] = useState('general');
  const [schemeId, setSchemeId] = useState('');
  const [rating, setRating] = useState('5');
  const [message, setMessage] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [successId, setSuccessId] = useState(null);
  const [errorMsg, setErrorMsg] = useState('');

  useEffect(() => {
    let active = true;
    fetchSchemes()
      .then((list) => {
        if (active) setSchemes(list);
      })
      .catch(() => {
        // Optional dropdown; ignore load error.
      });
    return () => {
      active = false;
    };
  }, []);

  async function handleSubmit(event) {
    event.preventDefault();
    setSuccessId(null);
    setErrorMsg('');

    if (message.trim().length < 3) {
      setErrorMsg(t('feedback.error'));
      return;
    }

    setSubmitting(true);
    try {
      const saved = await submitFeedback({
        session_id: getOrCreateSessionId(),
        category,
        scheme_id: schemeId || null,
        rating: rating ? Number(rating) : null,
        message: message.trim(),
      });
      setSuccessId(saved.id);
      setMessage('');
    } catch {
      setErrorMsg(t('feedback.error'));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <section className={styles.card} aria-labelledby="feedback-title">
      <h1 id="feedback-title" className={styles.title}>
        {t('feedback.title')}
      </h1>
      <p className={styles.subtitle}>{t('feedback.subtitle')}</p>

      <div role="note" className={styles.privacyBanner}>
        {t('feedback.privacyNote')}
      </div>

      <form className={styles.form} onSubmit={handleSubmit}>
        <label className={styles.field}>
          <span className={styles.label}>{t('feedback.categoryLabel')}</span>
          <select
            className={styles.select}
            value={category}
            onChange={(e) => setCategory(e.target.value)}
          >
            <option value="general">{t('feedback.categories.general')}</option>
            <option value="scheme_data">{t('feedback.categories.scheme_data')}</option>
            <option value="eligibility">{t('feedback.categories.eligibility')}</option>
            <option value="escalation">{t('feedback.categories.escalation')}</option>
          </select>
        </label>

        <label className={styles.field}>
          <span className={styles.label}>{t('feedback.schemeLabel')}</span>
          <select
            className={styles.select}
            value={schemeId}
            onChange={(e) => setSchemeId(e.target.value)}
          >
            <option value="">{t('feedback.schemeNone')}</option>
            {schemes.map((scheme) => (
              <option key={scheme.id} value={scheme.id}>
                {scheme.name}
              </option>
            ))}
          </select>
        </label>

        <label className={styles.field}>
          <span className={styles.label}>{t('feedback.ratingLabel')}</span>
          <select
            className={styles.select}
            value={rating}
            onChange={(e) => setRating(e.target.value)}
          >
            <option value="5">5</option>
            <option value="4">4</option>
            <option value="3">3</option>
            <option value="2">2</option>
            <option value="1">1</option>
          </select>
        </label>

        <label className={styles.field}>
          <span className={styles.label}>{t('feedback.messageLabel')}</span>
          <textarea
            className={styles.textarea}
            placeholder={t('feedback.messagePlaceholder')}
            value={message}
            onChange={(e) => setMessage(e.target.value)}
          />
        </label>

        {successId !== null && (
          <div role="status" className={styles.successBox}>
            {t('feedback.success', { id: successId })}
          </div>
        )}

        {errorMsg && (
          <div role="alert" className={styles.errorBox}>
            {errorMsg}
          </div>
        )}

        <button
          type="submit"
          className={styles.primaryBtn}
          disabled={submitting}
        >
          {submitting ? t('feedback.submittingButton') : t('feedback.submitButton')}
        </button>
      </form>
    </section>
  );
}
