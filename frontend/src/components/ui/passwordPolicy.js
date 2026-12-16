export function evaluatePassword(password) {
  const hasLength = password.length >= 10;
  const hasLetter = /[A-Za-z]/.test(password);
  const hasNumber = /\d/.test(password);
  const metCount = [hasLength, hasLetter, hasNumber].filter(Boolean).length;

  let level = 'weak';
  if (metCount === 3 && password.length >= 12) {
    level = 'strong';
  } else if (metCount >= 2) {
    level = 'fair';
  }

  return { hasLength, hasLetter, hasNumber, metCount, level };
}
