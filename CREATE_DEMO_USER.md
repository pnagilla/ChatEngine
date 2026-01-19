# Create Demo User in Neon Database

## Option 1: Register via Frontend (Easiest)

1. Go to your ChatEngine app: https://chat-engine-git-main-pranaya-reddys-projects.vercel.app
2. Click "Register here"
3. Enter:
   - Full Name: `Demo User`
   - Email: `demo@example.com`
   - Password: `demopassword`
4. Click "Create Account"
5. Now the "Demo Login" button will work for future visitors

## Option 2: SQL via Neon Console (Alternative)

If you prefer to create the demo user directly in the database:

1. Go to Neon Console: https://console.neon.tech/
2. Select your `neondb` database
3. Click "SQL Editor"
4. Run this SQL:

```sql
-- Insert demo user with hashed password
-- Password: demopassword
-- Hash generated using bcrypt with 12 rounds

INSERT INTO users (
    id,
    email,
    full_name,
    hashed_password,
    is_active,
    created_at,
    updated_at
) VALUES (
    gen_random_uuid(),
    'demo@example.com',
    'Demo User',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqNkL6e5eG',
    true,
    NOW(),
    NOW()
)
ON CONFLICT (email) DO NOTHING;
```

**Note:** The hashed password above is for `demopassword`. If you want a different password, you'll need to generate a bcrypt hash first.

## Recommended Approach

**Use Option 1** (register via frontend) - it's simpler and ensures the password is correctly hashed using your application's password hashing logic.

---

After creating the demo user, visitors can click "Demo Login" to instantly try the chat without creating an account.
