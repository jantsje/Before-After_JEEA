from otree.api import *
import random

doc = """
Row-by-row version of the main study (separate experiment, session config rowwise_study). Copied from
main_emotional on 20 Nov 2026; only the price list and its instructions differ:
- no help buttons above the table. Participants fill in the 11 decisions one at a time, from decision 1 down;
  the decisions below the current one are greyed out and open one by one, each with a short pop-up saying how
  it differs from the decision above;
- a switch back (Option 2 in one decision, Option 1 in the next) triggers a pop-up at once (keep or change);
- on Next, an inconsistent table gets the warning pop-up (revise / submit as it is) and a consistent table
  the one-sentence confirmation pop-up, as in main_emotional.
The help-button fields (helper, n_helper_clicks, n_contradictions, n_contradictions_kept, helper_order) are kept
for a common data format but stay empty / 0. A table that takes every bonus (switch_index 1) gets an extra
question in the confirmation pop-up: indifferent, or a slight preference for the order chosen in decision 6.
"Indifferent" gives WTP band 0 (as "I don't mind" in main_emotional), a slight preference band 1.

This app and rowwise_control are the same code; they differ only in C.ARM and C.NAME_IN_URL
(run ./sync_rowwise_control_app.sh after editing this app). Arm assignment as in main_emotional.
"""

# ----------------------------------------------------------------------------------------------------------------
# Arm-specific settings. This block is the only part that differs between main_emotional and main_control.
# ----------------------------------------------------------------------------------------------------------------
ARM = 'Emotional'
NAME_IN_URL = 'rowwise_emotional'
# ----------------------------------------------------------------------------------------------------------------

ARMS = {
    'Emotional': dict(
        tv='Charity Video',
        tv_link="https://www.dropbox.com/scl/fi/zzbv5vzhwkhmmeqxmka8x/charity_nohashtag.mp4?rlkey=fjy4wgwiqo8hlz1jtxbk34xji&raw=1",
        tv_description='part of a campaign by "Save the Children", it shows the struggles of a nine-year-old girl '
                       'when her city becomes a warzone. As the political conflict escalates, the girl and her family '
                       'experience increasingly traumatic hardships and perils.',
        q4_label="5. True or false: the Charity Video is an emotional video related to the charity, "
                 "while the Grass Video describes how grass grows.",
        # Attention questions on the treatment video (pilot): label, and whether "True" is the correct answer
        attn=[("...a girl blowing some candles.", True),
              ("...a gas mask.", True),
              ("...a girl on an airplane.", False)],
    ),
    'Control': dict(
        tv='Wave Video',
        # Wave video and its attention questions as in the earlier experiment (app BeforeAfter_Skip_Control)
        tv_link="https://www.dropbox.com/scl/fi/2whh3prl49hu98ofjnyxp/HowWavesWork.mp4?rlkey=hppqavmangdnt9ttj43931iug&raw=1",
        tv_description='this video explains how waves are formed, the types of waves that exist, and how different '
                       'factors affect the behaviour of water in the ocean.',
        q4_label="5. True or false: the Wave Video explains how ocean waves work, "
                 "while the Grass Video describes how grass grows.",
        attn=[("... three types of ocean waves.", True),
              ("...a surfer surfing down a wave.", True),
              ("...children building sand castles on a beach.", False)],
    ),
}
A = ARMS[ARM]


