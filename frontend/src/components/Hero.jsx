import { useTranslation } from 'react-i18next';
import Icon from './Icon';
import styles from './Hero.module.css';

const QUICK_CHIP_KEYS = [
  'home.quickChips.farmer',
  'home.quickChips.student',
  'home.quickChips.senior',
];

export default function Hero({
  query,
  onQueryChange,
  onSubmit,
  onSelectExample,
  loading,
}) {
  const { t } = useTranslation();

  return (
    <section className={styles.hero} aria-labelledby="hero-heading">
      <svg
        className={styles.organicShape}
        viewBox="0 0 320 320"
        aria-hidden="true"
      >
        <path
          d="M240 24c48 26 70 84 62 140-8 56-48 110-106 124-58 14-134-10-156-62C18 174 52 94 106 50 158 8 192-2 240 24Z"
          fill="#FFCB9A"
        />
        <circle cx="96" cy="236" r="56" fill="#D9B08C" opacity="0.55" />
      </svg>

      <div className={styles.grid}>
        <div className={styles.content}>
          <h1 id="hero-heading" className={styles.title}>
            {t('home.heroTitle')}
          </h1>
          <p className={styles.subtitle}>{t('home.heroSubtitle')}</p>

          <form className={styles.form} onSubmit={onSubmit}>
            <label htmlFor="need-query" className={styles.label}>
              {t('home.searchLabel')}
            </label>
            <div className={styles.inputRow}>
              <input
                id="need-query"
                type="text"
                className={styles.input}
                placeholder={t('home.searchPlaceholder')}
                value={query}
                onChange={(e) => onQueryChange(e.target.value)}
                aria-describedby="need-query-hint"
              />
              <button
                type="submit"
                className={styles.submitBtn}
                disabled={loading}
              >
                <Icon name="search" size={22} />
                <span>
                  {loading ? t('home.searchingButton') : t('home.searchButton')}
                </span>
              </button>
            </div>
            <p id="need-query-hint" className={styles.hint}>
              {t('home.searchHint')}
            </p>
          </form>

          <div className={styles.chipsWrap}>
            <span className={styles.chipsLabel}>{t('home.quickChipsLabel')}</span>
            {QUICK_CHIP_KEYS.map((key) => {
              const label = t(key);
              return (
                <button
                  key={key}
                  type="button"
                  className={styles.chipBtn}
                  onClick={() => onSelectExample(label)}
                >
                  {label}
                </button>
              );
            })}
          </div>
        </div>

        <div className={styles.illustrationWrap} aria-hidden="true">
          <svg
            className={styles.illustration}
            viewBox="0 0 320 260"
            fill="none"
          >
            <rect
              x="24"
              y="30"
              width="272"
              height="194"
              rx="20"
              fill="#FFFFFF"
              stroke="#2C3531"
              strokeWidth="3"
            />
            <rect x="44" y="52" width="128" height="16" rx="8" fill="#116466" />
            <rect x="44" y="80" width="196" height="12" rx="6" fill="#D1E8E2" />
            <rect x="44" y="102" width="160" height="12" rx="6" fill="#D1E8E2" />
            <rect
              x="44"
              y="134"
              width="112"
              height="62"
              rx="12"
              fill="#FFCB9A"
              stroke="#D9B08C"
              strokeWidth="2"
            />
            <circle cx="72" cy="165" r="14" fill="#116466" />
            <path
              d="M66 165l4 4 8-8"
              stroke="#FFFFFF"
              strokeWidth="2.5"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
            <rect x="96" y="155" width="46" height="8" rx="4" fill="#2C3531" />
            <rect x="96" y="170" width="34" height="8" rx="4" fill="#2C3531" opacity="0.6" />
            <rect
              x="170"
              y="134"
              width="106"
              height="62"
              rx="12"
              fill="#EEF6F4"
              stroke="#116466"
              strokeWidth="2"
            />
            <rect x="186" y="152" width="74" height="10" rx="5" fill="#116466" />
            <rect x="186" y="170" width="52" height="8" rx="4" fill="#D9B08C" />
            <circle cx="258" cy="66" r="22" fill="#FFCB9A" />
            <path
              d="M258 54c4 4.5 5 8.5 0 14-5-5.5-4-9.5 0-14Z"
              fill="#116466"
            />
            <path
              d="M248 74c3 3 6.5 4.2 10 4.2s7-1.2 10-4.2"
              stroke="#2C3531"
              strokeWidth="2.2"
              strokeLinecap="round"
            />
          </svg>
        </div>
      </div>
    </section>
  );
}
