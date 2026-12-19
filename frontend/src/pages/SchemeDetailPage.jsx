import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useLocation, useNavigate, useParams } from 'react-router';
import { checkSchemeEligibility, fetchSchemeById } from '../api/client';
import Button from '../components/Button';
import EligibilityChip from '../components/EligibilityChip';
import FormField from '../components/FormField';
import Icon from '../components/Icon';
import Notice from '../components/Notice';
import { getOrCreateSessionId } from '../utils/session';
import {
  getLocalizedDeadline,
  getLocalizedSchemeName,
} from '../utils/schemeI18n';
import styles from './SchemeDetailPage.module.css';

export default function SchemeDetailPage() {
  const { id } = useParams();
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const location = useLocation();

  const [scheme, setScheme] = useState(null);
  const [evaluation, setEvaluation] = useState(null);
  const [inlineProfile, setInlineProfile] = useState({});
  const [loading, setLoading] = useState(true);
  const [checking, setChecking] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  useEffect(() => {
    let active = true;
    const sessionId = getOrCreateSessionId();

    fetchSchemeById(id)
      .then(async (schemeData) => {
        if (!active) return;
        setScheme(schemeData);
        setErrorMsg('');
        try {
          const evalData = await checkSchemeEligibility(id, { sessionId });
          if (active) setEvaluation(evalData);
        } catch {
          if (active) setEvaluation(null);
        }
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
    return (
      <div className={styles.card}>
        <p style={{ margin: 0 }}>{t('schemeDetail.loading')}</p>
      </div>
    );
  }

  if (errorMsg || !scheme) {
    return (
      <Notice variant="warm" icon="alert" role="alert">
        {errorMsg || t('schemeDetail.error')}
      </Notice>
    );
  }

  function handleBack() {
    if (location.state?.from) {
      navigate(location.state.from);
    } else if (window.history.length > 1) {
      navigate(-1);
    } else {
      navigate('/search');
    }
  }

  const levelKey =
    scheme.level === 'central' ? 'scheme.level.central' : 'scheme.level.state';

  return (
    <div className={styles.container}>
      <div>
        <Button variant="tertiary" onClick={handleBack}>
          {t('schemeDetail.backToResults')}
        </Button>
      </div>

      <div className={styles.layoutGrid}>
        <div className={styles.mainCol}>
          <section className={styles.card}>
            <div className={styles.topRow}>
              <h1 className={styles.title}>
                {getLocalizedSchemeName(scheme, i18n.language)}
              </h1>
              <div className={styles.badges}>
                {scheme.is_sample && (
                  <span className={styles.sampleBadge}>
                    {t('app.sampleBadge')}
                  </span>
                )}
                {scheme.category && (
                  <span className={styles.levelBadge}>
                    {t(`scheme.category.${scheme.category}`, scheme.category)}
                  </span>
                )}
                <span className={styles.levelBadge}>{t(levelKey)}</span>
              </div>
            </div>

            {scheme.department && (
              <p style={{ margin: 0 }}>
                <strong>{t('schemeDetail.departmentLabel', 'Department / Ministry:')}</strong>{' '}
                {scheme.department}
              </p>
            )}

            {scheme.objective && (
              <>
                <h2 className={styles.subHeading}>
                  <Icon name="info" size={22} />
                  <span>{t('schemeDetail.objectiveTitle', 'Objective')}</span>
                </h2>
                <p style={{ margin: 0 }}>{scheme.objective}</p>
              </>
            )}

            {scheme.benefit && (
              <>
                <h2 className={styles.subHeading}>
                  <Icon name="book" size={22} />
                  <span>{t('schemeDetail.benefitTitle')}</span>
                </h2>
                <p style={{ margin: 0 }}>{scheme.benefit}</p>
              </>
            )}
          </section>

          {evaluation && evaluation.criteria?.length > 0 && (
            <section className={styles.card} aria-labelledby="elig-heading">
              <h2 id="elig-heading" className={styles.sectionTitle}>
                <Icon name="shield" size={24} />
                <span>{t('schemeDetail.eligibilityTitle')}</span>
              </h2>

              <ul className={styles.criteriaList}>
                {evaluation.criteria.map((criterion, idx) => (
                  <li
                    key={`${criterion.field}-${idx}`}
                    className={styles.criteriaRow}
                  >
                    <span>{criterion.label}</span>
                    <EligibilityChip
                      status={criterion.status}
                      mode="criterion"
                    />
                  </li>
                ))}
              </ul>

              {evaluation.missing_fields.length > 0 && (
                <form className={styles.missingForm} onSubmit={handleRecheck}>
                  <p style={{ margin: 0 }}>{t('schemeDetail.missingPrompt')}</p>
                  <div className={styles.inlineGrid}>
                    {evaluation.missing_fields.includes('occupation') && (
                      <FormField
                        id="inline-occupation"
                        label={t('onboarding.fields.occupation')}
                        type="text"
                        value={inlineProfile.occupation || ''}
                        onChange={(e) =>
                          setInlineProfile((p) => ({
                            ...p,
                            occupation: e.target.value,
                          }))
                        }
                      />
                    )}
                    {evaluation.missing_fields.includes('age') && (
                      <FormField
                        id="inline-age"
                        label={t('onboarding.fields.age')}
                        type="number"
                        min="0"
                        max="120"
                        value={inlineProfile.age || ''}
                        onChange={(e) =>
                          setInlineProfile((p) => ({
                            ...p,
                            age: e.target.value,
                          }))
                        }
                      />
                    )}
                    {evaluation.missing_fields.includes('gender') && (
                      <FormField
                        id="inline-gender"
                        as="select"
                        label={t('onboarding.fields.gender')}
                        value={inlineProfile.gender || ''}
                        onChange={(e) =>
                          setInlineProfile((p) => ({
                            ...p,
                            gender: e.target.value,
                          }))
                        }
                      >
                        <option value="">{t('onboarding.options.select')}</option>
                        <option value="female">
                          {t('onboarding.options.gender.female')}
                        </option>
                        <option value="male">
                          {t('onboarding.options.gender.male')}
                        </option>
                        <option value="other">
                          {t('onboarding.options.gender.other')}
                        </option>
                      </FormField>
                    )}
                    {evaluation.missing_fields.includes('income_band') && (
                      <FormField
                        id="inline-income"
                        as="select"
                        label={t('onboarding.fields.incomeBand')}
                        value={inlineProfile.income_band || ''}
                        onChange={(e) =>
                          setInlineProfile((p) => ({
                            ...p,
                            income_band: e.target.value,
                          }))
                        }
                      >
                        <option value="">{t('onboarding.options.select')}</option>
                        <option value="below_1l">
                          {t('onboarding.options.incomeBand.below_1l')}
                        </option>
                        <option value="1l_to_2_5l">
                          {t('onboarding.options.incomeBand.1l_to_2_5l')}
                        </option>
                        <option value="2_5l_to_8l">
                          {t('onboarding.options.incomeBand.2_5l_to_8l')}
                        </option>
                        <option value="above_8l">
                          {t('onboarding.options.incomeBand.above_8l')}
                        </option>
                      </FormField>
                    )}
                    {evaluation.missing_fields.includes('state') && (
                      <FormField
                        id="inline-state"
                        label={t('onboarding.fields.state')}
                        type="text"
                        value={inlineProfile.state || ''}
                        onChange={(e) =>
                          setInlineProfile((p) => ({
                            ...p,
                            state: e.target.value,
                          }))
                        }
                      />
                    )}
                    {evaluation.missing_fields.includes('crop_damaged') && (
                      <FormField
                        id="inline-crop"
                        as="select"
                        label={t('onboarding.fields.cropDamaged')}
                        value={inlineProfile.crop_damaged || ''}
                        onChange={(e) =>
                          setInlineProfile((p) => ({
                            ...p,
                            crop_damaged: e.target.value,
                          }))
                        }
                      >
                        <option value="">{t('onboarding.options.select')}</option>
                        <option value="true">Yes</option>
                        <option value="false">No</option>
                      </FormField>
                    )}
                  </div>
                  <div>
                    <Button type="submit" variant="primary" disabled={checking}>
                      {t('schemeDetail.recheckButton')}
                    </Button>
                  </div>
                </form>
              )}
            </section>
          )}

          {(scheme.documents?.length > 0 ||
            scheme.steps?.length > 0 ||
            scheme.deadlines ||
            scheme.helpline) && (
            <section className={styles.card}>
              {scheme.documents?.length > 0 && (
                <>
                  <h2 className={styles.subHeading}>
                    <Icon name="document" size={22} />
                    <span>{t('schemeDetail.documentsTitle')}</span>
                  </h2>
                  <ul className={styles.listItems}>
                    {scheme.documents.map((doc) => (
                      <li key={doc}>{doc}</li>
                    ))}
                  </ul>
                </>
              )}

              {scheme.steps?.length > 0 && (
                <>
                  <h2 className={styles.subHeading}>
                    <Icon name="check" size={22} />
                    <span>{t('schemeDetail.stepsTitle')}</span>
                  </h2>
                  <ol className={styles.listItems}>
                    {scheme.steps.map((step) => (
                      <li key={step}>{step}</li>
                    ))}
                  </ol>
                </>
              )}

              {scheme.deadlines && (
                <p style={{ margin: 0 }}>
                  <strong>{t('schemeDetail.deadlinesLabel', 'Deadlines:')}</strong>{' '}
                  {getLocalizedDeadline(scheme.deadlines, t)}
                </p>
              )}

              {scheme.helpline && (
                <p style={{ margin: 0 }}>
                  <strong>{t('schemeDetail.helplineLabel', 'Helpline:')}</strong>{' '}
                  {scheme.helpline}
                </p>
              )}
            </section>
          )}
        </div>

        <aside className={styles.stickyCol}>
          <section className={styles.summaryCard}>
            <h2 className={styles.subHeading}>{t('schemeDetail.summaryTitle')}</h2>
            {evaluation && (
              <div>
                <p style={{ margin: '0 0 8px', fontWeight: 600 }}>
                  {t('schemeDetail.overallStatusLabel')}
                </p>
                <EligibilityChip
                  status={evaluation.overall_status}
                  mode="overall"
                />
              </div>
            )}

            <div className={styles.sourceRow}>
              <span>
                <strong>{t('scheme.sourceLabel')}</strong>{' '}
                <a
                  href={scheme.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className={styles.sourceLink}
                >
                  <span>{scheme.source_url}</span>
                  <Icon name="external" size={16} />
                </a>
              </span>
              <span>
                <strong>{t('scheme.verifiedLabel')}</strong>{' '}
                {scheme.last_verified}
              </span>
              {scheme.deadlines && (
                <span>
                  <strong>{t('scheme.lastDateLabel')}</strong>{' '}
                  {getLocalizedDeadline(scheme.deadlines, t)}
                </span>
              )}
            </div>

            <Button
              variant="primary"
              to={`/checklist?schemes=${encodeURIComponent(scheme.id)}`}
            >
              {t('schemeDetail.openChecklist')}
            </Button>

            <Button variant="secondary" to="/action-plan">
              {t('nav.actionPlan')}
            </Button>
          </section>
        </aside>
      </div>
    </div>
  );
}
