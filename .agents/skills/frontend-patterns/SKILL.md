---
name: frontend-patterns
description: Apply frontend conventions when components, pages, forms, or client state change.
---

<!-- This is a SCAFFOLD skill -->

# Frontend Patterns

## Project rules

None yet. `/app-init` or you add them here, one line each; from then on they are binding and win over `## Conventions`. Until then the existing code wins over `## Conventions`.

## When to Apply

UI components, pages, routes, forms or client-side state are created or changed, in every class: `/implement`, `/review`, `/test`.

## Conventions

> Defaults for what `## Project rules` and the existing code leave open. Neither lifts `security_guardrails.md` or a security item in `## Checklist`: on a clash keep the security item and say so.

- **Files**: one component per file, PascalCase, named like its export; its styles, tests and types next to it.

```
src/
├── components/<Name>/     # reusable: <Name>.tsx, <Name>.test.tsx, index.ts
├── pages/<PageName>/      # route targets: <PageName>.tsx, own components/ and hooks/
├── hooks/                 # shared hooks
├── services/              # all API calls
├── stores/                # global state, if there is any
├── types/                 # shared types
└── utils/                 # pure functions
```

- **State**: local first. The global store is only for what the whole app needs: auth, theme, user preferences. Server data belongs to a data-fetching library (React Query, SWR or equivalent), never in the store too.
- **Data**: components call hooks, hooks call `services/`; no raw fetch or axios in a component or its `useEffect`.
- **Forms**: a form library for complex ones (React Hook Form, Formik or equivalent). Errors stand next to their field, not only at the top of the form.
- **Errors**: a global error boundary for crashes; each component handles the failures it can expect; a retry for network errors. The user reads a friendly message in the UI, never a raw error object, an `alert()` or only the console.
- **Styling**: one approach for the whole app, no inline styles in between.

## Checklist

- [ ] No sensitive data in localStorage or client state
- [ ] Input is validated on the client AND the server: the client check is comfort, the server check is security
- [ ] Route guards on pages that need a login
- [ ] Every data-dependent component handles loading, error, empty and success; empty shows a helpful message, not a blank page
- [ ] The submit button is disabled while the form is sent; other async operations show that they are running
- [ ] No business logic in components: hooks or services
- [ ] No hardcoded strings: constants or i18n keys
- [ ] Accessible: semantic HTML, aria labels on interactive elements, usable with the keyboard
- [ ] Works on a mobile viewport, with the primary action reachable at that width (unless the spec excludes mobile)
- [ ] Props go through at most 2 levels: then context or composition
- [ ] No component with 300 lines or more: split it
