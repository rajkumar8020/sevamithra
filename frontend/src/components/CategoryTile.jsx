import Icon from './Icon';
import styles from './CategoryTile.module.css';

export default function CategoryTile({ icon, title, description, onClick }) {
  return (
    <button type="button" className={styles.tile} onClick={onClick}>
      <span className={styles.iconCircle}>
        <Icon name={icon} size={28} />
      </span>
      <span className={styles.title}>{title}</span>
      <span className={styles.description}>{description}</span>
    </button>
  );
}
