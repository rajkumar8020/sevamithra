export function evaluatePassword(password) {
  const hasLength = password.length >= 10;
  const hasLetter = /[A-Za-z]/.test(password);
  const hasNumber = /\d/.test(password);
  const metCount = [hasLength, hasLetter, hasNumber].filter(Boolean).length;

  let level = 'weak';
  let segments = password.length > 0 ? 1 : 0;

  if (metCount === 3 && password.length >= 14) {
    level = 'strong';
    segments = 4;
  } else if (metCount === 3) {
    level = 'good';
    segments = 3;
  } else if (metCount >= 2) {
    level = 'fair';
    segments = 2;
  }

  return { hasLength, hasLetter, hasNumber, metCount, level, segments };
}
