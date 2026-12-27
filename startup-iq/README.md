# StartupIQ — Frontend

Next.js 16 dashboard for the StartupIQ prediction system. See the [root README](../README.md) for the full project overview, architecture, and setup instructions.

## Quick start

```bash
npm install
npm run dev                   # PowerShell -> http://localhost:5000 (backend on :5001; script pins -p 5000)
npm run build                 # production build
npm run lint                  # eslint
```

No environment file or AI/API key is required. The frontend defaults to
`NEXT_PUBLIC_API_URL=http://127.0.0.1:5001`; create `.env.local` only to override it.