import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import {
  createActionPlan,
  fetchSchemes,
  getActionPlanPdfUrl,
} from '../api/client';
import { useAppContext } from '../hooks/useAppContext';
import { getOrCreateSessionId } from '../utils/session';
import styles from './ActionPlanPage.module.css';

function formatEligibilityLabel(status, t) {
  if (status === 'Likely eligible') return t('scheme.eligibilityBadge.likely');
  if (status === 'Not eligible') return t('scheme.eligibilityBadge.notEligible');
  return t('scheme.eligibilityBadge.moreInfo');
}

export default function ActionPlanPage() {
  const { t, i18n } = useTranslation();
  const { lastChatResult } = useAppContext();

  const [schemes, setSchemes] = useState([]);
  const [selectedIds, setSelectedIds] = useState(() =>
    lastChatResult?.schemes?.length
      ? lastChatResult.schemes.map((s) => s.id)
      : []
  );
  const [plan, setPlan] = useState(null);
  const [loadingSchemes, setLoadingSchemes] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  useEffect(() => {
    let active = true;
    fetchSchemes()
      .then((list) => {
        if (!active) return;
        setSchemes(list);
        setSelectedIds((prev) =>
          prev.length > 0 ? prev : list.length > 0 ? [list[0].id] : []
        );
      })
      .catch(() => {
        if (active) setErrorMsg(t('actionPlan.error'));
      })
      .finally(() => {
        if (active) setLoadingSchemes(false);
      });

    return () => {
      active = false;
    };
  }, [t]);

  function toggleScheme(schemeId) {
    setSelectedIds((prev) =>
      prev.includes(schemeId)
        ? prev.filter((id) => id !== schemeId)
        : [...prev, schemeId]
    );
  }

  async function handleGenerate() {
    if (selectedIds.length === 0) {
      setErrorMsg(t('actionPlan.empty'));
      return;
    }

    setGenerating(true);
    setErrorMsg('');
    try {
      const created = await createActionPlan({
        sessionId: getOrCreateSessionId(),
        schemeIds: selectedIds,
        language: i18n.language,
        need: lastChatResult?.need || null,
      });
      setPlan(created);
    } catch {
      setErrorMsg(t('actionPlan.error'));
    } finally {
      setGenerating(false);
    }
  }

  return (
    <div className={styles.container}>
      <section className={styles.card}>
        <h1 className={styles.title}>{t('actionPlan.title')}</h1>
        <p className={styles.subtitle}>{t('actionPlan.subtitle')}</p>

        {loadingSchemes ? (
          <p>{t('actionPlan.loading')}</p>
        ) : (
          <>
            <h2>{t('actionPlan.selectSchemes')}</h2>
            <div className={styles.schemeGrid}>
              {schemes.map((scheme) => (
                <label key={scheme.id} className={styles.schemeOption}>
                  <input
                    type="checkbox"
                    checked={selectedIds.includes(scheme.id)}
                    onChange={() => toggleScheme(scheme.id)}
                  />
                  <span>{scheme.name}</span>
                </label>
              ))}
            </div>
          </>
        )}

        <div className={styles.actions}>
          <button
            type="button"
            className={styles.primaryBtn}
            onClick={handleGenerate}
            disabled={generating || loadingSchemes}
          >
            {generating
              ? t('actionPlan.generatingButton')
              : t('actionPlan.generateButton')}
          </button>

          {plan && (
            <a
              href={getActionPlanPdfUrl(plan.id)}
              target="_blank"
              rel="noopener noreferrer"
              className={styles.secondaryBtn}
            >
              {t('actionPlan.downloadPdfButton')}
            </a>
          )}
        </div>
      </section>

      {errorMsg && (
        <div role="alert" className={styles.errorBox}>
          {errorMsg}
        </div>
      )}

      {plan && (
        <>
          <section className={styles.card}>
            <h2>{t('actionPlan.sections.schemes')}</h2>
            {plan.schemes.map((scheme) => (
              <article key={scheme.id} className={styles.itemCard}>
                <div className={styles.badgeRow}>
                  <strong>{scheme.name}</strong>
                  {scheme.is_sample && (
                    <span className={styles.sampleBadge}>
                      {t('app.sampleBadge')}
                    </span>
                  )}
                  <span className={styles.statusBadge}>
                    {formatEligibilityLabel(
                      scheme.eligibility.overall_status,
                      t
                    )}
                  </span>
                </div>
                <p>{scheme.benefit}</p>
                <small>
                  {t('scheme.sourceLabel')}{' '}
                  <a
                    href={scheme.source_url}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    {scheme.source_url}
                  </a>{' '}
                  | {t('scheme.verifiedLabel')} {scheme.last_verified}
                </small>
              </article>
            ))}
          </section>

          <section className={styles.card}>
            <h2>{t('actionPlan.sections.documents')}</h2>
            <ul>
              {plan.documents.map((doc) => (
                <li key={doc.document}>
                  <strong>{doc.document}</strong> — {doc.required_by.join(', ')}
                </li>
              ))}
            </ul>
          </section>

          <section className={styles.card}>
            <h2>{t('actionPlan.sections.permissions')}</h2>
            {plan.permissions.length === 0 ? (
              <p>{t('actionPlan.noPermissions')}</p>
            ) : (
              plan.permissions.map((perm) => (
                <article key={perm.id} className={styles.itemCard}>
                  <div className={styles.badgeRow}>
                    <strong>{perm.name}</strong>
                    {perm.is_sample && (
                      <span className={styles.sampleBadge}>
                        {t('app.sampleBadge')}
                      </span>
                    )}
                    <span className={styles.statusBadge}>{perm.status}</span>
                  </div>
                  <p>
                    <strong>{t('actionPlan.authorityLabel')}</strong>{' '}
                    {perm.issuing_authority}
                  </p>
                  <small>
                    {t('scheme.sourceLabel')}{' '}
                    <a
                      href={perm.source_url}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      {perm.source_url}
                    </a>{' '}
                    | {t('scheme.verifiedLabel')} {perm.last_verified}
                  </small>
                </article>
              ))
            )}
          </section>

          <section className={styles.card}>
            <h2>{t('actionPlan.sections.steps')}</h2>
            <ol>
              {plan.steps.map((step, idx) => (
                <li key={`${idx}-${step}`}>{step}</li>
              ))}
            </ol>
          </section>
        </>
      )}
    </div>
  );
}
