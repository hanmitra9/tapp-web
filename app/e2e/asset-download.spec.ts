import { expect, test } from '@playwright/test';
import { signedInCreator } from './mock';

// Source files are saved to the device, not opened in a browser player (Supabase mocked).
const CID = '20000000-0000-0000-0000-0000000000d1';
const NOW = new Date().toISOString();
const CAMPAIGN = {
  id: CID, title: 'TAPP Talks', objective: null, description: 'x', category: 'product', content_type: 'clipping', status: 'active',
  cpm: 3000, budget: 1000000, remaining: 1000000, min_views_to_qualify: 1000, max_earning_per_submission: null, starts_at: NOW, ends_at: null,
  submission_deadline: null, guidelines_do: [], guidelines_dont: [], terms: null, max_submissions_per_creator: null,
  brand: { name: 'TAPP', logo_url: null, website: null }, platforms: ['tiktok'], rules: [], creators_joined: 3,
  membership: { status: 'joined', joined_at: NOW }, join_block: null,
};

test('a video on our own site downloads with a clean file name', async ({ page }) => {
  await signedInCreator(page, { get_campaign: CAMPAIGN, my_submissions: [],
    campaign_assets: [{ id: 'a1', kind: 'video', title: 'TAPP Talks 1', url: '/assets/clips/clip-1.jpg', storage_path: null }] });
  await page.addInitScript((k) => localStorage.setItem(k, '1'), `tapp:guide:${CID}`);
  await page.goto(`/workspace/${CID}`);
  const dl = page.waitForEvent('download');
  await page.getByText('TAPP Talks 1').click();
  expect((await dl).suggestedFilename()).toBe('tapp-talks-1.jpg');
  await expect(page).toHaveURL(new RegExp(`/workspace/${CID}`));
});

test('a bucket file asks storage for a download link', async ({ page }) => {
  await signedInCreator(page, { get_campaign: CAMPAIGN, campaign_assets: [{ id: 'a2', kind: 'video', title: 'Video mentah', url: null, storage_path: 'c/raw.mp4' }] });
  let signed = '';
  await page.route('**/storage/v1/object/sign/**', (r) => r.request().method() === 'POST'
    ? r.fulfill({ json: { signedURL: '/object/sign/campaign-assets/c/raw.mp4?token=t' } })
    : (signed = r.request().url(), r.fulfill({ status: 200, body: 'mp4', headers: { 'content-type': 'video/mp4', 'content-disposition': 'attachment; filename="video-mentah.mp4"' } })));
  await page.goto(`/campaign/${CID}`);
  const dl = page.waitForEvent('download');
  await page.getByText('Video mentah').first().click();
  expect((await dl).suggestedFilename()).toBe('video-mentah.mp4');
  expect(signed).toContain('download=video-mentah.mp4');
});
