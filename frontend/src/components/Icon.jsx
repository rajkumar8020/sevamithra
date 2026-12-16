export default function Icon({ name, size = 20, className = '' }) {
  const shared = {
    width: size,
    height: size,
    viewBox: '0 0 24 24',
    fill: 'none',
    stroke: 'currentColor',
    strokeWidth: 2,
    strokeLinecap: 'round',
    strokeLinejoin: 'round',
    'aria-hidden': 'true',
    className,
  };

  switch (name) {
    case 'lotus':
      return (
        <svg {...shared} viewBox="0 0 32 32">
          <circle cx="16" cy="16" r="15" fill="#116466" stroke="none" />
          <path
            d="M16 7c2.4 3.2 3.2 6.2 0 10-3.2-3.8-2.4-6.8 0-10Z"
            fill="#FFCB9A"
            stroke="none"
          />
          <path
            d="M16 17c-4.4-.6-7.6-2.8-8.5-6.2 3.5.3 6.2 2.2 8.5 6.2Z"
            fill="#FFCB9A"
            stroke="none"
          />
          <path
            d="M16 17c4.4-.6 7.6-2.8 8.5-6.2-3.5.3-6.2 2.2-8.5 6.2Z"
            fill="#FFCB9A"
            stroke="none"
          />
          <path
            d="M8.5 21.5c2.2 1.8 4.8 2.5 7.5 2.5s5.3-.7 7.5-2.5"
            stroke="#FFCB9A"
            strokeWidth="2.2"
          />
        </svg>
      );
    case 'info':
      return (
        <svg {...shared}>
          <circle cx="12" cy="12" r="9" />
          <path d="M12 16v-4" />
          <path d="M12 8h.01" />
        </svg>
      );
    case 'check':
      return (
        <svg {...shared}>
          <path d="M20 6 9 17l-5-5" />
        </svg>
      );
    case 'question':
      return (
        <svg {...shared}>
          <circle cx="12" cy="12" r="9" />
          <path d="M9.5 9.5a2.5 2.5 0 0 1 4.5 1.5c0 1.5-2 2-2 3.5" />
          <path d="M12 17h.01" />
        </svg>
      );
    case 'close':
      return (
        <svg {...shared}>
          <path d="M18 6 6 18" />
          <path d="m6 6 12 12" />
        </svg>
      );
    case 'menu':
      return (
        <svg {...shared}>
          <path d="M4 7h16" />
          <path d="M4 12h16" />
          <path d="M4 17h16" />
        </svg>
      );
    case 'search':
      return (
        <svg {...shared}>
          <circle cx="11" cy="11" r="7" />
          <path d="m20 20-3.5-3.5" />
        </svg>
      );
    case 'farmer':
      return (
        <svg {...shared}>
          <path d="M12 21V9" />
          <path d="M12 13c-4 0-6-3-6-6 3.5 0 6 2 6 6Z" />
          <path d="M12 11c4 0 6-3 6-6-3.5 0-6 2-6 6Z" />
          <path d="M5 21h14" />
        </svg>
      );
    case 'student':
      return (
        <svg {...shared}>
          <path d="m2 10 10-5 10 5-10 5-10-5Z" />
          <path d="M6 12v5c3 2 9 2 12 0v-5" />
          <path d="M22 10v6" />
        </svg>
      );
    case 'women':
      return (
        <svg {...shared}>
          <circle cx="12" cy="8" r="4" />
          <path d="M6 21v-1a6 6 0 0 1 12 0v1" />
          <path d="M12 15v6" />
        </svg>
      );
    case 'senior':
      return (
        <svg {...shared}>
          <path d="M12 21s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 11c0 5.6-7 10-7 10Z" />
        </svg>
      );
    case 'shield':
      return (
        <svg {...shared}>
          <path d="M12 3 5 6v6c0 5 3.2 8.3 7 9.5 3.8-1.2 7-4.5 7-9.5V6l-7-3Z" />
          <path d="m9.5 12 2 2 3.5-3.5" />
        </svg>
      );
    case 'book':
      return (
        <svg {...shared}>
          <path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v18H6.5A2.5 2.5 0 0 1 4 18.5Z" />
          <path d="M8 7h8" />
          <path d="M8 11h6" />
        </svg>
      );
    case 'document':
      return (
        <svg {...shared}>
          <path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8Z" />
          <path d="M14 3v5h5" />
          <path d="M9 13h6" />
          <path d="M9 17h4" />
        </svg>
      );
    case 'download':
      return (
        <svg {...shared}>
          <path d="M12 3v12" />
          <path d="m7 10 5 5 5-5" />
          <path d="M4 20h16" />
        </svg>
      );
    case 'alert':
      return (
        <svg {...shared}>
          <path d="M12 3 2.5 19.5h19L12 3Z" />
          <path d="M12 10v4" />
          <path d="M12 17h.01" />
        </svg>
      );
    case 'external':
      return (
        <svg {...shared}>
          <path d="M14 4h6v6" />
          <path d="M10 14 20 4" />
          <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6" />
        </svg>
      );
    case 'home':
      return (
        <svg {...shared}>
          <path d="M3 10.5 12 3l9 7.5" />
          <path d="M5 9.5V20a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V9.5" />
          <path d="M9 21v-6h6v6" />
        </svg>
      );
    case 'user':
      return (
        <svg {...shared}>
          <circle cx="12" cy="8" r="4" />
          <path d="M4.5 20a7.5 7.5 0 0 1 15 0" />
        </svg>
      );
    case 'list':
      return (
        <svg {...shared}>
          <path d="M9 6h11" />
          <path d="M9 12h11" />
          <path d="M9 18h11" />
          <path d="M4 6h.01" />
          <path d="M4 12h.01" />
          <path d="M4 18h.01" />
        </svg>
      );
    case 'checklist':
      return (
        <svg {...shared}>
          <path d="m4 7 2 2 4-4" />
          <path d="M13 7h7" />
          <path d="m4 14 2 2 4-4" />
          <path d="M13 14h7" />
          <path d="M13 20h7" />
        </svg>
      );
    case 'route':
      return (
        <svg {...shared}>
          <circle cx="6" cy="19" r="2.5" />
          <circle cx="18" cy="5" r="2.5" />
          <path d="M6 16.5V9a4 4 0 0 1 4-4h5.5" />
        </svg>
      );
    case 'message':
      return (
        <svg {...shared}>
          <path d="M4 5h16a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H9l-5 3v-3a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2Z" />
        </svg>
      );
    case 'sparkle':
      return (
        <svg {...shared}>
          <path d="M12 3 13.8 8.2 19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8L12 3Z" />
        </svg>
      );
    case 'arrowRight':
      return (
        <svg {...shared}>
          <path d="M5 12h14" />
          <path d="m13 6 6 6-6 6" />
        </svg>
      );
    case 'globe':
      return (
        <svg {...shared}>
          <circle cx="12" cy="12" r="9" />
          <path d="M3 12h18" />
          <path d="M12 3a13 13 0 0 1 0 18" />
          <path d="M12 3a13 13 0 0 0 0 18" />
        </svg>
      );
    case 'chevronRight':
      return (
        <svg {...shared}>
          <path d="m9 6 6 6-6 6" />
        </svg>
      );
    case 'chevronDown':
      return (
        <svg {...shared}>
          <path d="m6 9 6 6 6-6" />
        </svg>
      );
    case 'arrowUp':
      return (
        <svg {...shared}>
          <path d="M12 19V5" />
          <path d="m6 11 6-6 6 6" />
        </svg>
      );
    case 'eye':
      return (
        <svg {...shared}>
          <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7Z" />
          <circle cx="12" cy="12" r="3" />
        </svg>
      );
    case 'eyeOff':
      return (
        <svg {...shared}>
          <path d="M3 3l18 18" />
          <path d="M10.6 10.6a3 3 0 0 0 4.2 4.2" />
          <path d="M9.9 5.1A10.6 10.6 0 0 1 12 5c6.5 0 10 7 10 7a17 17 0 0 1-3.2 4.4" />
          <path d="M6.6 6.6A17 17 0 0 0 2 12s3.5 7 10 7a10.4 10.4 0 0 0 4.4-.9" />
        </svg>
      );
    case 'logout':
      return (
        <svg {...shared}>
          <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
          <path d="m16 17 5-5-5-5" />
          <path d="M21 12H9" />
        </svg>
      );
    default:
      return null;
  }
}
