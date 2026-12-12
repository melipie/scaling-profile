# Readiness guide relay

A small PHP script that lets the GitHub page ask Claude questions without putting an API key in the page.

- `scaling-guide.php` goes on the server as `public_html/scaling-guide/index.php`, so it answers at https://melissapierce.com/scaling-guide/.
- `config.example.php` becomes `scaling-guide-private/config.php`, in the folder next to `public_html` (outside the web folder), with the API key pasted in.
- The script only accepts requests from https://melipie.github.io, uses fixed instructions, keeps answers short, and allows 30 questions per visitor and 400 in total per day. Visitors are counted by a daily hash, never stored as an address.
- Set a monthly spend limit for the key in the Anthropic console.
- Check it: https://melissapierce.com/scaling-guide/ should show `{"ok":true}`.
- `private.htaccess` goes in `scaling-guide-private/` as `.htaccess`, so the web can never read that folder even if it is ever exposed.
- The script asks Claude Haiku 5.5 with thinking switched off and low effort, so answers are short and quick. About four hundredths of a cent per question at December 2026 prices.
- If it isn't working, https://melissapierce.com/scaling-guide/ says why (for example "no key in the settings file") without showing the key.
