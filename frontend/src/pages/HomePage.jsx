import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router';
import CategoryTile from '../components/CategoryTile';
import Hero from '../components/Hero';
import styles from './HomePage.module.css';

const CATEGORY_TILES = [
  {
    key: 'farmers',
    category: 'agriculture',
    icon: 'farmer',
    labelKey: 'home.categories.farmers',
    descKey: 'home.categoryDescriptions.farmers',
  },
  {
    key: 'students',
    category: 'education',
    icon: 'student',
    labelKey: 'home.categories.students',
    descKey: 'home.categoryDescriptions.students',
  },
  {
    key: 'women',
    category: 'women',
    icon: 'women',
    labelKey: 'home.categories.women',
    descKey: 'home.categoryDescriptions.women',
  },
  {
    key: 'seniorCitizens',
    category: 'senior_citizens',
    icon: 'senior',
    labelKey: 'home.categories.seniorCitizens',
    descKey: 'home.categoryDescriptions.seniorCitizens',
  },
  {
    key: 'employment',
    category: 'employment',
    icon: 'briefcase',
    labelKey: 'home.categories.employment',
    descKey: 'home.categoryDescriptions.employment',
  },
  {
    key: 'health',
    category: 'health',
    icon: 'heartPulse',
    labelKey: 'home.categories.health',
    descKey: 'home.categoryDescriptions.health',
  },
  {
    key: 'housing',
    category: 'housing',
    icon: 'building',
    labelKey: 'home.categories.housing',
    descKey: 'home.categoryDescriptions.housing',
  },
  {
    key: 'finance',
    category: 'finance',
    icon: 'wallet',
    labelKey: 'home.categories.finance',
    descKey: 'home.categoryDescriptions.finance',
  },
];

export default function HomePage() {
  const { t } = useTranslation();
  const navigate = useNavigate();

  function handleCategoryClick(category) {
    navigate(`/search?category=${encodeURIComponent(category)}`);
  }

  return (
    <div className={styles.container}>
      <Hero />

      <section
        className={styles.bandWhite}
        aria-labelledby="categories-heading"
      >
        <div className={styles.bandInner}>
          <div className={styles.sectionHeader}>
            <h2 id="categories-heading" className={styles.sectionTitle}>
              {t('home.categoriesTitle')}
            </h2>
          </div>
          <div className={styles.categoryGrid}>
            {CATEGORY_TILES.map((tile) => (
              <CategoryTile
                key={tile.key}
                icon={tile.icon}
                title={t(tile.labelKey)}
                description={t(tile.descKey)}
                onClick={() => handleCategoryClick(tile.category)}
              />
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
