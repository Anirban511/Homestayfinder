// Where to go after signing in. Only listing pages are accepted, so a crafted
// link can't send someone to another site.
export function nextPath(): string {
  const next = new URLSearchParams(window.location.search).get("next") ?? "";
  return /^\/listings\/\d+$/.test(next) ? next : "/listings";
}
