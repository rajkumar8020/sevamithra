import { useTranslation } from 'react-i18next';
import { Link } from 'react-router';
import { useHealth } from '../hooks/useHealth';
import styles from './Footer.module.css';

export default function Footer() {
  const { t } = useTranslation();
  const { status, data } = useHealth();

  return (
    <footer className={styles.footer}>
      <div className={styles.inner}>
        <p className={styles.note}>{t('app.footerNote')}</p>

        <div className={styles.links}>
          <Link to="/onboarding" className={styles.link}>
            {t('app.privacyLink')}
          </Link>
          <Link to="/" className={styles.link}>
            {t('app.advisoryLink')}
          </Link>

          <span className={styles.statusPill} aria-live="polite">
            <span
              aria-hidden="true"
              className={
                status === 'error' ? styles.dotError : styles.dotConnected
              }
            />
            <span>
              {status === 'loading' && t('health.loading')}
              {status === 'connected' &&
                t('health.connected', {
                  provider: data?.llm_provider ?? 'mock',
                  version: data?.version ?? '0.1.0',
                })}
              {status === 'error' && t('health.error')}
            </span>
          </span>
        </div>
      </div>
    </footer>
  );
}
