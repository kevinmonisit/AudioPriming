> **Partly superseded (Nov 27, D15):** the management site was dropped. Hosting on R2 at an unguessable address still stands; renaming and deleting are done by asking Claude (`manage-library` skill).

# Host on Cloudflare R2, managed through a Cloudflare site behind Access

Primed episodes are listened to in Apple Podcasts, which needs a feed at a web address, so audio and feeds live in a Cloudflare R2 bucket under an unguessable path. R2 is free at this scale and charges nothing for downloads. Management (rename, delete, storage, full text) is a small Cloudflare Worker site protected by Cloudflare Access with a single allowed email, because deleting needs write access that a static page can't safely have.

## Considered Options

- **Spotify:** rejected. Listeners can't add a feed by address, and publishing through Spotify for Creators would make other people's content public.
- **Serving from the Mac:** rejected. It only works at home with the Mac on.
- **A login-protected feed:** rejected. Many podcast apps handle authenticated feeds badly, so the feed relies on an unguessable address instead; only the management site needs a login.
