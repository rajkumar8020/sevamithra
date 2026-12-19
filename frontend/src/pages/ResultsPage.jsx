import { useCallback, useEffect, useRef, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useSearchParams } from 'react-router';
import { fetchSchemes, postChat } from '../api/client';
import Button from '../components/Button';
import Icon from '../components/Icon';
import Notice from '../components/Notice';
import SchemeCard from '../components/SchemeCard';
import { useAppContext } from '../hooks/useAppContext';
import { getOrCreateSessionId } from '../utils/session';
import styles from './ResultsPage.module.css';

export default function ResultsPage() {
  const { t, i18n } = useTranslation();
  const [searchParams, setSearchParams] = useSearchParams();
  const { lastChatResult, setLastChatResult } = useAppContext();

  const category = searchParams.get('category') || '';
  const queryParam = searchParams.get('q') || '';

  const [needInput, setNeedInput] = useState(
    () => queryParam || lastChatResult?.need || ''
  );
  const [chatResult, setChatResult] = useState(() =>
    !category && (queryParam ? lastChatResult?.need === queryParam : true)
      ? lastChatResult
      : null
  );
  const [searching, setSearching] = useState(false);
  const [searchError, setSearchError] = useState('');

  const [schemes, setSchemes] = useState([]);
  const [loadingCatalog, setLoadingCatalog] = useState(true);
  const [catalogError, setCatalogError] = useState('');
  const lastFetchedQueryRef = useRef(
    queryParam && lastChatResult?.need === queryParam ? queryParam : ''
  );

  useEffect(() => {
    let active = true;
    fetchSchemes(category || undefined)
      .then((data) => {
        if (!active) return;
        setSchemes(data);
        setCatalogError('');
      })
      .catch(() => {
        if (!active) return;
        setCatalogError(t('results.error'));
      })
      .finally(() => {
        if (active) setLoadingCatalog(false);
      });

    return () => {
      active = false;
    };
  }, [category, t]);

  const executeChatSearch = useCallback(
    async (rawText) => {
      const trimmed = rawText.trim();
      if (!trimmed) {
        setSearchError(t('home.emptyQueryError'));
        return;
      }

      setSearching(true);
      setSearchError('');
      try {
        const response = await postChat({
          sessionId: getOrCreateSessionId(),
          message: trimmed,
          language: i18n.language,
        });
        setChatResult(response);
        setLastChatResult(response);
      } catch {
        setSearchError(t('home.chatError'));
      } finally {
        setSearching(false);
      }
    },
    [i18n.language, setLastChatResult, t]
  );

  useEffect(() => {
    if (
      !queryParam ||
      lastFetchedQueryRef.current === queryParam ||
      (lastChatResult && lastChatResult.need === queryParam)
    ) {
      return undefined;
    }
    lastFetchedQueryRef.current = queryParam;
    let active = true;
    postChat({
      sessionId: getOrCreateSessionId(),
      message: queryParam,
      language: i18n.language,
    })
      .then((response) => {
        if (!active) return;
        setChatResult(response);
        setLastChatResult(response);
      })
      .catch(() => {
        if (!active) return;
        setSearchError(t('home.chatError'));
      });

    return () => {
      active = false;
    };
  }, [i18n.language, lastChatResult, queryParam, setLastChatResult, t]);

  function handleSearchSubmit(event) {
    event.preventDefault();
    const trimmed = needInput.trim();
    if (!trimmed) {
      setSearchError(t('home.emptyQueryError'));
      return;
    }
    lastFetchedQueryRef.current = trimmed;
    setSearchParams({ q: trimmed });
    executeChatSearch(trimmed);
  }

  function handleCategoryChange(nextCategory) {
    setLoadingCatalog(true);
    setChatResult(null);
    setSearchError('');
    if (nextCategory) {
      setSearchParams({ category: nextCategory });
    } else {
      setSearchParams({});
    }
  }

  function handleClearSearch() {
    setNeedInput('');
    setChatResult(null);
    setLastChatResult(null);
    setSearchError('');
    setSearchParams({});
  }

  const showChatResults = !category && Boolean(chatResult);
  const matchedIdsParam = (chatResult?.schemes || [])
    .map((item) => item.id)
    .join(',');
  const hasSampleScheme = (chatResult?.schemes || []).some((s) => s.is_sample);
  const topScheme = (chatResult?.schemes || [])[0];

  return (
    <div className={styles.container}>
      <section className={styles.headerCard}>
        <div className={styles.headerTop}>
          <div>
            <h1 className={styles.title}>{t('results.title')}</h1>
            <p className={styles.subtitle}>{t('results.subtitle')}</p>
          </div>

          <div className={styles.filterGroup}>
            <label htmlFor="category-filter" className={styles.filterLabel}>
              {t('results.filterLabel')}
            </label>
            <select
              id="category-filter"
              className={styles.select}
              value={category}
              onChange={(e) => handleCategoryChange(e.target.value)}
            >
              <option value="">{t('scheme.category.all')}</option>
              <option value="agriculture">
                {t('scheme.category.agriculture')}
              </option>
              <option value="education">{t('scheme.category.education')}</option>
              <option value="employment">
                {t('scheme.category.employment')}
              </option>
              <option value="women">{t('scheme.category.women')}</option>
              <option value="health">{t('scheme.category.health')}</option>
              <option value="housing">{t('scheme.category.housing')}</option>
              <option value="finance">{t('scheme.category.finance')}</option>
              <option value="senior_citizens">
                {t('scheme.category.senior_citizens')}
              </option>
            </select>
          </div>
        </div>

        <form className={styles.searchForm} onSubmit={handleSearchSubmit}>
          <label htmlFor="need-query" className={styles.filterLabel}>
            {t('home.searchLabel')}
          </label>
          <div className={styles.searchBar}>
            <input
              id="need-query"
              type="text"
              className={styles.searchInput}
              placeholder={t('home.searchPlaceholder')}
              value={needInput}
              onChange={(e) => setNeedInput(e.target.value)}
              aria-describedby="need-query-hint"
            />
            <button
              type="submit"
              className={styles.submitBtn}
              disabled={searching}
              data-primary-action="true"
            >
              <Icon name="search" size={20} />
              <span>
                {searching ? t('home.searchingButton') : t('home.searchButton')}
              </span>
            </button>
          </div>
          <p id="need-query-hint" className={styles.hint}>
            {t('home.searchHint')}
          </p>
        </form>
      </section>

      {searchError && (
        <Notice variant="warm" icon="alert" role="alert">
          <div className={styles.errorRow}>
            <p style={{ margin: 0 }}>{searchError}</p>
            {needInput.trim() && (
              <Button
                variant="secondary"
                onClick={() => executeChatSearch(needInput)}
              >
                {t('app.retryButton')}
              </Button>
            )}
          </div>
        </Notice>
      )}

      {searching && (
        <section className={styles.list} aria-busy="true">
          <span className="sr-only">{t('results.loading')}</span>
          <div className={styles.skeletonCard} />
          <div className={styles.skeletonCard} />
        </section>
      )}

      {!searching && showChatResults && (
        <section className={styles.list} aria-live="polite">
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
                  <span>{t(`scheme.category.${topScheme.category}`, topScheme.category)}</span>
                </span>
              </div>
            )}
          </article>

          <div className={styles.resultsHeader}>
            <h2 className={styles.sectionTitle}>
              {t('home.resultsTitle')} ({chatResult.schemes.length})
            </h2>
            <div className={styles.actionLinks}>
              <Button variant="secondary" onClick={handleClearSearch}>
                {t('results.clearSearch', 'Browse all schemes')}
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
              <p style={{ margin: 0 }}>{t('home.noResults')}</p>
              <Button variant="secondary" onClick={handleClearSearch}>
                {t('results.clearSearch', 'Browse all schemes')}
              </Button>
            </div>
          ) : (
            chatResult.schemes.map((item) => (
              <SchemeCard key={item.id} scheme={item} />
            ))
          )}
        </section>
      )}

      {!showChatResults && (
        <section className={styles.list} aria-labelledby="catalog-heading">
          <h2 id="catalog-heading" className={styles.sectionTitle}>
            {category
              ? `${t(`scheme.category.${category}`, category)} (${schemes.length})`
              : `${t('results.catalogSection')} (${schemes.length})`}
          </h2>

          {loadingCatalog && (
            <div aria-busy="true" className={styles.list}>
              <span className="sr-only">{t('results.loading')}</span>
              <div className={styles.skeletonCard} />
              <div className={styles.skeletonCard} />
            </div>
          )}

          {catalogError && (
            <Notice variant="warm" icon="alert" role="alert">
              {catalogError}
            </Notice>
          )}

          {!loadingCatalog && !catalogError && schemes.length === 0 && (
            <div className={styles.emptyCard}>{t('results.empty')}</div>
          )}

          {!loadingCatalog &&
            !catalogError &&
            schemes.map((scheme) => (
              <SchemeCard key={scheme.id} scheme={scheme} />
            ))}
        </section>
      )}
    </div>
  );
}
