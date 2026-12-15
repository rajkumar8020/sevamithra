import { useTranslation } from 'react-i18next';
import { useHealth } from '../hooks/useHealth';
import styles from './HomePage.module.css';

const CATEGORY_KEYS = [
  'home.categories.farmers',
  'home.categories.students',
  'home.categories.women',
  'home.categories.seniorCitizens',
];

export default function HomePage() {
  const { t } = useTranslation();
  const { status, data } = useHealth();

  const statusClass =
    status === 'connected'
      ? `${styles.statusCard} ${styles.statusConnected}`
      : status === 'error'
        ? `${styles.statusCard} ${styles.statusError}`
        : styles.statusCard;

  return (
    <div className={styles.container}>
      <section className={styles.hero} aria-labelledby="hero-heading">
        <h1 id="hero-heading" className={styles.heroTitle}>
          {t('home.heroTitle')}
        </h1>
        <p className={styles.heroSubtitle}>{t('home.heroSubtitle')}</p>

        <div className={styles.searchGroup}>
          <label htmlFor="need-query" className={styles.searchLabel}>
            {t('home.searchLabel')}
          </label>
          <input
            id="need-query"
            type="text"
            className={styles.searchInput}
            placeholder={t('home.searchPlaceholder')}
            readOnly
            aria-describedby="need-query-hint"
          />
          <p id="need-query-hint" className={styles.searchHint}>
            {t('home.searchHint')}
          </p>
        </div>
      </section>

      <section
        className={styles.categoriesSection}
        aria-labelledby="categories-heading"
      >
        <h2 id="categories-heading" className={styles.sectionTitle}>
          {t('home.categoriesTitle')}
        </h2>
        <div className={styles.categoryGrid}>
          {CATEGORY_KEYS.map((key) => (
            <div key={key} className={styles.categoryCard}>
              {t(key)}
            </div>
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
