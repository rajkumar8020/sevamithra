import { useEffect, useRef, useState } from 'react';
import { useLocation } from 'react-router';
import Icon from '../Icon';
import styles from './StickyMobileAction.module.css';

export default function StickyMobileAction() {
  const { pathname } = useLocation();
  const [state, setState] = useState({ visible: false, label: '' });
  const targetRef = useRef(null);

  useEffect(() => {
    const el = document.querySelector('[data-primary-action="true"]');
    targetRef.current = el;
    if (!el || typeof IntersectionObserver === 'undefined') {
      return undefined;
    }

    const observer = new IntersectionObserver(
      ([entry]) => {
        setState({
          visible: !entry.isIntersecting,
          label: el.textContent?.trim() || 'Continue',
        });
      },
      { threshold: 0.1 }
    );
    observer.observe(el);
    return () => observer.disconnect();
  }, [pathname]);

  if (!state.visible) {
    return null;
  }

  function handleClick() {
    const targetEl = targetRef.current;
    if (!targetEl) return;
    if (typeof targetEl.scrollIntoView === 'function') {
      targetEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
    if (typeof targetEl.focus === 'function') {
      targetEl.focus({ preventScroll: true });
    }
  }

  return (
    <div className={styles.bar}>
      <button type="button" className={styles.btn} onClick={handleClick}>
        <span>{state.label}</span>
        <Icon name="arrowUp" size={20} />
      </button>
    </div>
  );
}
