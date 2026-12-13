export const TOKEN_KEY = 'eventhub_access_token';
export const USER_KEY = 'eventhub_user';

export function clearStoredAuth() {
  sessionStorage.removeItem(TOKEN_KEY);
  sessionStorage.removeItem(USER_KEY);
}
