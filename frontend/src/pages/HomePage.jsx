import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { postChat } from '../api/client';
import Button from '../components/Button';
import CategoryTile from '../components/CategoryTile';
import Hero from '../components/Hero';
import Icon from '../components/Icon';
import Notice from '../components/Notice';
import RankedSchemeCard from '../components/RankedSchemeCard';
import FeatureHighlights from '../components/ui/FeatureHighlights';
import FaqAccordion from '../components/ui/FaqAccordion';
import { useAppContext } from '../hooks/useAppContext';
import { getOrCreateSessionId } from '../utils/session';
import styles from './HomePage.module.css';

const CATEGORY_TILES = [
  {
    key: 'farmers',
    icon: 'farmer',
    labelKey: 'home.categories.farmers',
    descKey: 'home.categoryDescriptions.farmers',
    promptKey: 'home.categoryPrompts.farmers',
  },
  {
    key: 'students',
    icon: 'student',
    labelKey: 'home.categories.students',
    descKey: 'home.categoryDescriptions.students',
    promptKey: 'home.categoryPrompts.students',
  },
  {
    key: 'women',
    icon: 'women',
    labelKey: 'home.categories.women',
    descKey: 'home.categoryDescriptions.women',
    promptKey: 'home.categoryPrompts.women',
  },
  {
    key: 'seniorCitizens',
    icon: 'senior',
    labelKey: 'home.categories.seniorCitizens',
    descKey: 'home.categoryDescriptions.seniorCitizens',
    promptKey: 'home.categoryPrompts.seniorCitizens',
  },
];

const HOW_STEPS = [
  { num: '1', titleKey: 'home.steps.describeTitle', bodyKey: 'home.steps.describeBody' },
  { num: '2', titleKey: 'home.steps.checkTitle', bodyKey: 'home.steps.checkBody' },
  { num: '3', titleKey: 'home.steps.planTitle', bodyKey: 'home.steps.planBody' },
];

const TRUST_ITEMS = [
  {
    icon: 'book',
    titleKey: 'home.trust.sourceTitle',
    bodyKey: 'home.trust.sourceBody',
    titleFallback: 'Source-backed',
    bodyFallback: 'Every scheme cites an official source URL and verification date.',
  },
  {
    icon: 'shield',
    titleKey: 'home.trust.privateTitle',
    bodyKey: 'home.trust.privateBody',
    titleFallback: 'Private by design',
    bodyFallback: 'No Aadhaar, PAN, or bank numbers are ever collected or stored.',
  },
  {
    icon: 'info',
    titleKey: 'home.trust.advisoryTitle',
    bodyKey: 'home.trust.advisoryBody',
    titleFallback: 'Advisory only',
    bodyFallback: 'Clear guidance and checklists—never automated submissions.',
  },
  {
    icon: 'globe',
    titleKey: 'home.trust.languagesTitle',
    bodyKey: 'home.trust.languagesBody',
    titleFallback: 'Three languages',
    bodyFallback: 'Full citizen experience and PDFs in English, Telugu, and Hindi.',
  },
];

