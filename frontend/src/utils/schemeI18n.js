export function getLocalizedSchemeName(scheme, language) {
  if (!scheme) return '';
  const lang = (language || 'en').split('-')[0];
  if (lang === 'te' && scheme.name_te) return scheme.name_te;
  if (lang === 'hi' && scheme.name_hi) return scheme.name_hi;
  return scheme.name || '';
}

export function getLocalizedRequiredBy(item, language, schemesById = {}) {
  const ids = item?.scheme_ids || [];
  const fallbackNames = item?.required_by || [];
  if (ids.length === 0) return fallbackNames;

  return ids.map((sid, idx) => {
    const matched = schemesById[sid];
    if (matched) {
      return getLocalizedSchemeName(matched, language);
    }
    return fallbackNames[idx] || sid;
  });
}

export function getLocalizedDeadline(deadlines, t) {
  if (!deadlines) return '';
  if (deadlines === 'Check official portal') {
    return t('scheme.checkOfficialPortal', 'Check official portal');
  }
  return deadlines;
}
