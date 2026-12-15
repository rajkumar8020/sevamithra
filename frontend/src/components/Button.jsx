import { Link } from 'react-router';
import styles from './Button.module.css';

export default function Button({
  variant = 'primary',
  to,
  href,
  type = 'button',
  className = '',
  children,
  ...rest
}) {
  const variantClass = styles[variant] || styles.primary;
  const classes = `${styles.btn} ${variantClass} ${className}`.trim();

  if (to) {
    return (
      <Link to={to} className={classes} {...rest}>
        {children}
      </Link>
    );
  }

  if (href) {
    return (
      <a href={href} className={classes} {...rest}>
        {children}
      </a>
    );
  }

  return (
    <button type={type} className={classes} {...rest}>
      {children}
    </button>
  );
}
