import Icon from './Icon';
import styles from './Notice.module.css';

export default function Notice({
  variant = 'warm',
  icon = 'info',
  role = 'note',
  banner = false,
  className = '',
  children,
}) {
  if (banner) {
    return (
      <div role={role} className={`${styles.notice} ${styles.banner} ${className}`.trim()}>
        <div className={styles.bannerInner}>
          <Icon name={icon} size={20} className={styles.icon} />
          <span>{children}</span>
        </div>
      </div>
    );
  }

  const variantClass = styles[variant] || styles.warm;
  return (
    <div role={role} className={`${styles.notice} ${variantClass} ${className}`.trim()}>
      <Icon name={icon} size={20} className={styles.icon} />
      <div className={styles.body}>{children}</div>
    </div>
  );
}
