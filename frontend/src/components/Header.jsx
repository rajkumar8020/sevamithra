import { useTranslation } from 'react-i18next';
import { NavLink } from 'react-router';
import { useAppContext } from '../hooks/useAppContext';
import Icon from './Icon';
import TextSizeControl from './ui/TextSizeControl';
import { ScrollProgressBar } from './ui/ScrollUtilities';
import styles from './Header.module.css';

const NAV_ITEMS = [
  { to: '/', labelKey: 'nav.home', icon: 'home', end: true },
  { to: '/results', labelKey: 'nav.results', icon: 'list' },
  { to: '/checklist', labelKey: 'nav.checklist', icon: 'checklist' },
  { to: '/action-plan', labelKey: 'nav.actionPlan', icon: 'route' },
  { to: '/feedback', labelKey: 'nav.feedback', icon: 'message' },
  { to: '/admin', labelKey: 'nav.admin', icon: 'shield' },
];

const LANG_OPTIONS = [
  { code: 'en', labelKey: 'language.shortEn', ariaKey: 'language.en' },
  { code: 'te', labelKey: 'language.te', ariaKey: 'language.te' },
  { code: 'hi', labelKey: 'language.hi', ariaKey: 'language.hi' },
];

export default function Header() {
  const { t } = useTranslation();
  const { language, changeLanguage } = useAppContext();

  return (
    <header className={styles.header}>
      <div className={styles.topTier}>
        <NavLink to="/" className={styles.brand}>
          <Icon name="lotus" size={56} />
          <span className={styles.brandText}>
            <span className={styles.brandTitle}>{t('app.name')}</span>
            <span className={styles.brandTagline}>{t('app.tagline')}</span>
          </span>
        </NavLink>

        <div className={styles.controls}>
          <TextSizeControl />

          <div
            role="group"
            aria-label={t('language.label')}
            className={styles.langGroup}
          >
            {LANG_OPTIONS.map((opt) => {
              const active = language === opt.code;
              return (
                <button
                  key={opt.code}
                  type="button"
                  aria-label={t(opt.ariaKey)}
                  aria-pressed={active}
                  className={
                    active
                      ? `${styles.langBtn} ${styles.langBtnActive}`
                      : styles.langBtn
                  }
                  onClick={() => changeLanguage(opt.code)}
                >
                  {t(opt.labelKey)}
                </button>
              );
            })}
          </div>
        </div>
      </div>

      <div className={styles.navTier}>
        <div className={styles.navInner}>
          <nav
            id="primary-navigation"
            aria-label={t('app.name')}
            className={styles.nav}
          >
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
                <Icon name={item.icon} size={20} />
                <span>{t(item.labelKey)}</span>
              </NavLink>
            ))}

            <NavLink
              to="/onboarding"
              className={({ isActive }) =>
                isActive
                  ? `${styles.profileBtn} ${styles.profileBtnActive}`
                  : styles.profileBtn
              }
            >
              <Icon name="user" size={20} />
              <span>{t('nav.onboarding')}</span>
              <Icon name="chevronRight" size={18} />
            </NavLink>
          </nav>
        </div>
      </div>
      <ScrollProgressBar />
    </header>
  );
}