class C(BaseConstants):
    NAME_IN_URL = NAME_IN_URL
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1
    NUM_ROWS = 11
    ARM = ARM

    # Videos (mp4). TV = treatment video: Charity Video (Emotional) or Wave Video (Control)
    TV = A['tv']                               # 'Charity Video' or 'Wave Video'
    TV_LINK = A['tv_link']
    TV_DESCRIPTION = A['tv_description']
    ALT = 'Grass Video'
    ALT_LINK = "https://www.dropbox.com/s/iebfy6fzuewtk34/grass.mp4?raw=1"

    # Labels shown to participants
    LABEL_ALT = 'Grass video first'
    LABEL_TV = A['tv'].split()[0] + ' video first'      # 'Charity video first' or 'Wave video first'
    ORDER_ALT = (f'the Grass Video first and the {A["tv"]} after your choice between Option A and Option B')
    ORDER_TV = (f'the {A["tv"]} first and the Grass Video after your choice between Option A and Option B')

    # Full price list (raw layout, row 1 first): bonus on Option 1 in rows 1-5, none in row 6, Option 2 in rows 7-11
    BONUS_1 = [0.50, 0.20, 0.10, 0.05, 0.02, 0, 0, 0, 0, 0, 0]
    BONUS_2 = [0, 0, 0, 0, 0, 0, 0.02, 0.05, 0.10, 0.20, 0.50]
    SHOWN_BONUSES = [0.02, 0.05, 0.10, 0.20, 0.50]      # bonus amounts on one side, in increasing order

    # WTP bands 0-6 (Section 6 of the change list): lower bound, upper bound (None = open), value for the test
    WTP_LOWER = [0, 0, 0.02, 0.05, 0.10, 0.20, 0.50]
    WTP_UPPER = [0, 0.02, 0.05, 0.10, 0.20, 0.50, None]
    WTP_MID = [0, 0.01, 0.035, 0.075, 0.15, 0.35, 0.50]

    # Beliefs about others: paid if the guess is within BELIEF_TOL of the realized number (per 100)
    BELIEF_PRIZE = 0.10  # £ per correct guess (10 pence)
    BELIEF_TOL = 10      # +/- tolerance, in participants out of 100

    # Selection probabilities: rows 1 and 11 with 27.5% each, rows 2-10 with 5% each (as in the pilot)
    PROB_EXTREME = 0.55 / 2
    PROB_MIDDLE = 0.45 / (NUM_ROWS - 2)
    ROW_WEIGHTS = [PROB_EXTREME] + [PROB_MIDDLE] * (NUM_ROWS - 2) + [PROB_EXTREME]

    # Treatment assignment: blocks of 7 arrivals (5 Emotional, 2 Control, random order within the block)
    BLOCK = ['Emotional'] * 5 + ['Control'] * 2

    # Comprehension example (TimingInstructions): the example person prefers Option 1's order and
    # switches to Option 2 from a bonus of £0.10 on (Option 1 in decisions 1-8, Option 2 in decisions 9-11).
    EX_NUM_OPT1 = 8
    COMP1_ROW = 10               # question 1: decision 10 (Option 2 + £0.20) -> Option 2's order, bonus £0.20
    COMP2_ROW = 3                # question 2: decision 3 (Option 1 + £0.10) -> Option 1's order, bonus £0.10


def money(x):
    return f"£{x:.2f}"


# Part 2 comprehension: correct answers for q1A, q1B, q2_when, q3_avoid, q4_videos
Q1A_CORRECT = 1   # (me: 5, charity: 0)
Q1B_CORRECT = 1   # (me: 1, charity: 8)
Q2_CORRECT = 2    # the A/B choice is made in between the two videos
Q3_CORRECT = 2    # both videos are always watched; only the order is chosen
Q4_CORRECT = 1    # True

# Price-list comprehension: correct answers (positions in the choice lists built in comp_q1_choices / comp_q2_choices)
COMP1_CORRECT = 2
COMP2_CORRECT = 4

CHARITY_QUESTIONS = ['controlq1', 'controlq2', 'controlq3']          # treatment video (Charity or Wave)
ALT_QUESTIONS = ['controlq_presenter', 'controlq_drawing', 'controlq_woman']


class Subsession(BaseSubsession):
    pass


def creating_session(subsession):
    # Which order is Option 1 in the decision table: drawn once per participant
    for p in subsession.get_players():
        p.mpl_option1 = random.choice(['AltEmot', 'EmotAlt'])


class Group(BaseGroup):
    pass


def make_field3(label):
    return models.IntegerField(choices=[[0, 'False'], [1, 'True']], label=label, widget=widgets.RadioSelect)


def make_attn(i):
    # Attention question i (0-2) on the treatment video; stored as 1 = correct answer, as in the pilot
    label, true_is_correct = A['attn'][i]
    choices = [[0, 'False'], [1, 'True']] if true_is_correct else [[1, 'False'], [0, 'True']]
    return models.IntegerField(choices=choices, label=label, widget=widgets.RadioSelect)


def make_emotion(label):
    return models.IntegerField(label=label, choices=[1, 2, 3, 4, 5], widget=widgets.RadioSelectHorizontal)


def make_slider(label):
    # blank=True so the page can give its own message if a slider was not touched (see error_message on the page)
    return models.IntegerField(label=label, min=0, max=100, blank=True)


def make_choice():
    return models.IntegerField(choices=[1, 2])   # 1 = Option 1, 2 = Option 2


