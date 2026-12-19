import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { NavLink } from 'react-router';
import { useAppContext } from '../hooks/useAppContext';
import Icon from './Icon';
import { ScrollProgressBar } from './ui/ScrollUtilities';
import styles from './Header.module.css';

const PUBLIC_NAV_ITEMS = [
  { to: '/', labelKey: 'nav.home', icon: 'home', end: true },
  { to: '/search', labelKey: 'nav.search', icon: 'search' },
  { to: '/checklist', labelKey: 'nav.checklist', icon: 'checklist' },
  { to: '/action-plan', labelKey: 'nav.actionPlan', icon: 'route' },
  { to: '/feedback', labelKey: 'nav.feedback', icon: 'message' },
];

const LANG_OPTIONS = [
  { code: 'en', labelKey: 'language.shortEn', ariaKey: 'language.en' },
  { code: 'te', labelKey: 'language.te', ariaKey: 'language.te' },
  { code: 'hi', labelKey: 'language.hi', ariaKey: 'language.hi' },
];

export default function Header() {
  const { t } = useTranslation();
  const { language, changeLanguage, adminToken, adminUsername, logoutAdmin } =
    useAppContext();
  const [profileName, setProfileName] = useState(
    () => localStorage.getItem('sevamitra_profile_name') || ''
  );

  useEffect(() => {
    function syncProfileName() {
      setProfileName(localStorage.getItem('sevamitra_profile_name') || '');
    }

    window.addEventListener('profile-updated', syncProfileName);
    return () => {
      window.removeEventListener('profile-updated', syncProfileName);
    };
  }, []);

  const isSignedIn = Boolean(adminToken);
  const navItems = isSignedIn
    ? [
        ...PUBLIC_NAV_ITEMS,
        { to: '/admin', labelKey: 'nav.admin', icon: 'shield' },
      ]
    : PUBLIC_NAV_ITEMS;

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
            {navItems.map((item) => (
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

            <div className={styles.rightActions}>
              <NavLink
                to="/onboarding"
                className={({ isActive }) =>
                  isActive
                    ? `${styles.profileBtn} ${styles.profileBtnActive}`
                    : styles.profileBtn
                }
              >
                <Icon name="user" size={20} />
                <span>{profileName || t('nav.onboarding')}</span>
                <Icon name="chevronRight" size={18} />
              </NavLink>

              {isSignedIn ? (
                <>
                  <span className={styles.userChip}>
                    <Icon name="shield" size={18} />
                    <span>{adminUsername || 'admin'}</span>
                  </span>
                  <button
                    type="button"
                    className={styles.logoutBtn}
                    onClick={logoutAdmin}
                  >
                    <Icon name="logout" size={18} />
                    <span>{t('admin.headerLogout', 'Logout')}</span>
                  </button>
                </>
              ) : (
                <NavLink
                  to="/admin"
                  className={({ isActive }) =>
                    isActive
                      ? `${styles.loginBtn} ${styles.profileBtnActive}`
                      : styles.loginBtn
                  }
                >
                  <Icon name="user" size={20} />
                  <span>{t('admin.headerLogin', 'Login')}</span>
                </NavLink>
              )}
            </div>
          </nav>
        </div>
      </div>
      <ScrollProgressBar />
    </header>
  );
}
