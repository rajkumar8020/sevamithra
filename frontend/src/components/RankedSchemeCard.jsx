import { useTranslation } from 'react-i18next';
import styles from './RankedSchemeCard.module.css';

export default function RankedSchemeCard({ scheme }) {
  const { t } = useTranslation();
  const scorePercent = Math.round((scheme.score || 0) * 100);
  const levelKey =
    scheme.level === 'central' ? 'scheme.level.central' : 'scheme.level.state';

  return (
    <article className={styles.card}>
      <div className={styles.header}>
        <h3 className={styles.title}>{scheme.name}</h3>
        <div className={styles.badges}>
          {scheme.is_sample && (
            <span className={styles.sampleBadge}>{t('app.sampleBadge')}</span>
          )}
          <span className={styles.levelBadge}>{t(levelKey)}</span>
          <span className={styles.scoreBadge}>
            {t('scheme.score', { score: scorePercent })}
          </span>
        </div>
      </div>

      <p className={styles.benefit}>{scheme.benefit}</p>

      <p className={styles.meta}>
        <strong>{t('scheme.reasonLabel')}</strong> {scheme.reason}
      </p>

      <div className={styles.sourceRow}>
        <span>
          <strong>{t('scheme.sourceLabel')}</strong>{' '}
          <a
            href={scheme.source_url}
            target="_blank"
            rel="noopener noreferrer"
            className={styles.sourceLink}
          >
            {scheme.source_url}
          </a>
        </span>
        <span>
          <strong>{t('scheme.verifiedLabel')}</strong> {scheme.last_verified}
        </span>
      </div>
    </article>
  );
}
