import { useTranslation } from 'react-i18next';
import { Link } from 'react-router';
import { useHealth } from '../hooks/useHealth';
import Icon from './Icon';
import styles from './Footer.module.css';

export default function Footer() {
  const { t } = useTranslation();
  const { status, data } = useHealth();

  return (
    <footer className={styles.footer}>
      <div className={styles.inner}>
        <div className={styles.topGrid}>
          <div className={styles.brandCol}>
            <div className={styles.brandRow}>
              <Icon name="lotus" size={32} />
              <span className={styles.brandTitle}>{t('app.name')}</span>
            </div>
            <p className={styles.brandDesc}>{t('app.footerNote')}</p>
          </div>

          <div className={styles.linkCols}>
            <div>
              <p className={styles.colHeading}>{t('nav.results')}</p>
              <ul className={styles.linkList}>
                <li>
                  <Link to="/" className={styles.link}>
                    {t('nav.home')}
                  </Link>
                </li>
                <li>
                  <Link to="/results" className={styles.link}>
                    {t('nav.results')}
                  </Link>
                </li>
                <li>
                  <Link to="/checklist" className={styles.link}>
                    {t('app.footerDocs', 'Required Documents')}
                  </Link>
                </li>
              </ul>
            </div>

            <div>
              <p className={styles.colHeading}>{t('app.privacyLink')}</p>
              <ul className={styles.linkList}>
                <li>
                  <Link to="/feedback" className={styles.link}>
                    {t('nav.feedback')}
                  </Link>
                </li>
                <li>
                  <Link to="/onboarding" className={styles.link}>
                    {t('app.privacyLink')}
                  </Link>
                </li>
                <li>
                  <Link to="/" className={styles.link}>
                    {t('app.advisoryLink')}
                  </Link>
                </li>
              </ul>
            </div>
          </div>
        </div>

        <div className={styles.bottomBar}>
          <p className={styles.copyright}>
            © 2026 {t('app.name')} · {t('app.advisoryLink')}
          </p>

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
