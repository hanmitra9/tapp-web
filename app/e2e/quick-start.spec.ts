import { expect, test } from '@playwright/test';
import { signedInCreator } from './mock';

// 0093: no onboarding form. A new creator lands in the app after one quick_start_creator call (Supabase mocked).
test('new creator skips the onboarding form', async ({ page }) => {
  const cp = { status: 'pending', status_reason: null, onboarding_completed_at: null as string | null, tier: 'new', main_platform: null,
    niches: [], content_categories: [], content_style: null, audience: {}, experience_level: null, reliability_score: 90 };
  await signedInCreator(page, { creator_profiles: cp, profiles: { id: '00000000-0000-0000-0000-0000000000c1', full_name: 'Rani Putri', username: null, role: 'creator', avatar_url: null, country: 'ID' } });
  let called = 0;
  await page.route('**/rest/v1/rpc/quick_start_creator', async (r) => {
    called++; cp.status = 'active'; cp.onboarding_completed_at = new Date().toISOString();
    await r.fulfill({ json: cp });
  });
  await page.goto('/dashboard');
  await expect.poll(() => called).toBe(1);
  await expect(page.getByText('Profil kamu')).toHaveCount(0);
  await expect(page).not.toHaveURL(/onboarding/);
});
