# Main study 2026: deployment instructions

This folder contains the oTree code of the main study, "Paying for the order of an emotional appeal", which uses the **row-by-row price list**. The folder `../oTree` holds the earlier experiments and the pilot. It is not used here.

## Step 0: Add this folder to the repository

Unzip `oTree_main_study.zip` into the root of `crisfigs/Before-After_JEEA`, next to the existing `oTree` folder. Then commit and push:

```bash
git add oTree_main_study
git commit -m "Add main study 2026 (row-by-row price list)"
git push
```

The zip contains two hidden files, `.gitignore` and `.python-version`. Make sure they are included.

## Overview

**Session config to run:** `rowwise_study`. It has three parts:
- **Part 1 (`RET`):** a welcome page with the reCAPTCHA, followed by the puzzles. At least 6 must be correct to continue.
- **Part 2:** `rowwise_emotional` (Charity Video) or `rowwise_control` (Wave Video). Arrivals are assigned to fill **500 Emotional and 200 Control** participants.
- **Final survey.**

**oTree version:** `otree==5.11.5`, with Python 3.11 (see `.python-version`). Do not upgrade to oTree 6.

**Test configs:** `rowwise_part2` (Part 2 only) and the bot tests `rowwise_test` and `rowwise_test_control`.

**Rule for code edits:** `rowwise_control` is generated from `rowwise_emotional`, so never edit it by hand. Edit `rowwise_emotional`, then run `./sync_rowwise_control_app.sh`.

**The repository is public.** Never put passwords or keys in any file. They go into the Heroku config vars (step 4).

---

## Step 1: Prolific codes

In `settings.py`, config `rowwise_study`, replace:
- `cc_code="FILL_IN_PROLIFIC_COMPLETION_CODE"` with the Prolific **completion code**, for participants who finish;
- `error_code="FILL_IN_PROLIFIC_SCREENOUT_CODE"` with the Prolific **screen-out code**, for participants screened out by the attention check.

## Step 2: New reCAPTCHA keys

The old reCAPTCHA secret key appears in `../oTree/settings.py`, which is public, so make a new key pair:

1. Go to https://www.google.com/recaptcha/admin/create.
2. Type: **reCAPTCHA v2 → "I'm not a robot" Checkbox**.
3. Domains: add `<appname>.herokuapp.com`, the Heroku app from step 3. You can add it after step 3.
4. Keep the **site key** and the **secret key**, for step 4.
5. Delete the old key pair (site key `6LdiywQu...`) in the reCAPTCHA admin. This stops the leaked secret from working.

## Step 3: Create the Heroku app (oTree Hub)

1. Log in at https://www.otreehub.com and link your Heroku account.
2. Create a new site. oTree Hub creates the Heroku app with a **Postgres** database.
3. Note the address, `https://<appname>.herokuapp.com`, and add it to the reCAPTCHA domains (step 2).

## Step 4: Heroku config vars

Set these under Heroku → app → **Settings** → **Reveal Config Vars**, or on the app's page in oTree Hub:

| Key | Value |
|---|---|
| `OTREE_PRODUCTION` | `1` |
| `OTREE_AUTH_LEVEL` | `STUDY` (hides the demo page and the test configs from participants) |
| `OTREE_ADMIN_PASSWORD` | a strong password (the username is `admin`) |
| `OTREE_SECRET_KEY` | a long random string, e.g. the output of `python3 -c "import secrets; print(secrets.token_urlsafe(40))"` |
| `RECAPTCHA_SITE_KEY` | the new site key from step 2 |
| `RECAPTCHA_SECRET_KEY` | the new secret key from step 2 |

Without `OTREE_PRODUCTION=1` and `RECAPTCHA_SECRET_KEY`, the Welcome page skips the captcha check. That is intended for local testing only.

## Step 5: Deploy the code

This code sits in a subfolder of the repository, and Heroku's GitHub integration only builds from the repository root. So deploy with a zip:

```bash
cd oTree_main_study
source <your venv>/bin/activate      # with otree==5.11.5 installed, see "Local testing"
otree zip
```

Upload the `.otreezip` file on the app's page in oTree Hub. Then check the build log in Heroku (**Activity** → build). It should install Python 3.11 and `otree==5.11.5` without errors.

- If Heroku rejects Python 3.11, change `.python-version` to `3.10` and deploy again.
- After every code change, run `otree zip` and upload again.

## Step 6: Server size and database

1. Under Heroku → **Resources**, switch on both processes from the `Procfile`, `web` and `worker`.
2. During data collection, use at least a **Basic** dyno, preferably **Standard-1X** for `web`. Scale down afterwards.
3. Reset the database once before launch: oTree Hub → **Reset database**, or `otree resetdb` in the Heroku console.

## Step 7: Session and Prolific

1. Open `https://<appname>.herokuapp.com` and log in as `admin`.
2. Go to **Sessions → Create new session**:
   - Config: `rowwise_study`.
   - Number of participants: the Prolific places plus about 30% for dropouts and screen-outs (for example, 950 for 700 completes).
3. Copy the **session-wide link**. In Prolific, set the study URL to:
   `https://<appname>.herokuapp.com/join/<code>?participant_label={{%PROLIFIC_PID%}}`
   Participants also type their Prolific ID on the Welcome page.
4. In Prolific, use the same completion code and screen-out code as in step 1.

## Step 8: Test online, then soft launch

Use a private browser window and the session-wide link:

- [ ] The captcha works and you get to Part 1.
- [ ] Part 1, then Part 2: instructions, comprehension check, expectations, price list (row by row, with pop-ups), both videos, donation page, and the final survey.
- [ ] The last page sends you back to Prolific with the right completion code.
- [ ] You have seen both arms (Charity Video and Wave Video). The arm is random, so open the link again until both have appeared.
- [ ] Your answers appear in **Sessions → Data**.

Then soft-launch about 20 participants on Prolific. Check the data before opening the remaining places.

## Step 9: During and after the study

- **Monitor:** Sessions → **Monitor**.
- **Videos:** they stream from Dropbox (`TV_LINK` and `ALT_LINK` in `rowwise_emotional/__init__.py`). If participants report that the videos don't load, Dropbox's bandwidth limit may have been reached.
- **Data:** export from **Data → All apps**, both after the soft launch and at the end.
- **Payments:**
  - `total_payment` is the Part 2 bonus for the donation decision and the price list. It is paid only to participants selected for payment, one in five.
  - The bonus for beliefs about others is calculated after the study, from the actual donation rates.
  - Pay the bonuses with Prolific's bonus upload.
- **Donations:** transfer the total donated to Save the Children, then send proof to all participants via Prolific, as the instructions promise.
- **Afterwards:** scale down or turn off the dynos once all the data are exported.

## Local testing (optional)

```bash
python3 -m venv ~/.venvs/jeea-otree          # a path without spaces
source ~/.venvs/jeea-otree/bin/activate
pip install "otree==5.11.5" requests Pillow
cd oTree_main_study
otree devserver                              # http://localhost:8000
otree test rowwise_test 70                   # bot tests
otree test rowwise_test_control 14
```

Locally the captcha box shows an error because there is no site key. You can ignore it: the check is skipped and **Next** works.

## Troubleshooting

| Problem | Likely cause |
|---|---|
| The captcha box shows an error online | `RECAPTCHA_SITE_KEY` is missing, or the Heroku domain is not in the reCAPTCHA domains |
| "You did not solve the captcha" although it was ticked | `RECAPTCHA_SECRET_KEY` is missing or belongs to a different key pair |
| Application error | Check the Heroku logs (More → View logs). Often a config var is missing or the database needs a reset |
| Participants can see the demo page | `OTREE_AUTH_LEVEL` is not `STUDY` |
| The videos don't play | The Dropbox link is down or over its bandwidth limit |
