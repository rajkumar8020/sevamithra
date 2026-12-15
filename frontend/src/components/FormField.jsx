import Icon from './Icon';
import styles from './FormField.module.css';

export default function FormField({
  id,
  label,
  helperText,
  error,
  as = 'input',
  className = '',
  children,
  ...rest
}) {
  const controlClasses = [
    styles.control,
    as === 'textarea' ? styles.textarea : '',
    className,
  ]
    .filter(Boolean)
    .join(' ');

  return (
    <div className={styles.field}>
      <label htmlFor={id} className={styles.label}>
        {label}
      </label>

      {as === 'select' ? (
        <select id={id} className={controlClasses} {...rest}>
          {children}
        </select>
      ) : as === 'textarea' ? (
        <textarea id={id} className={controlClasses} {...rest} />
      ) : (
        <input id={id} className={controlClasses} {...rest} />
      )}

      {helperText && <p className={styles.helper}>{helperText}</p>}

      {error && (
        <div role="alert" className={styles.error}>
          <Icon name="alert" size={18} />
          <span>{error}</span>
        </div>
      )}
    </div>
  );
}
