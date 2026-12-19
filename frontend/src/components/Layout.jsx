import { useTranslation } from 'react-i18next';
import { Outlet, useLocation } from 'react-router';
import bgActionPlan from '../assets/bg-action-plan.jpg';
import bgAdmin from '../assets/bg-admin.jpg';
import bgChecklist from '../assets/bg-checklist.jpg';
import bgFeedback from '../assets/bg-feedback.jpg';
import bgProfile from '../assets/bg-profile.jpg';
import bgDetail from '../assets/bg-scheme-detail.jpg';
import bgSearch from '../assets/bg-search.jpg';
import bgHome from '../assets/sevamitra-hero.jpg';
import Footer from './Footer';
import Header from './Header';
import Breadcrumbs from './ui/Breadcrumbs';
import HelpChatbot from './ui/HelpChatbot';
import { BackToTopButton } from './ui/ScrollUtilities';
import StickyMobileAction from './ui/StickyMobileAction';
import styles from './Layout.module.css';

function getModuleBackground(pathname) {
  if (pathname === '/') return bgHome;
  if (pathname.startsWith('/search') || pathname.startsWith('/results')) return bgSearch;
  if (pathname.startsWith('/onboarding')) return bgProfile;
  if (pathname.startsWith('/schemes/')) return bgDetail;
  if (pathname.startsWith('/checklist')) return bgChecklist;
  if (pathname.startsWith('/action-plan')) return bgActionPlan;
  if (pathname.startsWith('/feedback')) return bgFeedback;
  if (pathname.startsWith('/admin')) return bgAdmin;
  return bgSearch;
}

export default function Layout() {
  const { t } = useTranslation();
  const { pathname } = useLocation();
  const moduleBg = getModuleBackground(pathname);

  return (
    <div className={styles.wrapper}>
      <a href="#main-content" className="skip-link">
        {t('app.skipToContent')}
      </a>

      <Header />

      <div
        className={styles.pageBackdrop}
        style={{
          backgroundImage: `linear-gradient(rgba(251, 247, 241, 0.22), rgba(251, 247, 241, 0.34)), url(${moduleBg})`,
        }}
      >
        <main id="main-content" className={styles.main} tabIndex={-1}>
          <Breadcrumbs />
          <div key={pathname} className="pageTransition">
            <Outlet />
          </div>
        </main>
      </div>

      <BackToTopButton />
      <HelpChatbot />
      <StickyMobileAction key={pathname} />
      <Footer />
    </div>
  );
}