class Player(BasePlayer):
    treatment = models.StringField()     # 'Emotional' or 'Control' (same value in both apps)

    # Which order is Option 1 in the decision table
    mpl_option1 = models.StringField()  # 'AltEmot' or 'EmotAlt'

    # Part 2 comprehension questions
    q1A = models.IntegerField(label="1. Option A pays: ", choices=[[0, '(me: 0, charity: 5)'], [1, '(me: 5, charity: 0)'], [2, '(me: 1, charity: 4)'], [3, '(me: 1, charity: 8)'], [4, '(me: 4, charity: 0)']])
    q1B = models.IntegerField(label="2. Option B pays: ", choices=[[0, '(me: 0, charity: 8)'], [1, '(me: 1, charity: 8)'], [2, '(me: 0, charity: 5)'], [3, '(me: 4, charity: 0)'], [4, '(me: 1, charity: 4)']])
    q2_when = models.IntegerField(
        label="3. When do you make your choice between Option A and Option B?",
        choices=[[1, 'Before watching either video'],
                 [2, 'In between the two videos'],
                 [3, 'After watching both videos']],
    )
    q3_avoid = models.IntegerField(
        label="4. Can you avoid watching either of the two videos?",
        choices=[[1, 'Yes, the second video is skipped once I have made my choice between Option A and Option B'],
                 [2, 'No, you watch both videos in any case; you only decide which one you watch first']],
    )
    q4_videos = models.IntegerField(label=A['q4_label'], choices=[[1, 'True'], [0, 'False']])

    # Beliefs (before the price list and before any video). Question texts are in Beliefs.html.
    belief_others_charity = models.IntegerField(min=0, max=100, label=f"Of 100 who watch the {C.TV} first, how many donate?")
    belief_others_alt = models.IntegerField(min=0, max=100, label="Of 100 who watch the Grass Video first, how many donate?")
    belief_self_charity = make_slider(f"Likelihood of donating if the {C.TV} is watched first")
    belief_self_alt = make_slider("Likelihood of donating if the Grass Video is watched first")
    honeypot = models.StringField(blank=True)

    # Price-list comprehension (choices depend on the layout: see comp_q1_choices, comp_q2_choices)
    comp_q1 = models.IntegerField(label=f"1. Suppose the computer selects decision {C.COMP1_ROW} (Option 2 + {money(C.BONUS_2[C.COMP1_ROW - 1])}). What happens for this person?")
    comp_q2 = models.IntegerField(label=f"2. Suppose instead that the computer selects decision {C.COMP2_ROW} (Option 1 + {money(C.BONUS_1[C.COMP2_ROW - 1])}). What happens for this person?")
    comp_wrong = models.IntegerField(initial=0)  # number of failed attempts before passing

    # Order decision: the 11 rows of the price list (raw layout: 1 = Option 1, 2 = Option 2)
    choice_1 = make_choice()
    choice_2 = make_choice()
    choice_3 = make_choice()
    choice_4 = make_choice()
    choice_5 = make_choice()
    choice_6 = make_choice()
    choice_7 = make_choice()
    choice_8 = make_choice()
    choice_9 = make_choice()
    choice_10 = make_choice()
    choice_11 = make_choice()
    # Help buttons above the table (final state at submission) and how they were used
    helper = models.IntegerField(blank=True)             # 1 = prefers A, 2 = prefers C, 0 = doesn't mind; empty if none selected
    n_helper_clicks = models.IntegerField(initial=0)     # times a help button was selected
    n_contradictions = models.IntegerField(initial=0)    # times the "contradicts your preference" pop-up appeared
    n_contradictions_kept = models.IntegerField(initial=0)  # ... and the participant kept the change (help selection cleared)
    helper_order = models.StringField(blank=True)        # random order of the help buttons on screen, e.g. '201' (values as in helper)
    n_inconsistent_warnings = models.IntegerField(initial=0)  # times the "more than one switch" pop-up appeared on Next
    # Row-by-row version: pop-up shown as soon as a choice creates a switch back (Option 2, then Option 1 below it)
    n_backswitch_warnings = models.IntegerField(initial=0)   # times this pop-up appeared
    n_backswitch_kept = models.IntegerField(initial=0)       # ... and the participant kept the choice
    # Asked in the confirmation pop-up only if the table takes every bonus (single switch at decision 6 or 7,
    # switch_index 1): 1 = "I am indifferent", 2 = slight preference for the order chosen in decision 6
    indifferent = models.IntegerField(blank=True, choices=[1, 2])

    # Derived from the table
    direction = models.IntegerField()                    # preferred order without a bonus (choice in decision 6): 1 = A, 2 = C
    switch_index = models.IntegerField(blank=True)       # 1-5: k-th bonus (£0.02, ..., £0.50) for the other order at which it is first chosen; 6 = never; empty if not consistent
    mpl_first_try = models.StringField(blank=True)       # table at the first click on Next, raw layout, e.g. '11111111222'
    n_revisions = models.IntegerField(initial=0)         # clicks on "No, I want to change my answers"
    consistent = models.BooleanField()                   # True if the table switches at most once, from Option 1 to Option 2
    n_switches = models.IntegerField()                   # number of adjacent decisions with different choices
    switch_bonus = models.FloatField(blank=True)         # smallest bonus at which the other order is chosen; empty if never or not consistent
    wtp_band = models.IntegerField(blank=True)           # 0-6, see C.WTP_*; 0 = "doesn't mind" selected; empty if not consistent
    wtp_lower = models.FloatField(blank=True)
    wtp_upper = models.FloatField(blank=True)            # empty for band 6
    wtp_mid = models.FloatField(blank=True)

    # Implemented row
    paid_row = models.IntegerField()     # row drawn at random (1-11, raw layout)
    paid_option = models.IntegerField()  # 1 or 2: option chosen in that row
    imp_order = models.StringField()     # 'AltEmot' or 'EmotAlt': order implemented
    bonus_mpl = models.FloatField()      # bonus in £ from the drawn row

    # Choice between Option A and Option B (made in between the two videos)
    task1 = models.StringField(choices=['A', 'B'])
    time_choice = models.IntegerField(blank=True)

    # Attention questions (1 = correct answer). controlq1-3: treatment video; the others: Grass Video
    controlq1 = make_attn(0)
    controlq2 = make_attn(1)
    controlq3 = make_attn(2)
    controlq_presenter = make_field3(label="...a male presenter.")
    controlq_drawing = make_field3(label="...a drawing.")
    controlq_woman = models.IntegerField(choices=[[1, 'False'], [0, 'True']], label="...a woman.", widget=widgets.RadioSelect)
    sum_correct_charity = models.IntegerField()
    sum_correct_alt = models.IntegerField()
    number = models.IntegerField()                # 1 with prob 1%: failing the check only screens out if this is 1

    # Feedback
    q_feedback = models.LongStringField(label="Do you have any comments about this study?", blank=True)
    q_feedback_pilot = models.LongStringField(label="Was anything in the instructions unclear or confusing?", blank=True)

    # Payment
    payment_number = models.IntegerField()
    bonus_donation_participant = models.FloatField()
    bonus_donation_charity = models.FloatField()
    bonus_mpl_paid = models.FloatField()          # bonus_mpl if selected for payment (payment_number = 1), else 0
    total_payment = models.FloatField()           # bonus_donation_participant + bonus_mpl_paid (belief bonus added later, also only if selected)

    # Exit survey: emotions per video (1 = very weak, 5 = very high)
    sad_charity = make_emotion("Sadness")
    compassion_charity = make_emotion("Compassion")
    guilt_charity = make_emotion("Guilt")
    boredom_charity = make_emotion("Boredom")
    sad_alt = make_emotion("Sadness")
    compassion_alt = make_emotion("Compassion")
    guilt_alt = make_emotion("Guilt")
    boredom_alt = make_emotion("Boredom")

    # Temptation (0-100): experienced (exit survey) and anticipated (Beliefs page)
    tempt_donate_charity = make_slider(f"Tempted to donate while watching the {C.TV}")
    tempt_donate_alt = make_slider("Tempted to donate while watching the Grass Video")
    ant_tempt_donate_charity = make_slider(f"Expected to be tempted to donate while watching the {C.TV} (asked before any video)")
    ant_tempt_donate_alt = make_slider("Expected to be tempted to donate while watching the Grass Video (asked before any video)")

    # Counterfactual A/B choice had the order been reversed, and the reason for the preferred order
    cf_choice = models.StringField(
        choices=[['A', 'Option A (you: £5, charity: £0)'], ['B', 'Option B (you: £1, charity: £8)']],
        widget=widgets.RadioSelect, label="")
    reason_order = models.LongStringField(label="")

    # Donation behaviour and StC
    donationq = models.IntegerField(label="3. Are you already a donor for Save the Children?", choices=[[1, "Yes"], [0, "No"]])
    donationqother = models.IntegerField(label="4. Are you already a donor for any other charity?", choices=[[1, "Yes"], [0, "No"]])
    charityq = models.IntegerField(label="Do you think Save the Children is a charity worth donating?", choices=[1, 2, 3, 4, 5], widget=widgets.RadioSelectHorizontal)
    knowstc = models.IntegerField(label="Had you heard of Save the Children before this study?", choices=[[1, "Yes"], [0, "No"]])


