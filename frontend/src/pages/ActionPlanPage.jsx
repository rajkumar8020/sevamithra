import { useCallback, useEffect, useRef, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate, useSearchParams } from 'react-router';
import {
  createActionPlan,
  fetchProfile,
  fetchSchemes,
  getActionPlanPdfUrl,
} from '../api/client';
import Button from '../components/Button';
import EligibilityChip from '../components/EligibilityChip';
import Icon from '../components/Icon';
import Notice from '../components/Notice';
import { useAppContext } from '../hooks/useAppContext';
import { isProfileComplete } from '../utils/profile';
import { getOrCreateSessionId } from '../utils/session';
import {
  getLocalizedDeadline,
  getLocalizedRequiredBy,
  getLocalizedSchemeName,
} from '../utils/schemeI18n';
import styles from './ActionPlanPage.module.css';

export default function ActionPlanPage() {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const { lastChatResult } = useAppContext();
  const querySchemeIds = searchParams.get('schemes');
  const autoGenerate = searchParams.get('autoGenerate') === '1';

  const [schemes, setSchemes] = useState([]);
  const [filterText, setFilterText] = useState('');
  const [selectedIds, setSelectedIds] = useState(() => {
    if (querySchemeIds) {
      return querySchemeIds
        .split(',')
        .map((s) => s.trim())
        .filter(Boolean);
    }
    return lastChatResult?.schemes?.length
      ? lastChatResult.schemes.map((s) => s.id)
      : [];
  });
  const [plan, setPlan] = useState(null);
  const [loadingSchemes, setLoadingSchemes] = useState(true);
  const [profileState, setProfileState] = useState('checking');
  const [generating, setGenerating] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');
  const autoTriggeredRef = useRef(false);

  const buildOnboardingUrl = useCallback(
    (ids) => {
      const targetIds = ids && ids.length > 0 ? ids : selectedIds;
      const params = new URLSearchParams();
      if (targetIds.length > 0) {
        params.set('schemes', targetIds.join(','));
      }
      params.set('autoGenerate', '1');
      const returnTarget = `/action-plan?${params.toString()}`;
      return `/onboarding?returnTo=${encodeURIComponent(returnTarget)}`;
    },
    [selectedIds]
  );

  useEffect(() => {
    let active = true;
    const sessionId = getOrCreateSessionId();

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

    fetchProfile(sessionId)
      .then((data) => {
        if (!active) return;
        setProfileState(isProfileComplete(data) ? 'complete' : 'incomplete');
      })
      .catch((err) => {
        if (!active) return;
        if (err?.response?.status === 404) {
          setProfileState('incomplete');
        } else {
          setProfileState('unavailable');
        }
      });

    return () => {
      active = false;
    };
  }, [t]);

  const chatNeed = lastChatResult?.need || null;

  const generateNow = useCallback(
    async (idsToUse) => {
      setGenerating(true);
      setErrorMsg('');
      try {
        const created = await createActionPlan({
          sessionId: getOrCreateSessionId(),
          schemeIds: idsToUse,
          language: i18n.language,
          need: chatNeed,
        });
        setPlan(created);
      } catch {
        setErrorMsg(t('actionPlan.error'));
      } finally {
        setGenerating(false);
      }
    },
    [chatNeed, i18n.language, t]
  );

  useEffect(() => {
    if (
      autoGenerate &&
      !loadingSchemes &&
      profileState === 'complete' &&
      selectedIds.length > 0 &&
      !autoTriggeredRef.current
    ) {
      autoTriggeredRef.current = true;
      const nextParams = new URLSearchParams(searchParams);
      nextParams.delete('autoGenerate');
      setSearchParams(nextParams, { replace: true });
      generateNow(selectedIds);
    }
  }, [
    autoGenerate,
    generateNow,
    loadingSchemes,
    profileState,
    searchParams,
    selectedIds,
    setSearchParams,
  ]);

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

    if (profileState === 'incomplete') {
      navigate(buildOnboardingUrl(selectedIds));
      return;
    }

    if (profileState === 'checking') {
      try {
        const data = await fetchProfile(getOrCreateSessionId());
        if (!isProfileComplete(data)) {
          setProfileState('incomplete');
          navigate(buildOnboardingUrl(selectedIds));
          return;
        }
        setProfileState('complete');
      } catch (err) {
        if (err?.response?.status === 404) {
          setProfileState('incomplete');
          navigate(buildOnboardingUrl(selectedIds));
          return;
        }
      }
    }

    await generateNow(selectedIds);
  }

  return (
    <div className={styles.container}>
      <section className={styles.card}>
        <h1 className={styles.title}>{t('actionPlan.title')}</h1>
        <p className={styles.subtitle}>{t('actionPlan.subtitle')}</p>
      </section>

      {profileState === 'incomplete' && (
        <Notice variant="warm" icon="info" role="status">
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '12px', alignItems: 'center' }}>
            <span>{t('actionPlan.profileRequiredNotice')}</span>
            <Button variant="secondary" to={buildOnboardingUrl(selectedIds)}>
              {t('actionPlan.completeProfileButton')}
            </Button>
          </div>
        </Notice>
      )}

      <div className={styles.layoutGrid}>
        <div className={styles.mainCol}>
          <section className={styles.card}>
            {loadingSchemes ? (
              <p style={{ margin: 0 }}>{t('actionPlan.loading')}</p>
            ) : (
              <>
                <h2 className={styles.subHeading}>
                  <Icon name="book" size={22} />
                  <span>{t('actionPlan.selectSchemes')}</span>
                </h2>
                <input
                  type="search"
                  className={styles.filterInput}
                  aria-label={t('results.searchLabel', 'Search by keyword')}
                  placeholder={t(
                    'results.searchPlaceholder',
                    'Filter schemes by name or topic...'
                  )}
                  value={filterText}
                  onChange={(e) => setFilterText(e.target.value)}
                />
                <div className={styles.schemeGrid}>
                  {[...schemes]
                    .sort((a, b) => {
                      const aSel = selectedIds.includes(a.id) ? 0 : 1;
                      const bSel = selectedIds.includes(b.id) ? 0 : 1;
                      return aSel - bSel;
                    })
                    .filter((scheme) => {
                      const q = filterText.trim().toLowerCase();
                      if (!q) return true;
                      return `${scheme.name} ${scheme.name_te || ''} ${scheme.name_hi || ''} ${scheme.category}`
                        .toLowerCase()
                        .includes(q);
                    })
                    .map((scheme) => (
                      <label key={scheme.id} className={styles.schemeOption}>
                        <input
                          type="checkbox"
                          checked={selectedIds.includes(scheme.id)}
                          onChange={() => toggleScheme(scheme.id)}
                        />
                        <span>{getLocalizedSchemeName(scheme, i18n.language)}</span>
                      </label>
                    ))}
                </div>
              </>
            )}
          </section>

          {errorMsg && (
            <Notice variant="warm" icon="alert" role="alert">
              {errorMsg}
            </Notice>
          )}

          {plan && (
            <>
              <section className={styles.card}>
                <h2 className={styles.subHeading}>
                  <Icon name="shield" size={22} />
                  <span>{t('actionPlan.sections.schemes')}</span>
                </h2>
                {plan.schemes.map((scheme) => (
                  <article key={scheme.id} className={styles.itemCard}>
                    <div className={styles.badgeRow}>
                      <strong>{getLocalizedSchemeName(scheme, i18n.language)}</strong>
                      {scheme.is_sample && (
                        <span className={styles.sampleBadge}>
                          {t('app.sampleBadge')}
                        </span>
                      )}
                      <EligibilityChip
                        status={scheme.eligibility.overall_status}
                        mode="overall"
                      />
                    </div>
                    <p style={{ margin: 0 }}>{scheme.benefit}</p>
                    <small style={{ fontSize: '1rem' }}>
                      {t('scheme.sourceLabel')}{' '}
                      <a
                        href={scheme.source_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className={styles.sourceLink}
                      >
                        <span>{scheme.source_url}</span>
                        <Icon name="external" size={16} />
                      </a>{' '}
                      | {t('scheme.verifiedLabel')} {scheme.last_verified}
                      {scheme.deadlines && (
                        <>
                          {' '}
                          | {t('scheme.lastDateLabel')}{' '}
                          {getLocalizedDeadline(scheme.deadlines, t)}
                        </>
                      )}
                    </small>
                  </article>
                ))}
              </section>

              <section className={styles.card}>
                <h2 className={styles.subHeading}>
                  <Icon name="document" size={22} />
                  <span>{t('actionPlan.sections.documents')}</span>
                </h2>
                <ul className={styles.listItems}>
                  {plan.documents.map((doc) => (
                    <li key={doc.document}>
                      <strong>{doc.document}</strong> —{' '}
                      {getLocalizedRequiredBy(
                        doc,
                        i18n.language,
                        Object.fromEntries([
                          ...schemes.map((s) => [s.id, s]),
                          ...(plan?.schemes || []).map((s) => [s.id, s]),
                        ])
                      ).join(', ')}
                    </li>
                  ))}
                </ul>
              </section>

              <section className={styles.card}>
                <h2 className={styles.subHeading}>
                  <Icon name="info" size={22} />
                  <span>{t('actionPlan.sections.permissions')}</span>
                </h2>
                {plan.permissions.length === 0 ? (
                  <p style={{ margin: 0 }}>{t('actionPlan.noPermissions')}</p>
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
                      <p style={{ margin: 0 }}>
                        <strong>{t('actionPlan.authorityLabel')}</strong>{' '}
                        {perm.issuing_authority}
                      </p>
                      <small style={{ fontSize: '1rem' }}>
                        {t('scheme.sourceLabel')}{' '}
                        <a
                          href={perm.source_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className={styles.sourceLink}
                        >
                          <span>{perm.source_url}</span>
                          <Icon name="external" size={16} />
                        </a>{' '}
                        | {t('scheme.verifiedLabel')} {perm.last_verified}
                      </small>
                    </article>
                  ))
                )}
              </section>

              <section className={styles.card}>
                <h2 className={styles.subHeading}>
                  <Icon name="check" size={22} />
                  <span>{t('actionPlan.sections.steps')}</span>
                </h2>
                <ol className={styles.listItems}>
                  {plan.steps.map((step, idx) => (
                    <li key={`${idx}-${step}`}>{step}</li>
                  ))}
                </ol>
              </section>
            </>
          )}
        </div>

        <aside className={styles.stickyCol}>
          <section className={styles.summaryCard}>
            <h2 className={styles.subHeading}>{t('schemeDetail.summaryTitle')}</h2>
            <Button
              variant="primary"
              onClick={handleGenerate}
              disabled={generating || loadingSchemes}
            >
              {generating
                ? t('actionPlan.generatingButton')
                : t('actionPlan.generateButton')}
            </Button>

            {plan && (
              <Button
                variant="secondary"
                href={getActionPlanPdfUrl(plan.id)}
                target="_blank"
                rel="noopener noreferrer"
              >
                <Icon name="download" size={20} />
                <span>{t('actionPlan.downloadPdfButton')}</span>
              </Button>
            )}

            <Button
              variant="secondary"
              to={
                selectedIds.length > 0
                  ? `/checklist?schemes=${encodeURIComponent(selectedIds.join(','))}`
                  : '/checklist'
              }
            >
              <Icon name="checklist" size={20} />
              <span>{t('checklist.viewButton', 'View Checklist')}</span>
            </Button>
          </section>
        </aside>
      </div>
    </div>
  );
}
