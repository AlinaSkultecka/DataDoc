import { test, expect, type Page } from '@playwright/test';

// Synthetic responses only. No live backend or paid services.
async function mockApi(page: Page, role: 'admin' | 'user' = 'admin') {
  let signedIn = false;
  const user = { id: 1, email: 'tester@example.com', role, is_active: true, created_at: '2025-01-01T00:00:00Z', last_login_at: null };
  const stats = { total_articles: 1, articles_by_status: { indexed: 1 }, namespace: 'test', registered_chunks: 25, pinecone_vectors: 25, vector_count_matches: true };
  await page.route('http://127.0.0.1:8999/**', async route => {
    const request = route.request();
    const path = new URL(request.url()).pathname;
    const headers = { 'Access-Control-Allow-Origin': 'http://127.0.0.1:5174', 'Access-Control-Allow-Credentials': 'true', 'Access-Control-Allow-Methods': 'GET, POST, PATCH, OPTIONS', 'Access-Control-Allow-Headers': 'content-type, accept' };
    const send = (status: number, json: unknown) => route.fulfill({ status, headers, json });
    if (request.method() === 'OPTIONS') return route.fulfill({ status: 204, headers });
    if (path.endsWith('/auth/login')) { signedIn = true; return send(200, { user, expires_at: '2099-01-01T00:00:00Z' }); }
    if (path.endsWith('/auth/logout')) { signedIn = false; return send(200, { message: 'Logged out' }); }
    if (path.endsWith('/auth/me')) return signedIn ? send(200, user) : send(401, { detail: 'Authentication required.' });
    if (!signedIn) return send(401, { detail: 'Authentication required.' });
    if (path.endsWith('/statistics')) return send(200, stats);
    if (path.endsWith('/health/live')) return send(200, { status: 'alive' });
    if (path.endsWith('/health/ready')) return send(200, { status: 'ready', checks: { configuration: 'ready', database: 'ready', pinecone: 'ready' } });
    if (path.endsWith('/admin/users')) return send(200, [user]);
    if (path.endsWith('/ingestion/article')) return send(200, { pmcid: 'PMC123', status: 'skipped', chunk_count: 25, namespace: 'test', error: null });
    return send(404, { detail: 'Unexpected mock endpoint' });
  });
  return { expire: () => { signedIn = false; } };
}
async function login(page: Page) {
  await page.goto('/');
  await page.getByLabel('Email address').fill('tester@example.com');
  await page.getByLabel('Password', { exact: true }).fill('SyntheticPassword123!');
  await page.getByRole('button', { name: 'Sign in', exact: true }).click();
  await expect(page).toHaveURL(/\/$/);
  await expect(page.getByRole('button', { name: 'Sign out' })).toBeVisible();
}
test('anonymous route and password visibility', async ({ page }) => {
  await mockApi(page);
  await page.goto('/users');
  await expect(page).toHaveURL(/\/login$/);
  const password = page.getByLabel('Password', { exact: true });
  await expect(password).toHaveAttribute('type', 'password');
  await page.getByRole('button', { name: 'Show password' }).click();
  await expect(password).toHaveAttribute('type', 'text');
  await page.getByRole('button', { name: 'Hide password' }).click();
  await expect(password).toHaveAttribute('type', 'password');
});
test('administrator dashboards and logout', async ({ page }) => {
  await mockApi(page); await login(page);
  await page.goto('/users'); await expect(page.getByRole('heading', { name: 'User management' })).toBeVisible();
  await page.goto('/ingestion'); await expect(page.getByRole('heading', { name: 'Ingestion dashboard' })).toBeVisible();
  await page.getByLabel('PMCID', { exact: true }).fill('invalid');
  await page.getByRole('button', { name: 'Start ingestion' }).click();
  await expect(page.getByRole('alert')).toContainText('Enter valid PMCIDs');
  await page.getByLabel('PMCID', { exact: true }).fill('PMC123');
  await page.getByRole('button', { name: 'Start ingestion' }).click();
  await expect(page.getByRole('cell', { name: 'skipped' })).toBeVisible();
  await page.goto('/evaluation'); await expect(page.getByRole('heading', { name: 'Retrieval evaluation' })).toBeVisible();
  await page.goto('/system'); await expect(page.getByText('Counts match', { exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Sign out' }).click(); await expect(page).toHaveURL(/\/login$/);
});
test('regular user cannot access admin routes', async ({ page }) => {
  await mockApi(page, 'user'); await login(page);
  for (const path of ['/users', '/ingestion']) { await page.goto(path); await expect(page).toHaveURL(/\/$/); }
});
test('expired session on refresh', async ({ page }) => {
  const api = await mockApi(page); await login(page); api.expire(); await page.reload(); await expect(page).toHaveURL(/\/login$/);
});
