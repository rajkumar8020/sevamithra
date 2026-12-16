import { useTranslation } from 'react-i18next';
import { Outlet, useLocation } from 'react-router';
import Footer from './Footer';
import Header from './Header';
import Notice from './Notice';
import Breadcrumbs from './ui/Breadcrumbs';
import { BackToTopButton } from './ui/ScrollUtilities';
import StickyMobileAction from './ui/StickyMobileAction';
import styles from './Layout.module.css';

export default function Layout() {
  const { t } = useTranslation();
  const { pathname } = useLocation();

  return (
    <div className={styles.wrapper}>
      <a href="#main-content" className="skip-link">
        {t('app.skipToContent')}
      </a>

      <Header />

      <Notice banner icon="info" role="note">
        {t('app.advisoryNotice')}
      </Notice>

      <main id="main-content" className={styles.main} tabIndex={-1}>
        <Breadcrumbs />
        <div key={pathname} className="pageTransition">
          <Outlet />
        </div>
      </main>

      <BackToTopButton />
      <StickyMobileAction key={pathname} />
      <Footer />
    </div>
  );
}
