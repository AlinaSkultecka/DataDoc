
import { test, expect, type Page } from '@playwright/test';

// ==========================================
// MOCK API
// ==========================================

// Synthetic responses only.
// No live backend, database or paid services.
async function mockApi(
  page: Page,
  role: 'admin' | 'user' = 'admin'
) {
  let signedIn = false;

  const user = {
    id: 1,
    email: 'tester@example.com',
    role,
    is_active: true,
    created_at: '2025-01-01T00:00:00Z',
    last_login_at: null,
  };

  const stats = {
    total_articles: 1,
    articles_by_status: {
      indexed: 1,
    },
    namespace: 'test',
    registered_chunks: 25,
    pinecone_vectors: 25,
    vector_count_matches: true,
  };

  await page.route(
    'http://127.0.0.1:8999/**',
    async (route) => {
      const request = route.request();
      const path = new URL(request.url()).pathname;

      const headers = {
        'Access-Control-Allow-Origin': 'http://127.0.0.1:5174',
        'Access-Control-Allow-Credentials': 'true',
        'Access-Control-Allow-Methods': 'GET, POST, PATCH, OPTIONS',
        'Access-Control-Allow-Headers': 'content-type, accept',
      };

      const send = (status: number, json: unknown) =>
        route.fulfill({
          status,
          headers,
          json,
        });

      // Handle CORS preflight requests.
      if (request.method() === 'OPTIONS') {
        return route.fulfill({
          status: 204,
          headers,
        });
      }

      // Authentication endpoints.
      if (path.endsWith('/auth/login')) {
        signedIn = true;

        return send(200, {
          user,
          expires_at: '2099-01-01T00:00:00Z',
        });
      }

      if (path.endsWith('/auth/logout')) {
        signedIn = false;

        return send(200, {
          message: 'Logged out',
        });
      }

      if (path.endsWith('/auth/me')) {
        return signedIn
          ? send(200, user)
          : send(401, {
              detail: 'Authentication required.',
            });
      }

      // Reject unauthenticated requests.
      if (!signedIn) {
        return send(401, {
          detail: 'Authentication required.',
        });
      }

      // Application statistics.
      if (path.endsWith('/statistics')) {
        return send(200, stats);
      }

      // Health endpoints.
      if (path.endsWith('/health/live')) {
        return send(200, {
          status: 'alive',
        });
      }

      if (path.endsWith('/health/ready')) {
        return send(200, {
          status: 'ready',
          checks: {
            configuration: 'ready',
            database: 'ready',
            pinecone: 'ready',
          },
        });
      }

      // Administrator user management.
      if (path.endsWith('/admin/users')) {
        return send(200, [user]);
      }

      // Article ingestion.
      if (path.endsWith('/ingestion/article')) {
        return send(200, {
          pmcid: 'PMC123',
          status: 'skipped',
          chunk_count: 25,
          namespace: 'test',
          error: null,
        });
      }

      // Reject unexpected API requests.
      return send(404, {
        detail: 'Unexpected mock endpoint',
      });
    }
  );

  // Simulate session expiration.
  return {
    expire: () => {
      signedIn = false;
    },
  };
}

// ==========================================
// LOGIN HELPER
// ==========================================

async function login(page: Page) {
  await page.goto('/');

  await page.getByLabel('Email address').fill(
    'tester@example.com'
  );

  await page.getByLabel('Password', {
    exact: true,
  }).fill('SyntheticPassword123!');

  await page.getByRole('button', {
    name: 'Sign in',
    exact: true,
  }).click();

  await expect(page).toHaveURL(/\/$/);

  await expect(
    page.getByRole('button', {
      name: 'Sign out',
    })
  ).toBeVisible();
}

// ==========================================
// TEST 1: ANONYMOUS ACCESS
// ==========================================

