# Alaap

A voice diary. You talk, and every entry becomes a shape of its own.

- `public/` is the live site. Vercel publishes it on every push to `main`.
- `src/base.html` is the page before the sample shapes are added.
- Without an account, entries stay in the visitor's browser. With one, they are also kept in Supabase. `src/accounts.sql` is the database setup.
- `public/auth.js` is Supabase's own sign-in library (@supabase/auth-js 2.121.0).

Music: "Indian Sitar Tune" by Rung Studio Records, from Pixabay (Pixabay Content License).
