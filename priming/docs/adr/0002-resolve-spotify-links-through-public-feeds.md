# Resolve Spotify links through the podcast's public feed, never Spotify itself

Spotify's audio is DRM-protected and yt-dlp has no Spotify support. Most podcasts on Spotify also publish a public RSS feed with the same audio. So a Spotify link is only used for its title and show name, via Spotify's public oEmbed and page metadata. The show is found in Apple's podcast directory, and the episode is matched by title in its feed. Spotify Originals, subscriber-only episodes and audiobooks have no public feed: those fall back to finding the same episode on YouTube, or are reported as impossible.