# ================================================================================================================
# Treatment assignment (shared by main_emotional and main_control through session.vars)
# ================================================================================================================

def assign_treatment(player: Player):
    """Assign the participant to an arm the first time they reach Part 2. Blocks of 7 (5 E, 2 C), random order
    within a block. Once an arm has reached its target number of completions, everyone goes to the other arm.
    Session config: target_emotional, target_control; force_treatment (testing only)."""
    participant = player.participant
    if participant.vars.get('treatment'):      # already assigned (participant fields are stored in participant.vars)
        return
    session = player.session
    config = session.config
    if config.get('force_treatment'):
        arm = config['force_treatment']
    else:
        targets = {'Emotional': config.get('target_emotional', 500), 'Control': config.get('target_control', 200)}
        full = [a for a in targets if session.vars.get('completed_' + a, 0) >= targets[a]]
        if len(full) == 1:
            arm = 'Control' if full[0] == 'Emotional' else 'Emotional'
        else:
            block = list(session.vars.get('block') or [])
            if not block:
                block = C.BLOCK.copy()
                random.shuffle(block)
            arm = block.pop(0)
            session.vars['block'] = block
            session.vars['n_assigned_' + arm] = session.vars.get('n_assigned_' + arm, 0) + 1
    participant.treatment = arm


def in_arm(player: Player):
    # True if this app is the participant's arm. Called by every page, so the first page of Part 2 assigns the arm.
    assign_treatment(player)
    player.treatment = player.participant.treatment
    return player.treatment == C.ARM


