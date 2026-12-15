// Founding Clipper badge (0096): platinum seal, same art as the app's FoundingBadge.
export const FOUNDING_SEAL = `${import.meta.env.BASE_URL}founding-seal.svg`;   // admin is served under /admin
export function Founding({ label = 'Founding Clipper' }: { label?: string }) {
  return <span className="badge founding"><img src={FOUNDING_SEAL} alt="" />{label}</span>;
}
