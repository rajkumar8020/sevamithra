import { useTranslation } from 'react-i18next';
import Icon from '../Icon';
import { evaluatePassword } from './passwordPolicy';
import styles from './PasswordStrength.module.css';

export default function PasswordStrength({ password }) {
  const { t } = useTranslation();
  const { hasLength, hasLetter, hasNumber, level, segments } =
    evaluatePassword(password);

  const labelMap = {
    weak: t('admin.strengthWeak', 'Weak'),
    fair: t('admin.strengthFair', 'Fair'),
    good: t('admin.strengthGood', 'Good'),
    strong: t('admin.strengthStrong', 'Strong'),
  };

  const rules = [
    {
      id: 'len',
      met: hasLength,
      text: t('admin.ruleLength', 'At least 10 characters'),
    },
    {
      id: 'letter',
      met: hasLetter,
      text: t('admin.ruleLetter', 'At least one letter'),
    },
    {
      id: 'number',
      met: hasNumber,
      text: t('admin.ruleNumber', 'At least one number'),
    },
  ];

  return (
    <div className={styles.wrap} aria-live="polite">
      <div className={styles.meterRow}>
        <span className={styles.meterLabel}>
          {t('admin.strengthLabel', 'Password strength:')}
        </span>
        <span className={`${styles.badge} ${styles[level]}`}>
          {labelMap[level]}
        </span>
      </div>

      <div className={styles.segments} aria-hidden="true">
        {[1, 2, 3, 4].map((idx) => (
          <div
            key={idx}
            className={
              idx <= segments
                ? `${styles.segment} ${styles[`seg_${level}`]}`
                : styles.segment
            }
          />
        ))}
      </div>

      <ul className={styles.rules}>
        {rules.map((rule) => (
          <li
            key={rule.id}
            className={rule.met ? styles.ruleMet : styles.ruleUnmet}
          >
            <Icon name={rule.met ? 'check' : 'close'} size={18} />
            <span>{rule.text}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