test('anonymous route and password visibility', async ({ page }) => {
  await mockApi(page);

  // Anonymous users cannot access protected routes.
  await page.goto('/users');

  await expect(page).toHaveURL(/\/login$/);

  const password = page.getByLabel('Password', {
    exact: true,
  });

  // Password is hidden by default.
  await expect(password).toHaveAttribute(
    'type',
    'password'
  );

  // Show password.
  await page.getByRole('button', {
    name: 'Show password',
  }).click();

  await expect(password).toHaveAttribute(
    'type',
    'text'
  );

  // Hide password again.
  await page.getByRole('button', {
    name: 'Hide password',
  }).click();

  await expect(password).toHaveAttribute(
    'type',
    'password'
  );
});

// ==========================================
// TEST 2: ADMINISTRATOR WORKSPACE
// ==========================================

test('administrator dashboards and logout', async ({ page }) => {
  await mockApi(page);
  await login(page);

  // Verify user management.
  await page.goto('/users');

  await expect(
    page.getByRole('heading', {
      name: 'User management',
    })
  ).toBeVisible();

  // Verify ingestion dashboard.
  await page.goto('/ingestion');

  await expect(
    page.getByRole('heading', {
      name: 'Ingestion dashboard',
    })
  ).toBeVisible();

  // Verify invalid PMCID validation.
  await page.getByLabel('PMCID', {
    exact: true,
  }).fill('invalid');

  await page.getByRole('button', {
    name: 'Start ingestion',
  }).click();

  await expect(
    page.getByRole('alert')
  ).toContainText('Enter valid PMCIDs');

  // Verify valid PMCID submission.
  await page.getByLabel('PMCID', {
    exact: true,
  }).fill('PMC123');

  await page.getByRole('button', {
    name: 'Start ingestion',
  }).click();

  await expect(
    page.getByRole('cell', {
      name: 'skipped',
    })
  ).toBeVisible();

  // Verify retrieval evaluation dashboard.
  await page.goto('/evaluation');

  await expect(
    page.getByRole('heading', {
      name: 'Baseline retrieval performance',
      level: 1,
      exact: true,
    })
  ).toBeVisible();

  // Verify system monitoring.
  await page.goto('/system');

  // Verify the page heading.
  await expect(
    page.getByRole('heading', {
      name: 'System status',
      level: 1,
      exact: true,
    })
  ).toBeVisible();

  // Verify overall system health.
  await expect(
    page.getByRole('heading', {
      name: 'All monitored systems operational',
      exact: true,
    })
  ).toBeVisible();

  // Verify connected services.
  await expect(
    page.getByRole('heading', {
      name: 'Application configuration',
      exact: true,
    })
  ).toBeVisible();

  await expect(
    page.getByRole('heading', {
      name: 'SQL Server',
      exact: true,
    })
  ).toBeVisible();

  await expect(
    page.getByRole('heading', {
      name: 'Pinecone',
      exact: true,
    })
  ).toBeVisible();

  // Verify logout.
  await page.getByRole('button', {
    name: 'Sign out',
  }).click();

  await expect(page).toHaveURL(/\/login$/);
});

// ==========================================
// TEST 3: ROLE-BASED ACCESS CONTROL
// ==========================================

test('regular user cannot access admin routes', async ({ page }) => {
  await mockApi(page, 'user');
  await login(page);

  const adminRoutes = [
    '/users',
    '/ingestion',
  ];

  // Regular users must be redirected away
  // from administrator-only pages.
  for (const path of adminRoutes) {
    await page.goto(path);

    await expect(page).toHaveURL(/\/$/);
  }
});

// ==========================================
// TEST 4: SESSION EXPIRATION
// ==========================================

test('expired session on refresh', async ({ page }) => {
  const api = await mockApi(page);

  await login(page);

  // Simulate an expired server-side session.
  api.expire();

  await page.reload();

  // Expired sessions must redirect to login.
  await expect(page).toHaveURL(/\/login$/);
});
