import { useTranslation } from 'react-i18next';
import { Link, useLocation } from 'react-router';
import Icon from '../Icon';
import styles from './Breadcrumbs.module.css';

const ROUTE_LABEL = {
  '/onboarding': { key: 'nav.onboarding', fallback: 'Profile' },
  '/search': { key: 'nav.search', fallback: 'Search' },
  '/results': { key: 'nav.search', fallback: 'Search' },
  '/checklist': { key: 'nav.checklist', fallback: 'Checklist' },
  '/action-plan': { key: 'nav.actionPlan', fallback: 'Action Plan' },
  '/feedback': { key: 'nav.feedback', fallback: 'Feedback' },
  '/admin': { key: 'nav.admin', fallback: 'Admin' },
};

export default function Breadcrumbs() {
  const { t } = useTranslation();
  const { pathname } = useLocation();

  if (pathname === '/') {
    return null;
  }

  const crumbs = [{ to: '/', label: t('nav.home', 'Home') }];

  if (pathname.startsWith('/schemes/')) {
    crumbs.push({ to: '/search', label: t('nav.search', 'Search') });
    crumbs.push({ label: t('ui.schemeDetailCrumb', 'Scheme') });
  } else if (ROUTE_LABEL[pathname]) {
    const item = ROUTE_LABEL[pathname];
    crumbs.push({ label: t(item.key, item.fallback) });
  } else {
    crumbs.push({ label: pathname.replace('/', '') });
  }

  return (
    <nav
      className={styles.breadcrumbs}
      aria-label={t('ui.breadcrumbsLabel', 'Breadcrumb')}
    >
      <ol className={styles.list}>
        {crumbs.map((crumb, idx) => {
          const isLast = idx === crumbs.length - 1;
          return (
            <li key={`${crumb.label}-${idx}`} className={styles.item}>
              {idx > 0 && (
                <Icon
                  name="chevronRight"
                  size={18}
                  className={styles.sep}
                />
              )}
              {isLast || !crumb.to ? (
                <span aria-current="page" className={styles.current}>
                  {crumb.label}
                </span>
              ) : (
                <Link to={crumb.to} className={styles.link}>
                  {crumb.label}
                </Link>
              )}
            </li>
          );
        })}
      </ol>
    </nav>
  );
}
