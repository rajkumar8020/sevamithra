import { useTranslation } from 'react-i18next';
import Icon from '../Icon';
import styles from './FeatureHighlights.module.css';

const HIGHLIGHTS = [
  {
    id: 'plain',
    icon: 'message',
    titleKey: 'ui.highlightPlainTitle',
    titleDefault: 'Plain language',
    bodyKey: 'ui.highlightPlainBody',
    bodyDefault:
      'Describe your situation naturally in English, Telugu, or Hindi without knowing scheme names.',
  },
  {
    id: 'eligibility',
    icon: 'check',
    titleKey: 'ui.highlightEligTitle',
    titleDefault: 'Eligibility check',
    bodyKey: 'ui.highlightEligBody',
    bodyDefault:
      'See clearly which criteria are met, unmet, or need one more detail using deterministic rules.',
  },
  {
    id: 'checklist',
    icon: 'checklist',
    titleKey: 'ui.highlightDocsTitle',
    titleDefault: 'Document checklist',
    bodyKey: 'ui.highlightDocsBody',
    bodyDefault:
      'Review a combined list of required papers and local permissions before visiting an office.',
  },
  {
    id: 'pdf',
    icon: 'route',
    titleKey: 'ui.highlightPdfTitle',
    titleDefault: 'Action plan PDF',
    bodyKey: 'ui.highlightPdfBody',
    bodyDefault:
      'Download a clean summary with source links and step-by-step guidance in your chosen language.',
  },
];

export default function FeatureHighlights() {
  const { t } = useTranslation();

  return (
    <section
      className={styles.band}
      aria-labelledby="highlights-heading"
    >
      <div className={styles.inner}>
        <div className={styles.header}>
          <p className="eyebrow">
            {t('ui.highlightsEyebrow', 'Why SevaMitra AI')}
          </p>
          <h2 id="highlights-heading" className={styles.heading}>
            {t('ui.highlightsTitle', 'Built for clarity at every step')}
          </h2>
        </div>

        <div className={styles.grid}>
          {HIGHLIGHTS.map((item) => (
            <article key={item.id} className={styles.card}>
              <div className={styles.iconCircle}>
                <Icon name={item.icon} size={24} />
              </div>
              <h3 className={styles.title}>
                {t(item.titleKey, item.titleDefault)}
              </h3>
              <p className={styles.body}>
                {t(item.bodyKey, item.bodyDefault)}
              </p>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
