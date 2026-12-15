import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { fetchSchemes } from '../api/client';
import Notice from '../components/Notice';
import SchemeCard from '../components/SchemeCard';
import { useAppContext } from '../hooks/useAppContext';
import styles from './ResultsPage.module.css';

export default function ResultsPage() {
  const { t } = useTranslation();
  const { lastChatResult } = useAppContext();

  const [category, setCategory] = useState('');
  const [schemes, setSchemes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState('');

  useEffect(() => {
    let active = true;
    fetchSchemes(category || undefined)
      .then((data) => {
        if (!active) return;
        setSchemes(data);
        setErrorMsg('');
      })
      .catch(() => {
        if (!active) return;
        setErrorMsg(t('results.error'));
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [category, t]);

  function handleCategoryChange(nextCategory) {
    setLoading(true);
    setCategory(nextCategory);
  }

  return (
    <div className={styles.container}>
      <section className={styles.headerCard}>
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
            <option value="agriculture">{t('scheme.category.agriculture')}</option>
            <option value="education">{t('scheme.category.education')}</option>
            <option value="women">{t('scheme.category.women')}</option>
            <option value="senior_citizens">{t('scheme.category.senior_citizens')}</option>
          </select>
        </div>
      </section>

      {lastChatResult?.schemes?.length > 0 && !category && (
        <section className={styles.list} aria-labelledby="matched-heading">
          <h2 id="matched-heading" className={styles.sectionTitle}>
            {t('results.matchedSection')}
          </h2>
          {lastChatResult.schemes.map((item) => (
            <SchemeCard key={item.id} scheme={item} />
          ))}
        </section>
      )}

      <section className={styles.list} aria-labelledby="catalog-heading">
        <h2 id="catalog-heading" className={styles.sectionTitle}>
          {t('results.catalogSection')}
        </h2>

        {loading && (
          <div aria-busy="true" className={styles.list}>
            <span className="sr-only">{t('results.loading')}</span>
            <div className={styles.skeletonCard} />
            <div className={styles.skeletonCard} />
          </div>
        )}

        {errorMsg && (
          <Notice variant="warm" icon="alert" role="alert">
            {errorMsg}
          </Notice>
        )}

        {!loading && !errorMsg && schemes.length === 0 && (
          <div className={styles.emptyCard}>{t('results.empty')}</div>
        )}

        {!loading &&
          !errorMsg &&
          schemes.map((scheme) => (
            <SchemeCard key={scheme.id} scheme={scheme} />
          ))}
      </section>
    </div>
  );
}
