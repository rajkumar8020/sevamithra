import { useTranslation } from 'react-i18next';
import heroIllustration from '../assets/sevamitra-hero.jpg';
import styles from './Hero.module.css';

export default function Hero() {
  const { t } = useTranslation();

  return (
    <section className={styles.heroBand} aria-labelledby="hero-heading">
      <div className={styles.dotTexture} aria-hidden="true" />
      <div className={styles.peachGlow} aria-hidden="true" />
      <svg
        className={styles.organicBlob}
        viewBox="0 0 420 420"
        aria-hidden="true"
      >
        <path
          d="M312 36c66 36 96 112 84 188-12 74-64 146-140 164-78 18-178-14-206-84-28-70 16-174 88-230 68-54 110-72 174-38Z"
          fill="#FFCB9A"
        />
        <circle cx="122" cy="316" r="72" fill="#D9B08C" opacity="0.52" />
      </svg>

      <div className={styles.inner}>
        <div className={styles.content}>
          <h1 id="hero-heading" className={styles.title}>
            {t('home.heroBrandTitle', 'SevaMitra')}
          </h1>
          <p className={styles.subtitle}>
            {t(
              'home.heroTagline',
              'Empowering Citizens, Simplifying Access, Transforming Lives'
            )}
          </p>
          <div className={styles.heroImageCard}>
            <img
              src={heroIllustration}
              alt={t(
                'home.heroImageAlt',
                'Illustration of Indian citizens including a farmer, student, woman, and senior citizen exploring government schemes at a community service kiosk'
              )}
              className={styles.heroImage}
            />
          </div>
        </div>
      </div>

      <svg
        className={styles.curveDivider}
        viewBox="0 0 1440 48"
        preserveAspectRatio="none"
        aria-hidden="true"
      >
        <path
          d="M0 16 C 360 48, 1080 0, 1440 28 L 1440 48 L 0 48 Z"
          fill="var(--bg-page)"
        />
      </svg>
    </section>
  );
}
