import { useCallback, useEffect, useState } from 'react';
import { Screen } from '@/components/Screen';
import { LoadState } from '@/components/LoadState';
import { useAuth } from '@/providers/AuthProvider';
import { errorMessage } from '@/lib/errors';
import { track } from '@/lib/analytics';
import { quickStart } from '@/features/creator/api';

// No form after sign-up (0093): the account is set up in one call and the guard moves on to the app.
// Socials are asked when joining a campaign, the payout method when withdrawing.
export default function Onboarding() {
  const { refreshAccount } = useAuth();
  const [error, setError] = useState<string | null>(null);

  const run = useCallback(async () => {
    setError(null);
    try {
      await quickStart();
      track('onboarding_completed');
      await refreshAccount();              // onboarded → guard leaves this screen
    } catch (e) { setError(errorMessage(e)); }
  }, [refreshAccount]);
  useEffect(() => { void run(); }, [run]);

  return <Screen scroll={false}><LoadState error={error} onRetry={run} /></Screen>;
}
