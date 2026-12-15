import { useTranslation } from 'react-i18next';
import styles from './PlaceholderPage.module.css';

export default function PlaceholderPage({ titleKey, descriptionKey }) {
  const { t } = useTranslation();

  return (
    <section className={styles.card}>
      <h1 className={styles.title}>{t(titleKey)}</h1>
      <p className={styles.description}>{t(descriptionKey)}</p>
    </section>
  );
}
