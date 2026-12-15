import { useTranslation } from 'react-i18next';
import Icon from './Icon';
import styles from './EligibilityChip.module.css';

function cleanLabel(text) {
  return String(text || '').replace(/^[✓✗?]\s*/, '');
}

export default function EligibilityChip({ status, mode = 'overall' }) {
  const { t } = useTranslation();

  if (mode === 'criterion') {
    if (status === 'met') {
      return (
        <span className={`${styles.chip} ${styles.eligible}`}>
          <Icon name="check" size={18} />
          <span>{cleanLabel(t('schemeDetail.criteriaStatus.met'))}</span>
        </span>
      );
    }
    if (status === 'unmet') {
      return (
        <span className={`${styles.chip} ${styles.unmet}`}>
          <Icon name="close" size={18} />
          <span>{cleanLabel(t('schemeDetail.criteriaStatus.unmet'))}</span>
        </span>
      );
    }
    return (
      <span className={`${styles.chip} ${styles.info}`}>
        <Icon name="question" size={18} />
        <span>{cleanLabel(t('schemeDetail.criteriaStatus.unknown'))}</span>
      </span>
    );
  }

  if (status === 'Likely eligible') {
    return (
      <span className={`${styles.chip} ${styles.eligible}`}>
        <Icon name="check" size={18} />
        <span>{cleanLabel(t('scheme.eligibilityBadge.likely'))}</span>
      </span>
    );
  }
  if (status === 'Not eligible') {
    return (
      <span className={`${styles.chip} ${styles.unmet}`}>
        <Icon name="close" size={18} />
        <span>{cleanLabel(t('scheme.eligibilityBadge.notEligible'))}</span>
      </span>
    );
  }
  if (status === 'More information needed') {
    return (
      <span className={`${styles.chip} ${styles.info}`}>
        <Icon name="question" size={18} />
        <span>{cleanLabel(t('scheme.eligibilityBadge.moreInfo'))}</span>
      </span>
    );
  }
  return null;
}
