import Icon from './Icon';
import styles from './CategoryTile.module.css';

export default function CategoryTile({ icon, title, description, onClick }) {
  return (
    <button type="button" className={styles.tile} onClick={onClick}>
      <span className={styles.topRow}>
        <span className={styles.iconCircle}>
          <Icon name={icon} size={26} />
        </span>
        <span className={styles.arrow}>
          <Icon name="arrowRight" size={20} />
        </span>
      </span>
      <span className={styles.title}>{title}</span>
      <span className={styles.description}>{description}</span>
    </button>
  );
}
