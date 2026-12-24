# Put Commit City on your profile

1. On GitHub, create a **public** repository named exactly like your username.
   That special repository is what shows on your profile page.
2. Edit `config.json`: your tagline, links, board rows and tech stack.
   Leave `name` empty to use your GitHub display name.
3. Push everything in this folder, including `.github`, to the `main` branch.
   For a new, empty repository:

   ```
   git init -b main
   git add .
   git commit -m "Build Commit City"
   git remote add origin https://github.com/YOUR-USERNAME/YOUR-USERNAME.git
   git push -u origin main
   ```

   Already have a profile repository? Clone it, copy these files in, commit and push.
4. Open the **Actions** tab. If "Rebuild Commit City" has not started by itself,
   select it and choose **Run workflow**.
5. Reload your profile after a minute or two. The windows light up with your own activity.

## Good to know

- Run `git pull` before you edit anything. The robot commits new art to your repository.
- Link buttons stay hidden until you replace the placeholder addresses.
- To count private work, turn on "Private contributions" in your profile's contribution settings.
- Fireworks appear over the night city while you hold a streak of 7 days or more.
- Is one language (often Jupyter Notebook) swamping the bar? Add it to `hide_languages`.
- To try out wording on your computer, run `python3 generate.py --demo` and open the
  images in `preview/` in a browser. Your real files are not touched.

## What the settings accept

| Setting | Limit |
| --- | --- |
| `name` | 28 characters |
| `tagline` | 62 characters |
| `departures` | 6 rows, destination up to 24 characters, status up to 10 |
| Status colours | Boarding, On time, Delayed, Now, Soon |
| `lines` | 4 lines, 5 stations each, station names up to 13 characters |
| `next_stops` | 3 |