class ArmPage(Page):
    @staticmethod
    def is_displayed(player: Player):
        return in_arm(player)


# ================================================================================================================
# Price list
# ================================================================================================================

def alt_is_opt1(player: Player):
    return player.mpl_option1 == 'AltEmot'


def order_of_option(player: Player, opt):
    # 'AltEmot' or 'EmotAlt' for Option 1 or 2
    if opt == 1:
        return player.mpl_option1
    return 'EmotAlt' if player.mpl_option1 == 'AltEmot' else 'AltEmot'


def option_of_order(player: Player, order):
    return 1 if order == player.mpl_option1 else 2


def order_of_direction(direction):
    return {1: 'AltEmot', 2: 'EmotAlt'}[direction]


def label_of_order(order):
    return C.LABEL_ALT if order == 'AltEmot' else C.LABEL_TV


def option_text(label, bonus):
    if bonus > 0:
        return f"{label} + {money(bonus)}"
    return label


def is_single_switch(choices):
    n_1 = choices.count(1)
    return choices == [1] * n_1 + [2] * (C.NUM_ROWS - n_1)


def analyse_table(player: Player, choices):
    """direction (1 = A, 2 = C, from decision 6) and switch_index (1-5 = k-th bonus for the other order at which it
    is first chosen, 6 = never). switch_index is only meaningful for a single-switch table."""
    n_1 = choices.count(1)
    p_opt = choices[5]                                   # choice in decision 6 (no bonus)
    direction = 1 if order_of_option(player, p_opt) == 'AltEmot' else 2
    # other order = Option 2 (bonus rows 7-11): first chosen in row n_1 + 1, i.e. position n_1 - 5
    # other order = Option 1 (bonus rows 5, 4, ..., 1): first chosen (lowest bonus) in row n_1, i.e. position 6 - n_1
    k = n_1 - 5 if p_opt == 1 else 6 - n_1
    return direction, k


def choices_string(choices):
    return ''.join(str(c) for c in choices)


def table_rows(player: Player, rows, choices=None):
    """Rows for a table: Option 1 on the left, Option 2 on the right (as in the pilot list)."""
    out = []
    for r in rows:
        d = dict(row=r,
                 option_1=option_text(label_of_order(order_of_option(player, 1)), C.BONUS_1[r - 1]),
                 option_2=option_text(label_of_order(order_of_option(player, 2)), C.BONUS_2[r - 1]),
                 field='choice_' + str(r))
        if choices is not None:
            d['opt1_checked'] = choices[r - 1] == 1
            d['opt2_checked'] = choices[r - 1] == 2
        out.append(d)
    return out


# Price-list comprehension: answers built from this participant's layout
def first_video_text(order):
    # Short answer text for the comprehension questions: which video comes first
    return f"{C.ALT if order == 'AltEmot' else C.TV} first"


def comp_q1_choices(player: Player):
    o1, o2 = order_of_option(player, 1), order_of_option(player, 2)
    b = money(C.BONUS_2[C.COMP1_ROW - 1])
    return [[1, f"{first_video_text(o1)}, no bonus"],
            [2, f"{first_video_text(o2)}, bonus {b}"],          # correct
            [3, f"{first_video_text(o2)}, no bonus"],
            [4, f"{first_video_text(o1)}, bonus {b}"]]


def comp_q2_choices(player: Player):
    o1, o2 = order_of_option(player, 1), order_of_option(player, 2)
    b = money(C.BONUS_1[C.COMP2_ROW - 1])
    return [[1, f"{first_video_text(o1)}, no bonus"],
            [2, f"{first_video_text(o2)}, no bonus"],
            [3, f"{first_video_text(o2)}, bonus {b}"],
            [4, f"{first_video_text(o1)}, bonus {b}"]]          # correct


def draw_and_implement(player: Player):
    """Draw paid_row and set paid_option, imp_order, bonus_mpl (Section 2.5)."""
    forced = player.session.config.get('force_paid_row')    # testing only
    player.paid_row = forced or random.choices(range(1, C.NUM_ROWS + 1), weights=C.ROW_WEIGHTS)[0]
    player.paid_option = getattr(player, 'choice_' + str(player.paid_row))
    player.imp_order = order_of_option(player, player.paid_option)
    bonus = C.BONUS_1 if player.paid_option == 1 else C.BONUS_2     # bonus belongs to the column, as in the pilot
    player.bonus_mpl = bonus[player.paid_row - 1]


def set_wtp(player: Player):
    k = player.switch_index
    player.switch_bonus = C.SHOWN_BONUSES[k - 1] if k <= 5 else None
    band = 0 if player.field_maybe_none('indifferent') == 1 else k   # 0 = "I am indifferent" in the pop-up (table then has k = 1)
    player.wtp_band = band
    player.wtp_lower = C.WTP_LOWER[band]
    player.wtp_upper = C.WTP_UPPER[band]
    player.wtp_mid = C.WTP_MID[band]


# ================================================================================================================
# Pages
# ================================================================================================================

