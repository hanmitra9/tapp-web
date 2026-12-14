import { expect, test } from '@playwright/test';
import { signedInCreator } from './mock';

// Submission card in the campaign workspace: video preview, views, estimate, min-views check, status bar and tabs (Supabase mocked).
const CID = '20000000-0000-0000-0000-0000000000b1';
const DAY = 86400e3;
const ago = (d: number) => new Date(Date.now() - d * DAY).toISOString();
const CAMPAIGN = {
  id: CID, title: 'Rilis Lagu Baru', objective: null, description: 'Clip lagu baru.', category: 'music', content_type: 'clipping', status: 'active',
  cpm: 4000, budget: 1000, remaining: 800, min_views_to_qualify: 1000, max_earning_per_submission: null, starts_at: ago(5),
  ends_at: null, submission_deadline: null, guidelines_do: [], guidelines_dont: [], terms: null, max_submissions_per_creator: null,
  brand: { name: 'Nada', logo_url: null, website: null }, platforms: ['tiktok'], rules: [], creators_joined: 4,
  membership: { status: 'joined', joined_at: ago(3) }, join_block: null,
};
const sub = (o: Record<string, unknown>) => ({
  campaign_id: CID, campaign_title: 'Rilis Lagu Baru', brand_name: 'Nada', campaign_status: 'active', platform: 'tiktok',
  published_at: ago(2), caption: null, screenshot_path: null, review_reason: null, reviewed_at: null, content_state: 'live',
  qualified_views: 0, earned: 0, raw_views: null, last_metrics_at: null, created_at: ago(2), brand_logo_url: null,
  min_views_to_qualify: 1000, cpm: 4000, max_earning_per_submission: null, auto_hold_reason: null, check_views: null, ...o,
});
const SUBS = [
  sub({ id: 's1', post_url: 'https://www.tiktok.com/@rani/video/1', status: 'pending_review', thumb_url: '/assets/clips/clip-1.jpg', post_author: 'rani', check_views: 115181, creator_avatar_url: '/assets/clips/clip-1.jpg', creator_founding: true }),
  sub({ id: 's2', post_url: 'https://www.tiktok.com/@rani/video/2', status: 'tracking', thumb_url: null, post_author: 'rani', raw_views: 48200, published_at: ago(4) }),
  sub({ id: 's3', post_url: 'https://www.tiktok.com/@rani/video/3', status: 'flagged', thumb_url: null, post_author: 'rani', raw_views: 300, auto_hold_reason: 'views_spike' }),
];

test('workspace shows each submission as a preview card with status tabs', async ({ page }) => {
  await signedInCreator(page, { get_campaign: CAMPAIGN, my_submissions: SUBS });
  await page.addInitScript((k) => localStorage.setItem(k, '1'), `tapp:guide:${CID}`);   // skip the first-visit guide
  await page.goto(`/workspace/${CID}`);
  await expect(page.getByText('@rani').first()).toBeVisible();
  await expect(page.getByText('115.181')).toBeVisible();
  await expect(page.locator('img[src="/assets/clips/clip-1.jpg"]')).toHaveCount(2);   // thumb + profile photo
  await expect(page.getByText('Rp460.724')).toBeVisible();          // 115.181 views × Rp4.000 / 1K
  await expect(page.getByText('Menunggu Diproses')).toBeVisible();
  await expect(page.getByText('Views Tidak Wajar · Diperiksa')).toBeVisible();
  await page.getByRole('tab', { name: /Diterima/ }).click();
  await expect(page.getByText('115.181')).toBeHidden();
  await expect(page.getByText('48.200')).toBeVisible();
  if (process.env.SHOT) {
    await page.getByRole('tab', { name: /Semua/ }).click();
    await page.setViewportSize({ width: page.viewportSize()!.width, height: 2400 });
    await page.waitForTimeout(400);
    await page.screenshot({ path: `${process.env.SHOT}-${test.info().project.name}.png`, fullPage: true });
  }
});
