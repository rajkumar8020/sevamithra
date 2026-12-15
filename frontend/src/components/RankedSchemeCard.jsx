import { useTranslation } from 'react-i18next';
import { Link } from 'react-router';
import styles from './RankedSchemeCard.module.css';

function getEligibilityBadge(status, t) {
  if (status === 'Likely eligible') {
    return {
      text: t('scheme.eligibilityBadge.likely'),
      className: styles.eligLikely,
    };
  }
  if (status === 'Not eligible') {
    return {
      text: t('scheme.eligibilityBadge.notEligible'),
      className: styles.eligNot,
    };
  }
  if (status === 'More information needed') {
    return {
      text: t('scheme.eligibilityBadge.moreInfo'),
      className: styles.eligInfo,
    };
  }
  return null;
}

export default function RankedSchemeCard({ scheme }) {
  const { t } = useTranslation();
  const hasScore = typeof scheme.score === 'number';
  const scorePercent = Math.round((scheme.score || 0) * 100);
  const levelKey =
    scheme.level === 'central' ? 'scheme.level.central' : 'scheme.level.state';
  const eligBadge = getEligibilityBadge(scheme.eligibility_status, t);

  return (
    <article className={styles.card}>
      <div className={styles.header}>
        <h3 className={styles.title}>{scheme.name}</h3>
        <div className={styles.badges}>
          {scheme.is_sample && (
            <span className={styles.sampleBadge}>{t('app.sampleBadge')}</span>
          )}
          <span className={styles.levelBadge}>{t(levelKey)}</span>
          {hasScore && (
            <span className={styles.scoreBadge}>
              {t('scheme.score', { score: scorePercent })}
            </span>
          )}
          {eligBadge && (
            <span className={eligBadge.className}>{eligBadge.text}</span>
          )}
        </div>
      </div>

      <p className={styles.benefit}>{scheme.benefit}</p>

      {scheme.reason && (
        <p className={styles.meta}>
          <strong>{t('scheme.reasonLabel')}</strong> {scheme.reason}
        </p>
      )}

      <div className={styles.sourceRow}>
        <div className={styles.sourceDetails}>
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

        <Link to={`/schemes/${scheme.id}`} className={styles.detailLink}>
          {t('scheme.viewDetails')}
        </Link>
      </div>
    </article>
  );
}
