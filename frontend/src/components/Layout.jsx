import { useTranslation } from 'react-i18next';
import { Outlet } from 'react-router';
import Footer from './Footer';
import Header from './Header';
import Notice from './Notice';
import styles from './Layout.module.css';

export default function Layout() {
  const { t } = useTranslation();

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
        <Outlet />
      </main>

      <Footer />
    </div>
  );
}