def instructions_vars(player: Player):
    return dict(opt1_alt=alt_is_opt1(player),
                label_1=label_of_order(order_of_option(player, 1)),
                label_2=label_of_order(order_of_option(player, 2)))


class DInstructions(ArmPage):
    form_model = 'player'
    form_fields = ['q1A', 'q1B', 'q2_when', 'q3_avoid', 'q4_videos']

    @staticmethod
    def error_message(player: Player, values):
        if (values['q1A'] != Q1A_CORRECT or values['q1B'] != Q1B_CORRECT
                or values['q2_when'] != Q2_CORRECT or values['q3_avoid'] != Q3_CORRECT
                or values['q4_videos'] != Q4_CORRECT):
            return 'You did not answer all questions correctly. Please go back to the instructions and revise your answers.'

    @staticmethod
    def vars_for_template(player: Player):
        return instructions_vars(player)


SLIDER_ERROR = 'Please answer every question by clicking on the scale.'


class Beliefs(ArmPage):
    form_model = 'player'
    form_fields = ['belief_others_charity', 'belief_others_alt', 'belief_self_charity', 'belief_self_alt',
                   'ant_tempt_donate_charity', 'ant_tempt_donate_alt', 'honeypot']

    @staticmethod
    def vars_for_template(player: Player):
        # One block per video, each with two sliders (likelihood of donating, anticipated temptation)
        videos = [dict(name=C.TV, s='_charity'), dict(name=C.ALT, s='_alt')]
        for v in videos:
            v['sliders'] = [
                dict(field='belief_self' + v['s'], letter='a', text='How <b>likely</b> is it that you will donate?',
                     low='Certainly not', high='Certainly'),
                dict(field='ant_tempt_donate' + v['s'], letter='b',
                     text='How <b>tempted</b> do you <b>expect</b> to feel <b>to donate</b> while watching it?',
                     low='Not at all', high='Very much'),
            ]
        return dict(belief_pence=round(C.BELIEF_PRIZE * 100), videos=videos)

    @staticmethod
    def error_message(player: Player, values):
        # Server-side backup; slider.js already blocks submitting with an untouched slider
        for f in ['belief_self_charity', 'belief_self_alt', 'ant_tempt_donate_charity', 'ant_tempt_donate_alt']:
            if values[f] is None:
                return SLIDER_ERROR


class TimingInstructions(ArmPage):
    form_model = 'player'
    form_fields = ['comp_q1', 'comp_q2', 'comp_wrong']

    @staticmethod
    def vars_for_template(player: Player):
        # Example person: prefers Option 1's order; Option 1 in decisions 1-8, Option 2 in decisions 9-11
        ex = [1] * C.EX_NUM_OPT1 + [2] * (C.NUM_ROWS - C.EX_NUM_OPT1)
        v = instructions_vars(player)
        v.update(
            full_table=table_rows(player, range(1, C.NUM_ROWS + 1)),
            ex_table=table_rows(player, range(1, C.NUM_ROWS + 1), ex),
            ex_last_opt1=C.EX_NUM_OPT1,
            ex_switch_bonus=money(C.BONUS_2[C.EX_NUM_OPT1]),
            ex_last_bonus=money(C.BONUS_2[C.EX_NUM_OPT1 - 1]),
            min_bonus=money(C.SHOWN_BONUSES[0]),
            max_bonus=money(C.SHOWN_BONUSES[-1]),
            prob_extreme=f"{C.PROB_EXTREME * 100:g}%",
            prob_middle=f"{C.PROB_MIDDLE * 100:g}%",
        )
        return v

    @staticmethod
    def js_vars(player: Player):
        return dict(correct_q1=COMP1_CORRECT, correct_q2=COMP2_CORRECT)

    @staticmethod
    def error_message(player: Player, values):
        if values['comp_q1'] != COMP1_CORRECT or values['comp_q2'] != COMP2_CORRECT:
            return 'At least one answer is not correct. Please try again.'


def watching(order):
    first = C.ALT if order == 'AltEmot' else C.TV
    return f"watching the {first} first"


