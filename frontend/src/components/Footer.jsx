import { useTranslation } from 'react-i18next';
import { Link } from 'react-router';
import Icon from './Icon';
import styles from './Footer.module.css';

export default function Footer() {
  const { t } = useTranslation();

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
              <p className={styles.colHeading}>{t('nav.search')}</p>
              <ul className={styles.linkList}>
                <li>
                  <Link to="/" className={styles.link}>
                    {t('nav.home')}
                  </Link>
                </li>
                <li>
                  <Link to="/search" className={styles.link}>
                    {t('nav.search')}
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
      </div>
    </footer>
  );
}
