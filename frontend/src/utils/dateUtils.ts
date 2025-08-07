import { formatDistanceToNow } from 'date-fns';

/**
 * Safely formats a date string to a relative time string
 * @param dateString - The date string to format (can be null, undefined, or invalid)
 * @param fallback - The fallback text to show if date is invalid
 * @returns Formatted relative time string or fallback
 */
export const safeFormatDistanceToNow = (
  dateString: string | null | undefined,
  fallback: string = 'Not available'
): string => {
  // Check if dateString is null, undefined, or 'null' string
  if (!dateString || dateString === 'null' || dateString === 'undefined') {
    return fallback;
  }

  try {
    const date = new Date(dateString);
    
    // Check if the date is valid
    if (isNaN(date.getTime())) {
      return fallback;
    }

    return formatDistanceToNow(date, { addSuffix: true });
  } catch (error) {
    console.warn('Error formatting date:', dateString, error);
    return fallback;
  }
};

/**
 * Safely formats a date string to a readable date
 * @param dateString - The date string to format
 * @param fallback - The fallback text to show if date is invalid
 * @returns Formatted date string or fallback
 */
export const safeFormatDate = (
  dateString: string | null | undefined,
  fallback: string = 'Not available'
): string => {
  if (!dateString || dateString === 'null' || dateString === 'undefined') {
    return fallback;
  }

  try {
    const date = new Date(dateString);
    
    if (isNaN(date.getTime())) {
      return fallback;
    }

    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
  } catch (error) {
    console.warn('Error formatting date:', dateString, error);
    return fallback;
  }
};

/**
 * Checks if a date string is valid
 * @param dateString - The date string to validate
 * @returns true if the date is valid, false otherwise
 */
export const isValidDate = (dateString: string | null | undefined): boolean => {
  if (!dateString || dateString === 'null' || dateString === 'undefined') {
    return false;
  }

  try {
    const date = new Date(dateString);
    return !isNaN(date.getTime());
  } catch {
    return false;
  }
};