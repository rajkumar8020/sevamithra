import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { fetchSchemes, submitFeedback } from '../api/client';
import Button from '../components/Button';
import FormField from '../components/FormField';
import Notice from '../components/Notice';
import { getOrCreateSessionId } from '../utils/session';
import { getLocalizedSchemeName } from '../utils/schemeI18n';
import styles from './FeedbackPage.module.css';

export default function FeedbackPage() {
  const { t, i18n } = useTranslation();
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
        // Optional scheme list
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
    <div className={styles.container}>
      <section className={styles.card} aria-labelledby="feedback-title">
        <h1 id="feedback-title" className={styles.title}>
          {t('feedback.title')}
        </h1>
        <p className={styles.subtitle}>{t('feedback.subtitle')}</p>

        <Notice variant="warm" icon="shield" role="note">
          {t('feedback.privacyNote')}
        </Notice>

        <form className={styles.form} onSubmit={handleSubmit}>
          <FormField
            id="feedback-category"
            as="select"
            label={t('feedback.categoryLabel')}
            value={category}
            onChange={(e) => setCategory(e.target.value)}
          >
            <option value="general">{t('feedback.categories.general')}</option>
            <option value="scheme_data">{t('feedback.categories.scheme_data')}</option>
            <option value="eligibility">{t('feedback.categories.eligibility')}</option>
            <option value="escalation">{t('feedback.categories.escalation')}</option>
          </FormField>

          <FormField
            id="feedback-scheme"
            as="select"
            label={t('feedback.schemeLabel')}
            value={schemeId}
            onChange={(e) => setSchemeId(e.target.value)}
          >
            <option value="">{t('feedback.schemeNone')}</option>
            {schemes.map((scheme) => (
              <option key={scheme.id} value={scheme.id}>
                {getLocalizedSchemeName(scheme, i18n.language)}
              </option>
            ))}
          </FormField>

          <FormField
            id="feedback-rating"
            as="select"
            label={t('feedback.ratingLabel')}
            value={rating}
            onChange={(e) => setRating(e.target.value)}
          >
            <option value="5">5</option>
            <option value="4">4</option>
            <option value="3">3</option>
            <option value="2">2</option>
            <option value="1">1</option>
          </FormField>

          <FormField
            id="feedback-message"
            as="textarea"
            label={t('feedback.messageLabel')}
            placeholder={t('feedback.messagePlaceholder')}
            value={message}
            onChange={(e) => setMessage(e.target.value)}
          />

          {successId !== null && (
            <Notice variant="success" icon="check" role="status">
              {t('feedback.success', { id: successId })}
            </Notice>
          )}

          {errorMsg && (
            <Notice variant="warm" icon="alert" role="alert">
              {errorMsg}
            </Notice>
          )}

          <div>
            <Button type="submit" variant="primary" disabled={submitting}>
              {submitting
                ? t('feedback.submittingButton')
                : t('feedback.submitButton')}
            </Button>
          </div>
        </form>
      </section>
    </div>
  );
}
