// Local calendar date as YYYY-MM-DD.
// `toISOString()` is UTC, so in the evening in Argentina it returns tomorrow's date.
export const todayLocalISO = (): string => {
    const now = new Date();
    const month = String(now.getMonth() + 1).padStart(2, '0');
    const day = String(now.getDate()).padStart(2, '0');
    return `${now.getFullYear()}-${month}-${day}`;
};
