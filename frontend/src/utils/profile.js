export function normalizeIndianMobile(raw) {
  let digits = (raw || '').replace(/[\s\-()]+/g, '').trim();
  if (digits.startsWith('+')) digits = digits.slice(1);
  if (digits.length === 12 && digits.startsWith('91')) digits = digits.slice(2);
  else if (digits.length === 11 && digits.startsWith('0')) digits = digits.slice(1);
  return /^[6-9]\d{9}$/.test(digits) ? digits : null;
}

export function isProfileComplete(profile) {
  if (!profile || !profile.consent_given) return false;
  const hasOccupation = Boolean(
    profile.occupation && String(profile.occupation).trim()
  );
  const hasAge =
    profile.age !== null &&
    profile.age !== undefined &&
    profile.age !== '' &&
    !Number.isNaN(Number(profile.age));
  const hasMobile = Boolean(normalizeIndianMobile(profile.mobile_number || ''));
  const hasState = Boolean(profile.state && String(profile.state).trim());
  return hasOccupation && hasAge && hasMobile && hasState;
}
