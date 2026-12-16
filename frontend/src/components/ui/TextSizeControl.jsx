import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import styles from './TextSizeControl.module.css';

const STORAGE_KEY = 'sevamitra.ui.textScale';
const SCALES = [
  { id: 'sm', label: 'A-', rootPercent: '100%', ariaDefault: 'Standard text size' },
  { id: 'md', label: 'A', rootPercent: '112.5%', ariaDefault: 'Large text size' },
  { id: 'lg', label: 'A+', rootPercent: '125%', ariaDefault: 'Larger text size' },
];

function readSavedScale() {
  try {
    const val = window.localStorage.getItem(STORAGE_KEY);
    return SCALES.some((s) => s.id === val) ? val : 'md';
  } catch {
    return 'md';
  }
}

export default function TextSizeControl() {
  const { t } = useTranslation();
  const [scale, setScale] = useState(readSavedScale);

  useEffect(() => {
    const chosen = SCALES.find((s) => s.id === scale) || SCALES[1];
    try {
      if (scale === 'md') {
        document.documentElement.style.removeProperty('font-size');
      } else {
        document.documentElement.style.fontSize = chosen.rootPercent;
      }
      window.localStorage.setItem(STORAGE_KEY, scale);
    } catch {
      /* ignore storage errors */
    }
  }, [scale]);

  return (
    <div
      role="group"
      aria-label={t('ui.textSizeLabel', 'Text size')}
      className={styles.group}
    >
      {SCALES.map((item) => {
        const active = scale === item.id;
        return (
          <button
            key={item.id}
            type="button"
            aria-label={t(`ui.textScale_${item.id}`, item.ariaDefault)}
            aria-pressed={active}
            className={active ? `${styles.btn} ${styles.btnActive}` : styles.btn}
            onClick={() => setScale(item.id)}
          >
            {item.label}
          </button>
        );
      })}
    </div>
  );
}
