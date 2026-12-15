import { NavLink, Outlet } from 'react-router';
import { useTranslation } from 'react-i18next';
import { useAppContext } from '../hooks/useAppContext';
import styles from './Layout.module.css';

const NAV_ITEMS = [
  { to: '/', labelKey: 'nav.home', end: true },
  { to: '/onboarding', labelKey: 'nav.onboarding' },
  { to: '/results', labelKey: 'nav.results' },
  { to: '/checklist', labelKey: 'nav.checklist' },
  { to: '/action-plan', labelKey: 'nav.actionPlan' },
  { to: '/feedback', labelKey: 'nav.feedback' },
  { to: '/admin', labelKey: 'nav.admin' },
];

export default function Layout() {
  const { t } = useTranslation();
  const { language, changeLanguage } = useAppContext();

  return (
    <div className={styles.wrapper}>
      <a href="#main-content" className="skip-link">
        {t('app.skipToContent')}
      </a>

      <header className={styles.header}>
        <div className={styles.headerInner}>
          <div className={styles.topRow}>
            <NavLink to="/" className={styles.brand}>
              <span className={styles.brandTitle}>{t('app.name')}</span>
              <span className={styles.brandTagline}>{t('app.tagline')}</span>
            </NavLink>

            <div className={styles.langControl}>
              <label htmlFor="language-select" className={styles.langLabel}>
                {t('language.label')}
              </label>
              <select
                id="language-select"
                className={styles.langSelect}
                value={language}
                onChange={(e) => changeLanguage(e.target.value)}
              >
                <option value="en">{t('language.en')}</option>
                <option value="te">{t('language.te')}</option>
                <option value="hi">{t('language.hi')}</option>
              </select>
            </div>
          </div>

          <nav aria-label={t('app.name')} className={styles.nav}>
            {NAV_ITEMS.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                className={({ isActive }) =>
                  isActive
                    ? `${styles.navLink} ${styles.navLinkActive}`
                    : styles.navLink
                }
              >
                {t(item.labelKey)}
              </NavLink>
            ))}
          </nav>
        </div>
      </header>

      <div role="note" className={styles.advisoryBar}>
        {t('app.advisoryNotice')}
      </div>

      <main id="main-content" className={styles.main} tabIndex={-1}>
        <Outlet />
      </main>

      <footer className={styles.footer}>{t('app.footerNote')}</footer>
    </div>
  );
}
