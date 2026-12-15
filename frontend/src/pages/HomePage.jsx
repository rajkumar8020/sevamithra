import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Link } from 'react-router';
import { postChat } from '../api/client';
import RankedSchemeCard from '../components/RankedSchemeCard';
import { useAppContext } from '../hooks/useAppContext';
import { useHealth } from '../hooks/useHealth';
import { getOrCreateSessionId } from '../utils/session';
import styles from './HomePage.module.css';

const CATEGORY_TILES = [
  {
    key: 'farmers',
    labelKey: 'home.categories.farmers',
    promptKey: 'home.categoryPrompts.farmers',
  },
  {
    key: 'students',
    labelKey: 'home.categories.students',
    promptKey: 'home.categoryPrompts.students',
  },
  {
    key: 'women',
    labelKey: 'home.categories.women',
    promptKey: 'home.categoryPrompts.women',
  },
  {
    key: 'seniorCitizens',
    labelKey: 'home.categories.seniorCitizens',
    promptKey: 'home.categoryPrompts.seniorCitizens',
  },
];

export default function HomePage() {
  const { t, i18n } = useTranslation();
  const { status, data } = useHealth();
  const { lastChatResult, setLastChatResult } = useAppContext();

  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');
  const [chatResult, setChatResult] = useState(lastChatResult);

  const statusClass =
    status === 'connected'
      ? `${styles.statusCard} ${styles.statusConnected}`
      : status === 'error'
        ? `${styles.statusCard} ${styles.statusError}`
        : styles.statusCard;

  async function runQuery(rawText) {
    const trimmed = rawText.trim();
    if (!trimmed) {
      setErrorMsg(t('home.emptyQueryError'));
      return;
    }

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

  function handleCategoryClick(promptKey) {
    const preset = t(promptKey);
    setQuery(preset);
    runQuery(preset);
  }

  const matchedIdsParam = (chatResult?.schemes || [])
    .map((item) => item.id)
    .join(',');

  return (
    <div className={styles.container}>
      <section className={styles.hero} aria-labelledby="hero-heading">
        <h1 id="hero-heading" className={styles.heroTitle}>
          {t('home.heroTitle')}
        </h1>
        <p className={styles.heroSubtitle}>{t('home.heroSubtitle')}</p>

        <form className={styles.searchForm} onSubmit={handleSubmit}>
          <label htmlFor="need-query" className={styles.searchLabel}>
            {t('home.searchLabel')}
          </label>
          <div className={styles.searchRow}>
            <input
              id="need-query"
              type="text"
              className={styles.searchInput}
              placeholder={t('home.searchPlaceholder')}
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              aria-describedby="need-query-hint"
            />
            <button
              type="submit"
              className={styles.searchButton}
              disabled={loading}
            >
              {loading ? t('home.searchingButton') : t('home.searchButton')}
            </button>
          </div>
          <p id="need-query-hint" className={styles.searchHint}>
            {t('home.searchHint')}
          </p>
        </form>
      </section>

      {errorMsg && (
        <div role="alert" className={styles.errorBox}>
          {errorMsg}
        </div>
      )}

      {chatResult && (
        <section className={styles.resultsSection} aria-live="polite">
          <div className={styles.replyCard}>
            <h2 className={styles.replyTitle}>{t('home.advisoryReplyTitle')}</h2>
            <p className={styles.replyText}>{chatResult.reply}</p>
          </div>

          <div className={styles.resultsHeader}>
            <h2 className={styles.sectionTitle}>{t('home.resultsTitle')}</h2>
            <div className={styles.actionLinks}>
              <Link to="/results" className={styles.secondaryLink}>
                {t('home.openFullResults')}
              </Link>
              {matchedIdsParam && (
                <Link
                  to={`/checklist?schemes=${encodeURIComponent(matchedIdsParam)}`}
                  className={styles.secondaryLink}
                >
                  {t('home.openChecklist')}
                </Link>
              )}
            </div>
          </div>

          {chatResult.schemes.length === 0 ? (
            <div className={styles.emptyCard}>{t('home.noResults')}</div>
          ) : (
            <div className={styles.schemeList}>
              {chatResult.schemes.map((scheme) => (
                <RankedSchemeCard key={scheme.id} scheme={scheme} />
              ))}
            </div>
          )}
        </section>
      )}

      <section
        className={styles.categoriesSection}
        aria-labelledby="categories-heading"
      >
        <h2 id="categories-heading" className={styles.sectionTitle}>
          {t('home.categoriesTitle')}
        </h2>
        <div className={styles.categoryGrid}>
          {CATEGORY_TILES.map((tile) => (
            <button
              key={tile.key}
              type="button"
              className={styles.categoryCard}
              onClick={() => handleCategoryClick(tile.promptKey)}
            >
              {t(tile.labelKey)}
            </button>
          ))}
        </div>
      </section>

      <section
        className={statusClass}
        aria-live="polite"
        aria-labelledby="health-heading"
      >
        <h2 id="health-heading" className={styles.statusTitle}>
          {t('health.title')}
        </h2>
        <p className={styles.statusText}>
          {status === 'loading' && t('health.loading')}
          {status === 'connected' &&
            t('health.connected', {
              provider: data?.llm_provider ?? 'mock',
              version: data?.version ?? '0.1.0',
            })}
          {status === 'error' && t('health.error')}
        </p>
      </section>
    </div>
  );
}