class OrderDecision(ArmPage):
    """The price list, filled in row by row (decisions open one at a time, each with a short pop-up). A switch back
    gets a pop-up at once. On Next, a consistent table gets a one-sentence confirmation pop-up; only its
    "Yes, this is correct" (or "Submit as it is" for an inconsistent table) submits."""
    form_model = 'player'
    form_fields = (['choice_' + str(r) for r in range(1, C.NUM_ROWS + 1)]
                   + ['n_backswitch_warnings', 'n_backswitch_kept', 'n_inconsistent_warnings', 'indifferent'])

    @staticmethod
    def vars_for_template(player: Player):
        return dict(rows=table_rows(player, range(1, C.NUM_ROWS + 1)))

    @staticmethod
    def js_vars(player: Player):
        return dict(
            num_rows=C.NUM_ROWS,
            bonus_1=[money(b) for b in C.BONUS_1],
            bonus_2=[money(b) for b in C.BONUS_2],
            bonus_1_num=C.BONUS_1,
            bonus_2_num=C.BONUS_2,
            bonuses=[money(b) for b in C.SHOWN_BONUSES],
            label={1: label_of_order(order_of_option(player, 1)), 2: label_of_order(order_of_option(player, 2))},
            watching={1: watching(order_of_option(player, 1)), 2: watching(order_of_option(player, 2))},
            video_first={1: (C.ALT if order_of_option(player, 1) == 'AltEmot' else C.TV),
                         2: (C.ALT if order_of_option(player, 2) == 'AltEmot' else C.TV)},
        )

    @staticmethod
    def live_method(player: Player, data):
        # 'submitted': first click on Next with a complete table (first try); 'revise': "Revise my choices" in the confirmation pop-up
        if data.get('type') == 'submitted' and not player.field_maybe_none('mpl_first_try'):
            table = str(data.get('table', ''))
            if len(table) == C.NUM_ROWS and set(table) <= {'1', '2'}:
                player.mpl_first_try = table
        elif data.get('type') == 'revise':
            player.n_revisions += 1

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        choices = [getattr(player, 'choice_' + str(r)) for r in range(1, C.NUM_ROWS + 1)]
        player.consistent = is_single_switch(choices)
        player.n_switches = sum(choices[i] != choices[i + 1] for i in range(C.NUM_ROWS - 1))
        direction, k = analyse_table(player, choices)
        player.direction = direction                         # choice in decision 6, also if not consistent
        if not player.field_maybe_none('mpl_first_try'):     # backup if the live message did not arrive
            player.mpl_first_try = choices_string(choices)
        if not (player.consistent and k == 1):
            player.indifferent = None                        # only asked for tables that take every bonus
        if player.consistent:
            player.switch_index = k
            set_wtp(player)
        draw_and_implement(player)
        player.participant.vars['imp_order'] = player.imp_order
        player.participant.vars['mpl_bonus'] = player.bonus_mpl


class Results(ArmPage):
    @staticmethod
    def vars_for_template(player: Player):
        choices = [getattr(player, 'choice_' + str(r)) for r in range(1, C.NUM_ROWS + 1)]
        return dict(
            selected_row=table_rows(player, [player.paid_row], choices)[0],
            order=C.ORDER_ALT if player.imp_order == 'AltEmot' else C.ORDER_TV,
            bonus_text=money(player.bonus_mpl),
            has_bonus=player.bonus_mpl > 0,
        )


def tv_first(player: Player):
    return player.imp_order == 'EmotAlt'


def video_is_tv(player: Player, k):
    # k = 1 (first video) or 2 (second video); True if that video is the treatment video
    return tv_first(player) if k == 1 else not tv_first(player)


def video_name(player: Player, k):
    return C.TV if video_is_tv(player, k) else C.ALT


def video_suffix(player: Player, k):
    # Field-name ending of the k-th video watched: '_charity' (treatment video) or '_alt'
    return '_charity' if video_is_tv(player, k) else '_alt'


def _alert_vars(player, k):
    if k == 1:
        nxt = 'After this video, you will make your choice between Option A (you: £5, charity: £0) and Option B (you: £1, charity: £8).'
    else:
        nxt = 'Your choice between Option A and Option B has been saved. You will now watch the second video.'
    return dict(position='first' if k == 1 else 'second', name=video_name(player, k), next_step=nxt)


def _video_vars(player, k):
    return dict(video_link=C.TV_LINK if video_is_tv(player, k) else C.ALT_LINK,
                position='first' if k == 1 else 'second')


class VideoAlert1(ArmPage):
    template_name = __name__ + '/VideoAlert.html'

    @staticmethod
    def vars_for_template(player: Player):
        return _alert_vars(player, 1)


class VideoAlert2(ArmPage):
    template_name = __name__ + '/VideoAlert.html'

    @staticmethod
    def vars_for_template(player: Player):
        return _alert_vars(player, 2)


class Video1(ArmPage):
    template_name = __name__ + '/Video.html'

    @staticmethod
    def vars_for_template(player: Player):
        return _video_vars(player, 1)


class Video2(ArmPage):
    template_name = __name__ + '/Video.html'

    @staticmethod
    def vars_for_template(player: Player):
        return _video_vars(player, 2)


class OptionChoice(ArmPage):
    form_model = 'player'
    form_fields = ['task1', 'time_choice']

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        player.participant.vars['task1'] = player.task1


class Attention(ArmPage):
    form_model = 'player'
    form_fields = CHARITY_QUESTIONS + ALT_QUESTIONS

    @staticmethod
    def vars_for_template(player: Player):
        return dict(tv_first=tv_first(player))

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        player.sum_correct_charity = sum(getattr(player, f) for f in CHARITY_QUESTIONS)
        player.sum_correct_alt = sum(getattr(player, f) for f in ALT_QUESTIONS)
        player.number = random.choices([1, 0], weights=(1, 99), k=1)[0]


