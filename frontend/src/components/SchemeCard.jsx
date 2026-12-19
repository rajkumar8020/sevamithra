import { useTranslation } from 'react-i18next';
import { Link, useLocation } from 'react-router';
import Button from './Button';
import EligibilityChip from './EligibilityChip';
import Icon from './Icon';
import {
  getLocalizedDeadline,
  getLocalizedSchemeName,
} from '../utils/schemeI18n';
import styles from './SchemeCard.module.css';

export default function SchemeCard({ scheme }) {
  const { t, i18n } = useTranslation();
  const location = useLocation();
  const fromPath = `${location.pathname}${location.search}`;
  const hasScore = typeof scheme.score === 'number';
  const scorePercent = Math.max(0, Math.min(100, Math.round((scheme.score || 0) * 100)));
  const levelKey =
    scheme.level === 'central' ? 'scheme.level.central' : 'scheme.level.state';

  return (
    <article className={styles.card}>
      <div className={styles.header}>
        <h3 className={styles.title}>
          <Link
            to={`/schemes/${scheme.id}`}
            state={{ from: fromPath }}
            style={{ color: 'inherit', textDecoration: 'none' }}
          >
            {getLocalizedSchemeName(scheme, i18n.language)}
          </Link>
        </h3>
        <div className={styles.badges}>
          {scheme.is_sample && (
            <span className={styles.sampleBadge}>{t('app.sampleBadge')}</span>
          )}
          <span className={styles.levelBadge}>{t(levelKey)}</span>
          {scheme.eligibility_status && (
            <EligibilityChip status={scheme.eligibility_status} mode="overall" />
          )}
        </div>
      </div>

      <p className={styles.benefit}>{scheme.benefit}</p>

      {hasScore && (
        <div className={styles.relevanceRow}>
          <span className={styles.relevanceLabel}>
            {t('scheme.score', { score: scorePercent })}
          </span>
          <div
            className={styles.barTrack}
            role="progressbar"
            aria-valuenow={scorePercent}
            aria-valuemin={0}
            aria-valuemax={100}
            aria-label={t('scheme.score', { score: scorePercent })}
          >
            <div
              className={styles.barFill}
              style={{ width: `${scorePercent}%` }}
            />
          </div>
        </div>
      )}

      {scheme.reason && (
        <p className={styles.reason}>
          <strong>{t('scheme.reasonLabel')}</strong> {scheme.reason}
        </p>
      )}

      <div className={styles.footerRow}>
        <div className={styles.sourceMeta}>
          <span className={styles.metaChip}>
            <strong>{t('scheme.sourceLabel')}</strong>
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
          <span className={styles.metaChip}>
            <strong>{t('scheme.verifiedLabel')}</strong>
            <span>{scheme.last_verified}</span>
          </span>
          {scheme.deadlines && (
            <span className={styles.metaChip}>
              <strong>{t('scheme.lastDateLabel')}</strong>
              <span>{getLocalizedDeadline(scheme.deadlines, t)}</span>
            </span>
          )}
        </div>

        <Button
          variant="primary"
          to={`/schemes/${scheme.id}`}
          state={{ from: fromPath }}
        >
          {t('scheme.viewDetails')}
        </Button>
      </div>
    </article>
  );
}
