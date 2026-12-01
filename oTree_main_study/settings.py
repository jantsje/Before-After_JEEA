from os import environ

# Main study (2026): "Paying for the order of an emotional appeal", row-by-row price list.
# See README.md in this folder for deployment.

SESSION_CONFIGS = [
    # THE STUDY. Part 1 (real-effort task, with reCAPTCHA) + Part 2 (Emotional or Control arm, 5:2) + survey.
    # Before launch, replace cc_code and error_code by the Prolific completion code and screen-out code.
    dict(
        name='rowwise_study',
        display_name='Main study (row-by-row price list)',
        app_sequence=['RET', 'rowwise_emotional', 'rowwise_control'],
        num_demo_participants=7,
        target_emotional=500,
        target_control=200,
        min_correct=6,           # puzzles needed in Part 1 to continue
        part2_same_draw=True,    # all Part 2 payments depend on the same 1-in-5 draw
        cc_code="FILL_IN_PROLIFIC_COMPLETION_CODE",
        error_code="FILL_IN_PROLIFIC_SCREENOUT_CODE",
    ),
    # Testing only: Part 2 without Part 1, same settings
    dict(
        name='rowwise_part2',
        display_name='TEST: Part 2 only',
        app_sequence=['rowwise_emotional', 'rowwise_control'],
        num_demo_participants=7,
        target_emotional=500,
        target_control=200,
        part2_same_draw=True,
        cc_code="TEST",
        error_code="TEST",
    ),
    # Bot tests: otree test rowwise_test 70 / otree test rowwise_test_control 14
    dict(
        name='rowwise_test',
        display_name='TEST: bots',
        app_sequence=['rowwise_emotional', 'rowwise_control'],
        num_demo_participants=7,
        target_emotional=500,
        target_control=200,
        cc_code="TEST",
        error_code="TEST",
    ),
    dict(
        name='rowwise_test_control',
        display_name='TEST: bots, Control arm',
        app_sequence=['rowwise_emotional', 'rowwise_control'],
        num_demo_participants=3,
        force_treatment='Control',
        cc_code="TEST",
        error_code="TEST",
    ),
]

SESSION_CONFIG_DEFAULTS = dict(
    real_world_currency_per_point=1.00, participation_fee=0.00, doc=""
)

PARTICIPANT_FIELDS = ['number', 'is_dropout', 'treatment']

SESSION_FIELDS = ['params']

LANGUAGE_CODE = 'en'

REAL_WORLD_CURRENCY_CODE = 'USD'
USE_POINTS = True

ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = environ.get('OTREE_ADMIN_PASSWORD')

DEMO_PAGE_INTRO_HTML = """
Main study (row-by-row price list).
"""

# Secrets are set as Heroku config vars, never in this file (the repository is public).
# reCAPTCHA v2 keys: RECAPTCHA_SITE_KEY and RECAPTCHA_SECRET_KEY.
# Locally both are empty and the Welcome page skips the captcha check (see RET/__init__.py).
RECAPTCHA_SITE_KEY = environ.get('RECAPTCHA_SITE_KEY', '')
RECAPTCHA_SECRET_KEY = environ.get('RECAPTCHA_SECRET_KEY')

SECRET_KEY = environ.get('OTREE_SECRET_KEY', 'local-testing-only')

INSTALLED_APPS = ['otree']

DEBUG = False