def failed(player: Player):
    # Failed = at most 2 of the 3 questions right for either video, and the 1% draw is 1 (as in the pilot)
    return (player.sum_correct_charity <= 2 or player.sum_correct_alt <= 2) and player.number == 1


class FailedAttention(ArmPage):
    @staticmethod
    def is_displayed(player: Player):
        return in_arm(player) and failed(player)

    @staticmethod
    def vars_for_template(player: Player):
        error_code = player.session.config.get('error_code', '')
        return dict(errorlink="https://app.prolific.co/submissions/complete?cc=" + str(error_code))


EMOTIONS = ['sad', 'compassion', 'guilt', 'boredom']
EMOTION_LABELS = {'sad': 'Sadness', 'compassion': 'Compassion', 'guilt': 'Guilt', 'boredom': 'Boredom'}


def emotion_order(player: Player):
    # Random order of the emotions, drawn once per participant and kept the same for both videos
    if 'emo_order' not in player.participant.vars:
        order = EMOTIONS.copy()
        random.shuffle(order)
        player.participant.vars['emo_order'] = order
    return player.participant.vars['emo_order']


class Emotions(ArmPage):
    # Emotions (4 per video) and experienced temptation to donate (slider), per video, on one page
    form_model = 'player'
    form_fields = ([e + '_charity' for e in EMOTIONS] + [e + '_alt' for e in EMOTIONS]
                   + ['tempt_donate_charity', 'tempt_donate_alt'])

    @staticmethod
    def vars_for_template(player: Player):
        videos = []
        for k, position in [(1, 'first'), (2, 'second')]:
            s = video_suffix(player, k)
            rows = [dict(field=e + s, label=EMOTION_LABELS[e]) for e in emotion_order(player)]
            videos.append(dict(name=video_name(player, k), position=position, rows=rows, donate='tempt_donate' + s))
        return dict(videos=videos)

    @staticmethod
    def error_message(player: Player, values):
        # Server-side backup; slider.js already blocks submitting with an untouched slider
        for f in ['tempt_donate_charity', 'tempt_donate_alt']:
            if values[f] is None:
                return SLIDER_ERROR


class Reasons(ArmPage):
    form_model = 'player'
    form_fields = ['cf_choice', 'reason_order', 'donationq', 'donationqother']

    @staticmethod
    def vars_for_template(player: Player):
        # Question 2 refers to the preferred order: "I don't mind" if that help button was selected at the end,
        # otherwise the choice in decision 6 (no bonus)
        pref_first = None if player.field_maybe_none('indifferent') == 1 else {1: C.ALT, 2: C.TV}[player.direction]
        return dict(first=video_name(player, 1), second=video_name(player, 2), pref_first=pref_first)


class Donation_behaviourq(ArmPage):
    form_model = 'player'
    form_fields = ['charityq', 'knowstc']


class Feedback(ArmPage):
    form_model = 'player'
    form_fields = ['q_feedback', 'q_feedback_pilot']

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        # One draw for all of Part 2: the A/B choice, the decision-table bonus and the belief bonus are paid only if 1
        player.payment_number = random.choices([1, 0], weights=(20, 80), k=1)[0]   # 1 in 5
        if player.payment_number == 1 and player.task1 == 'A':
            player.bonus_donation_participant, player.bonus_donation_charity = 5, 0
        elif player.payment_number == 1 and player.task1 == 'B':
            player.bonus_donation_participant, player.bonus_donation_charity = 1, 8
        else:
            player.bonus_donation_participant, player.bonus_donation_charity = 0, 0
        player.bonus_mpl_paid = player.bonus_mpl if player.payment_number == 1 else 0
        player.total_payment = player.bonus_donation_participant + player.bonus_mpl_paid
        # Completion count per arm, used by assign_treatment to stop assigning to an arm that reached its target
        key = 'completed_' + C.ARM
        player.session.vars[key] = player.session.vars.get(key, 0) + 1


class Back(ArmPage):
    @staticmethod
    def js_vars(player: Player):
        cc_code = player.session.config.get('cc_code', '')
        return dict(completionlink="https://app.prolific.co/submissions/complete?cc=" + str(cc_code))

    @staticmethod
    def vars_for_template(player: Player):
        return dict(
            payment_text=money(player.bonus_donation_participant),
            bonus_text=money(player.bonus_mpl),
            total_text=money(player.total_payment),
            has_bonus=player.bonus_mpl > 0,
            belief_pence=round(C.BELIEF_PRIZE * 100),
        )


page_sequence = [
    DInstructions,
    Beliefs,
    TimingInstructions,
    OrderDecision,
    Results,
    VideoAlert1,
    Video1,
    OptionChoice,
    VideoAlert2,
    Video2,
    Attention,
    FailedAttention,
    Emotions,
    Reasons,
    Donation_behaviourq,
    Feedback,
    Back,
]
