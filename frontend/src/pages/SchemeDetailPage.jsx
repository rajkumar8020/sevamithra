import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Link, useParams } from 'react-router';
import { checkSchemeEligibility, fetchSchemeById } from '../api/client';
import { getOrCreateSessionId } from '../utils/session';
import styles from './SchemeDetailPage.module.css';

function overallBannerClass(status) {
  if (status === 'Likely eligible') {
    return `${styles.overallBanner} ${styles.statusMet}`;
  }
  if (status === 'Not eligible') {
    return `${styles.overallBanner} ${styles.statusUnmet}`;
  }
  return `${styles.overallBanner} ${styles.statusUnknown}`;
}

function criterionPillClass(status) {
  if (status === 'met') return `${styles.statusPill} ${styles.statusMet}`;
  if (status === 'unmet') return `${styles.statusPill} ${styles.statusUnmet}`;
  return `${styles.statusPill} ${styles.statusUnknown}`;
}

export default function SchemeDetailPage() {
  const { id } = useParams();
  const { t } = useTranslation();

  const [scheme, setScheme] = useState(null);
  const [evaluation, setEvaluation] = useState(null);
  const [inlineProfile, setInlineProfile] = useState({});
  const [loading, setLoading] = useState(true);
  const [checking, setChecking] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  useEffect(() => {
    let active = true;
    const sessionId = getOrCreateSessionId();

    Promise.all([
      fetchSchemeById(id),
      checkSchemeEligibility(id, { sessionId }),
    ])
      .then(([schemeData, evalData]) => {
        if (!active) return;
        setScheme(schemeData);
        setEvaluation(evalData);
        setErrorMsg('');
      })
      .catch(() => {
        if (!active) return;
        setErrorMsg(t('schemeDetail.error'));
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [id, t]);

  async function handleRecheck(event) {
    event.preventDefault();
    setChecking(true);
    try {
      const cleaned = {};
      if (inlineProfile.occupation) cleaned.occupation = inlineProfile.occupation.trim();
      if (inlineProfile.age !== undefined && inlineProfile.age !== '') {
        cleaned.age = Number(inlineProfile.age);
      }
      if (inlineProfile.gender) cleaned.gender = inlineProfile.gender;
      if (inlineProfile.income_band) cleaned.income_band = inlineProfile.income_band;
      if (inlineProfile.state) cleaned.state = inlineProfile.state.trim();
      if (inlineProfile.crop_damaged !== undefined && inlineProfile.crop_damaged !== '') {
        cleaned.crop_damaged = inlineProfile.crop_damaged === 'true';
      }

      const evalData = await checkSchemeEligibility(id, {
        sessionId: getOrCreateSessionId(),
        profile: cleaned,
      });
      setEvaluation(evalData);
    } catch {
      setErrorMsg(t('schemeDetail.error'));
    } finally {
      setChecking(false);
    }
  }

  if (loading) {
    return <div className={styles.card}>{t('schemeDetail.loading')}</div>;
  }

  if (errorMsg || !scheme) {
    return (
      <div role="alert" className={styles.errorBox}>
        {errorMsg || t('schemeDetail.error')}
      </div>
    );
  }

  const levelKey =
    scheme.level === 'central' ? 'scheme.level.central' : 'scheme.level.state';

  const overallBadgeText =
    evaluation?.overall_status === 'Likely eligible'
      ? t('scheme.eligibilityBadge.likely')
      : evaluation?.overall_status === 'Not eligible'
        ? t('scheme.eligibilityBadge.notEligible')
        : t('scheme.eligibilityBadge.moreInfo');

  return (
    <div className={styles.container}>
      <div>
        <Link to="/results">{t('schemeDetail.backToResults')}</Link>
      </div>

      <section className={styles.card}>
        <div className={styles.topRow}>
          <h1 className={styles.title}>{scheme.name}</h1>
          <div className={styles.badges}>
            {scheme.is_sample && (
              <span className={styles.sampleBadge}>{t('app.sampleBadge')}</span>
            )}
            <span className={styles.levelBadge}>{t(levelKey)}</span>
          </div>
        </div>

        <h2 className={styles.sectionTitle}>{t('schemeDetail.benefitTitle')}</h2>
        <p>{scheme.benefit}</p>

        <div className={styles.sourceRow}>
          <span>
            <strong>{t('scheme.sourceLabel')}</strong>{' '}
            <a href={scheme.source_url} target="_blank" rel="noopener noreferrer">
              {scheme.source_url}
            </a>
          </span>
          <span>
            <strong>{t('scheme.verifiedLabel')}</strong> {scheme.last_verified}
          </span>
        </div>
      </section>

      {evaluation && (
        <section className={styles.card} aria-labelledby="elig-heading">
          <h2 id="elig-heading" className={styles.sectionTitle}>
            {t('schemeDetail.eligibilityTitle')}
          </h2>

          <div className={overallBannerClass(evaluation.overall_status)}>
            {t('schemeDetail.overallStatusLabel')} {overallBadgeText}
          </div>

          <ul className={styles.criteriaList}>
            {evaluation.criteria.map((criterion, idx) => (
              <li key={`${criterion.field}-${idx}`} className={styles.criteriaRow}>
                <span>{criterion.label}</span>
                <span className={criterionPillClass(criterion.status)}>
                  {t(`schemeDetail.criteriaStatus.${criterion.status}`)}
                </span>
              </li>
            ))}
          </ul>

          {evaluation.missing_fields.length > 0 && (
            <form className={styles.missingForm} onSubmit={handleRecheck}>
              <p>{t('schemeDetail.missingPrompt')}</p>
              <div className={styles.inlineGrid}>
                {evaluation.missing_fields.includes('occupation') && (
                  <label className={styles.field}>
                    <span>{t('onboarding.fields.occupation')}</span>
                    <input
                      type="text"
                      className={styles.input}
                      value={inlineProfile.occupation || ''}
                      onChange={(e) =>
                        setInlineProfile((p) => ({ ...p, occupation: e.target.value }))
                      }
                    />
                  </label>
                )}
                {evaluation.missing_fields.includes('age') && (
                  <label className={styles.field}>
                    <span>{t('onboarding.fields.age')}</span>
                    <input
                      type="number"
                      min="0"
                      max="120"
                      className={styles.input}
                      value={inlineProfile.age || ''}
                      onChange={(e) =>
                        setInlineProfile((p) => ({ ...p, age: e.target.value }))
                      }
                    />
                  </label>
                )}
                {evaluation.missing_fields.includes('gender') && (
                  <label className={styles.field}>
                    <span>{t('onboarding.fields.gender')}</span>
                    <select
                      className={styles.select}
                      value={inlineProfile.gender || ''}
                      onChange={(e) =>
                        setInlineProfile((p) => ({ ...p, gender: e.target.value }))
                      }
                    >
                      <option value="">{t('onboarding.options.select')}</option>
                      <option value="female">{t('onboarding.options.gender.female')}</option>
                      <option value="male">{t('onboarding.options.gender.male')}</option>
                      <option value="other">{t('onboarding.options.gender.other')}</option>
                    </select>
                  </label>
                )}
                {evaluation.missing_fields.includes('income_band') && (
                  <label className={styles.field}>
                    <span>{t('onboarding.fields.incomeBand')}</span>
                    <select
                      className={styles.select}
                      value={inlineProfile.income_band || ''}
                      onChange={(e) =>
                        setInlineProfile((p) => ({ ...p, income_band: e.target.value }))
                      }
                    >
                      <option value="">{t('onboarding.options.select')}</option>
                      <option value="below_1l">{t('onboarding.options.incomeBand.below_1l')}</option>
                      <option value="1l_to_2_5l">{t('onboarding.options.incomeBand.1l_to_2_5l')}</option>
                      <option value="2_5l_to_8l">{t('onboarding.options.incomeBand.2_5l_to_8l')}</option>
                      <option value="above_8l">{t('onboarding.options.incomeBand.above_8l')}</option>
                    </select>
                  </label>
                )}
                {evaluation.missing_fields.includes('state') && (
                  <label className={styles.field}>
                    <span>{t('onboarding.fields.state')}</span>
                    <input
                      type="text"
                      className={styles.input}
                      value={inlineProfile.state || ''}
                      onChange={(e) =>
                        setInlineProfile((p) => ({ ...p, state: e.target.value }))
                      }
                    />
                  </label>
                )}
                {evaluation.missing_fields.includes('crop_damaged') && (
                  <label className={styles.field}>
                    <span>{t('onboarding.fields.cropDamaged')}</span>
                    <select
                      className={styles.select}
                      value={inlineProfile.crop_damaged || ''}
                      onChange={(e) =>
                        setInlineProfile((p) => ({ ...p, crop_damaged: e.target.value }))
                      }
                    >
                      <option value="">{t('onboarding.options.select')}</option>
                      <option value="true">Yes</option>
                      <option value="false">No</option>
                    </select>
                  </label>
                )}
              </div>
              <button
                type="submit"
                className={styles.primaryBtn}
                disabled={checking}
              >
                {t('schemeDetail.recheckButton')}
              </button>
            </form>
          )}
        </section>
      )}

      <section className={styles.card}>
        <h2 className={styles.sectionTitle}>{t('schemeDetail.documentsTitle')}</h2>
        <ul>
          {scheme.documents.map((doc) => (
            <li key={doc}>{doc}</li>
          ))}
        </ul>

        <h2 className={styles.sectionTitle}>{t('schemeDetail.stepsTitle')}</h2>
        <ol>
          {scheme.steps.map((step) => (
            <li key={step}>{step}</li>
          ))}
        </ol>

        <Link
          to={`/checklist?schemes=${encodeURIComponent(scheme.id)}`}
          className={styles.primaryBtn}
        >
          {t('schemeDetail.openChecklist')}
        </Link>
      </section>
    </div>
  );
}
