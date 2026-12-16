import { useTranslation } from 'react-i18next';
import Icon from './Icon';
import styles from './Hero.module.css';

const QUICK_CHIP_KEYS = [
  'home.quickChips.farmer',
  'home.quickChips.student',
  'home.quickChips.senior',
];

const HIGHLIGHT_PHRASES = ['plain language', 'సాధారణ భాషలో', 'सरल भाषा में'];

function renderHeadline(text) {
  for (const phrase of HIGHLIGHT_PHRASES) {
    const idx = text.indexOf(phrase);
    if (idx !== -1) {
      return (
        <>
          {text.slice(0, idx)}
          <span className={styles.highlight}>{phrase}</span>
          {text.slice(idx + phrase.length)}
        </>
      );
    }
  }
  return text;
}

export default function Hero({
  query,
  onQueryChange,
  onSubmit,
  onSelectExample,
  loading,
}) {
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
          <p className="eyebrow">
            {t('app.name')} · {t('app.advisoryLink', 'Advisory Guide')}
          </p>
          <h1 id="hero-heading" className={styles.title}>
            {renderHeadline(t('home.heroTitle'))}
          </h1>
          <p className={styles.subtitle}>{t('home.heroSubtitle')}</p>

          <form className={styles.form} onSubmit={onSubmit}>
            <label htmlFor="need-query" className={styles.label}>
              {t('home.searchLabel')}
            </label>
            <div className={styles.searchBar}>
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
                data-primary-action="true"
              >
                <Icon name="search" size={20} />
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
                  <Icon name="sparkle" size={16} />
                  <span>{label}</span>
                </button>
              );
            })}
          </div>
        </div>

        <div className={styles.previewWrap} aria-hidden="true">
          <svg
            className={styles.previewSvg}
            viewBox="0 0 420 340"
            fill="none"
          >
            {/* Soft warm organic backdrop */}
            <circle cx="290" cy="110" r="96" fill="#FFCB9A" opacity="0.65" />
            <circle cx="120" cy="240" r="82" fill="#D9B08C" opacity="0.4" />

            {/* Back layered card */}
            <rect
              x="54"
              y="46"
              width="328"
              height="252"
              rx="20"
              fill="#EEF6F4"
              stroke="#D9B08C"
              strokeWidth="2"
            />

            {/* Main Action Plan Preview Card */}
            <rect
              x="34"
              y="28"
              width="336"
              height="262"
              rx="20"
              fill="#FFFFFF"
              stroke="#D9B08C"
              strokeWidth="2"
            />

            {/* Dark Ink Header Band */}
            <path
              d="M34 48c0-11 9-20 20-20h296c11 0 20 9 20 20v34H34V48Z"
              fill="#2C3531"
            />
            <text
              x="56"
              y="60"
              fill="#FFFFFF"
              fontFamily="Poppins, sans-serif"
              fontSize="14"
              fontWeight="700"
            >
              SAMPLE Citizen Action Plan
            </text>
            <rect x="274" y="45" width="76" height="22" rx="11" fill="#D9B08C" />
            <text
              x="293"
              y="60"
              fill="#2C3531"
              fontFamily="Inter, sans-serif"
              fontSize="11"
              fontWeight="700"
            >
              Preview
            </text>

            {/* Eligibility Chip */}
            <rect
              x="56"
              y="100"
              width="148"
              height="30"
              rx="15"
              fill="#E2F2EF"
              stroke="#116466"
              strokeWidth="1.5"
            />
            <path
              d="M70 115l4 4 8-8"
              stroke="#116466"
              strokeWidth="2.2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
            <text
              x="90"
              y="119"
              fill="#2C3531"
              fontFamily="Inter, sans-serif"
              fontSize="12"
              fontWeight="700"
            >
              Likely eligible
            </text>

            {/* Progress Ring */}
            <circle
              cx="316"
              cy="142"
              r="28"
              stroke="#D1E8E2"
              strokeWidth="7"
              fill="#FFFFFF"
            />
            <circle
              cx="316"
              cy="142"
              r="28"
              stroke="#116466"
              strokeWidth="7"
              strokeDasharray="136 176"
              strokeLinecap="round"
              transform="rotate(-90 316 142)"
            />
            <text
              x="303"
              y="147"
              fill="#2C3531"
              fontFamily="Poppins, sans-serif"
              fontSize="13"
              fontWeight="700"
            >
              3/3
            </text>

            {/* Three-line Document Checklist */}
            <rect
              x="56"
              y="148"
              width="20"
              height="20"
              rx="6"
              fill="#116466"
            />
            <path
              d="M61 158l3.5 3.5 6.5-6.5"
              stroke="#FFFFFF"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
            <rect x="86" y="152" width="166" height="11" rx="5.5" fill="#2C3531" opacity="0.8" />

            <rect
              x="56"
              y="182"
              width="20"
              height="20"
              rx="6"
              fill="#116466"
            />
            <path
              d="M61 192l3.5 3.5 6.5-6.5"
              stroke="#FFFFFF"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
            <rect x="86" y="186" width="142" height="11" rx="5.5" fill="#2C3531" opacity="0.65" />

            <rect
              x="56"
              y="216"
              width="20"
              height="20"
              rx="6"
              fill="#FFCB9A"
              stroke="#D9B08C"
              strokeWidth="1.5"
            />
            <rect x="86" y="220" width="178" height="11" rx="5.5" fill="#2C3531" opacity="0.5" />

            {/* Source Footer Strip */}
            <rect
              x="56"
              y="252"
              width="292"
              height="24"
              rx="12"
              fill="#EEF6F4"
            />
            <rect x="68" y="260" width="132" height="8" rx="4" fill="#116466" opacity="0.7" />
            <rect x="260" y="260" width="74" height="8" rx="4" fill="#D9B08C" />
          </svg>
        </div>
      </div>

      <svg
        className={styles.curveDivider}
        aria-hidden="true"
        viewBox="0 0 1440 56"
        preserveAspectRatio="none"
      >
        <path
          d="M0,18 C360,64 1080,-12 1440,34 L1440,56 L0,56 Z"
          fill="var(--bg-page)"
        />
      </svg>
    </section>
  );
}