export default function HomePage() {
  const { t, i18n } = useTranslation();
  const { lastChatResult, setLastChatResult } = useAppContext();

  const [query, setQuery] = useState('');
  const [lastAttemptedQuery, setLastAttemptedQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');
  const [chatResult, setChatResult] = useState(lastChatResult);

  async function runQuery(rawText) {
    const trimmed = rawText.trim();
    if (!trimmed) {
      setErrorMsg(t('home.emptyQueryError'));
      return;
    }

    setLastAttemptedQuery(trimmed);
    setLoading(true);
    setErrorMsg('');
    try {
      const response = await postChat({
        sessionId: getOrCreateSessionId(),
        message: trimmed,
        language: i18n.language,
      });
      setChatResult(response);
      setLastChatResult(response);
    } catch {
      setErrorMsg(t('home.chatError'));
    } finally {
      setLoading(false);
    }
  }

  function handleSubmit(event) {
    event.preventDefault();
    runQuery(query);
  }

  function handleSelectPreset(presetText) {
    setQuery(presetText);
    runQuery(presetText);
  }

  const matchedIdsParam = (chatResult?.schemes || [])
    .map((item) => item.id)
    .join(',');

  const hasSampleScheme = (chatResult?.schemes || []).some((s) => s.is_sample);
  const topScheme = (chatResult?.schemes || [])[0];

  return (
    <div className={styles.container}>
      <Hero
        query={query}
        onQueryChange={setQuery}
        onSubmit={handleSubmit}
        onSelectExample={handleSelectPreset}
        loading={loading}
      />

      {errorMsg && (
        <div className={styles.resultsBand}>
          <Notice variant="warm" icon="alert" role="alert">
            <p style={{ margin: 0 }}>{errorMsg}</p>
            {lastAttemptedQuery && (
              <div className={styles.errorActions}>
                <Button
                  variant="secondary"
                  onClick={() => runQuery(lastAttemptedQuery)}
                >
                  {t('app.retryButton')}
                </Button>
              </div>
            )}
          </Notice>
        </div>
      )}

      {loading && (
        <section className={styles.resultsBand} aria-busy="true">
          <div className={styles.skeletonCard} />
          <div className={styles.skeletonCard} />
        </section>
      )}

      {!loading && chatResult && (
        <section className={styles.resultsBand} aria-live="polite">
          <article className={styles.advisoryPanel}>
            <div className={styles.advisoryHeader}>
              <h2 className={styles.advisoryTitle}>
                <Icon name="sparkle" size={20} />
                <span>{t('home.advisoryReplyTitle')}</span>
              </h2>
              {hasSampleScheme && (
                <span className={styles.sampleChip}>
                  {t('home.advisoryChip', 'Advisory')}
                </span>
              )}
            </div>

            <div className={styles.advisoryBody}>
              <p style={{ margin: 0 }}>{chatResult.reply}</p>
            </div>

            {topScheme && (
              <div className={styles.advisoryFooter}>
                <span className={styles.metaChip}>
                  <strong>{t('home.resultsTitle')}</strong>
                  <span>{chatResult.schemes.length}</span>
                </span>
                <span className={styles.metaChip}>
                  <strong>{t('results.categoryLabel')}</strong>
                  <span>{topScheme.category}</span>
                </span>
              </div>
            )}
          </article>

          <div className={styles.resultsHeader}>
            <h2 className={styles.sectionTitle}>{t('home.resultsTitle')}</h2>
            <div className={styles.actionLinks}>
              <Button variant="secondary" to="/results">
                {t('home.openFullResults')}
              </Button>
              {matchedIdsParam && (
                <>
                  <Button
                    variant="secondary"
                    to={`/checklist?schemes=${encodeURIComponent(matchedIdsParam)}`}
                  >
                    {t('home.openChecklist')}
                  </Button>
                  <Button
                    variant="primary"
                    to={`/action-plan?schemes=${encodeURIComponent(matchedIdsParam)}`}
                  >
                    {t('home.buildPlanButton', 'View step-by-step plan')}
                  </Button>
                </>
              )}
            </div>
          </div>

          {chatResult.schemes.length === 0 ? (
            <div className={styles.emptyCard}>
              <svg
                width="72"
                height="72"
                viewBox="0 0 72 72"
                fill="none"
                aria-hidden="true"
              >
                <circle cx="36" cy="36" r="34" fill="#D1E8E2" />
                <circle
                  cx="33"
                  cy="33"
                  r="13"
                  stroke="#116466"
                  strokeWidth="3"
                  fill="#FFFFFF"
                />
                <path
                  d="m43 43 10 10"
                  stroke="#116466"
                  strokeWidth="3"
                  strokeLinecap="round"
                />
              </svg>
              <p style={{ margin: 0 }}>{t('home.noResults')}</p>
              <Button variant="secondary" to="/results">
                {t('home.openFullResults')}
              </Button>
            </div>
          ) : (
            <div className={styles.schemeList}>
              {chatResult.schemes.map((scheme) => (
                <RankedSchemeCard key={scheme.id} scheme={scheme} />
              ))}
            </div>
          )}
        </section>
      )}

      <FeatureHighlights />

      <section
        className={styles.bandWhite}
        aria-labelledby="categories-heading"
      >
        <div className={styles.bandInner}>
          <div className={styles.sectionHeader}>
            <p className="eyebrow">{t('home.categoriesTitle')}</p>
            <h2 id="categories-heading" className={styles.sectionTitle}>
              {t('home.categoriesTitle')}
            </h2>
          </div>
          <div className={styles.categoryGrid}>
            {CATEGORY_TILES.map((tile) => (
              <CategoryTile
                key={tile.key}
                icon={tile.icon}
                title={t(tile.labelKey)}
                description={t(tile.descKey)}
                onClick={() => handleSelectPreset(t(tile.promptKey))}
              />
            ))}
          </div>
        </div>
      </section>

      <section className={styles.bandMist} aria-labelledby="how-heading">
        <div className={styles.bandInner}>
          <div className={styles.sectionHeader}>
            <p className="eyebrow">{t('home.howItWorksTitle')}</p>
            <h2 id="how-heading" className={styles.sectionTitle}>
              {t('home.howItWorksTitle')}
            </h2>
          </div>
          <div className={styles.stepsRow}>
            {HOW_STEPS.map((step) => (
              <article key={step.num} className={styles.stepCard}>
                <span className={styles.stepNumber}>{step.num}</span>
                <h3 className={styles.cardTitle}>{t(step.titleKey)}</h3>
                <p className={styles.cardBody}>{t(step.bodyKey)}</p>
              </article>
            ))}
          </div>
        </div>
      </section>

      <FaqAccordion />

      <section className={styles.bandInk} aria-labelledby="trust-heading">
        <div className={styles.bandInner}>
          <div className={styles.sectionHeader}>
            <p className={styles.eyebrowLight}>{t('home.trustTitle')}</p>
            <h2 id="trust-heading" className={styles.sectionTitleLight}>
              {t('home.trustTitle')}
            </h2>
          </div>
          <div className={styles.trustGrid}>
            {TRUST_ITEMS.map((item) => (
              <article key={item.titleKey} className={styles.trustCard}>
                <span className={styles.trustIcon}>
                  <Icon name={item.icon} size={24} />
                </span>
                <h3 className={styles.trustTitle}>
                  {t(item.titleKey, item.titleFallback)}
                </h3>
                <p className={styles.trustBody}>
                  {t(item.bodyKey, item.bodyFallback)}
                </p>
              </article>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
