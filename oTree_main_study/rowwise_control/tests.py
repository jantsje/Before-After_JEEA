from otree.api import *
from . import *

# Run with e.g.:  otree test rowwise_test 70
# Row-by-row version: no help buttons (helper stays empty). The same file is used in rowwise_emotional and
# rowwise_control. A bot plays this app only if the participant is in
# this app's arm (C.ARM); otherwise every page is skipped.
#
# Bots do not run JavaScript, so they do not test: the screens and pop-ups of OrderDecision (help buttons, warnings,
# "Change my preferred order", "No, I want to change my answers"), the sliders, or the NEXT button after a video.
# Check those by hand in the browser.

# Cases from Section 8 of the change list, adapted to the full price list with help buttons.
# direction: 1 = A (Grass first), 2 = C (treatment video first). k = position (1-5) of the bonus for the other
# order (£0.02 ... £0.50) at which it is first chosen; 6 = never. helper: help button selected at the end (None = none).
# table: a fixed table (raw layout) instead of one built from direction and k.
CASES = {
    'C_switch_002': dict(direction=2, k=1, helper=None, revise=False, indifferent=2),   # "slight preference"         # switches already at £0.02
    'C_switch_010': dict(direction=2, k=3, helper=None, revise=False),        # intermediate
    'A_never_no_helper': dict(direction=1, k=6, helper=None, revise=False),   # never switches; table filled directly
    'A_switch_005_revised': dict(direction=1, k=2, helper=None, revise=True, first_k=5),   # one revision
    'every_bonus': dict(direction=None, k=1, helper=None, every_bonus=True, revise=False, indifferent=1),  # takes every bonus, "indifferent" 
    'every_bonus_revised': dict(direction=None, k=1, helper=None, every_bonus=True, revise=True, first_k=1, indifferent=2),
    # More than one switch, submitted after the warning ("Submit as it is"); raw layout
    'multi_switch': dict(direction=None, k=None, helper=None, revise=False, table=[1, 1, 1, 2, 1, 1, 2, 2, 1, 2, 2]),
}


def build_table(player, direction, k):
    """Full table (raw layout) for a preferred order and switching point, built independently of the app code."""
    pref_order = 'AltEmot' if direction == 1 else 'EmotAlt'
    p_opt = 1 if player.mpl_option1 == pref_order else 2
    o_opt = 3 - p_opt
    o_rows = [7, 8, 9, 10, 11] if o_opt == 2 else [5, 4, 3, 2, 1]     # bonus on the other order, increasing
    table = [p_opt] * 11
    for pos, r in enumerate(o_rows, start=1):
        if pos >= k:
            table[r - 1] = o_opt
    return table


def check_no_charity_video(html):
    # Section 8: in Control, no text mentions the charity video (the donation decision mentions Save the Children)
    if C.ARM == 'Control':
        assert 'charity video' not in html.lower(), 'Control page mentions the charity video'


class PlayerBot(Bot):
    cases = list(CASES)

    def play_round(self):
        if not in_arm(self.player):
            return
        case = CASES[self.case]

        # ---- Part 2 instructions and comprehension ----
        yield SubmissionMustFail(DInstructions, dict(q1A=0, q1B=Q1B_CORRECT, q2_when=Q2_CORRECT,
                                                     q3_avoid=Q3_CORRECT, q4_videos=Q4_CORRECT))
        assert 'Payment of Part 2' in self.html
        yield DInstructions, dict(q1A=Q1A_CORRECT, q1B=Q1B_CORRECT, q2_when=Q2_CORRECT,
                                  q3_avoid=Q3_CORRECT, q4_videos=Q4_CORRECT)
        assert self.player.treatment == C.ARM == self.participant.treatment
        check_no_charity_video(self.html)

        # ---- Beliefs ----
        beliefs = dict(belief_others_charity=60, belief_others_alt=40, belief_self_charity=70, belief_self_alt=30,
                       ant_tempt_donate_charity=50, ant_tempt_donate_alt=10, honeypot='')
        yield SubmissionMustFail(Beliefs, {**beliefs, 'belief_others_charity': 101})
        yield SubmissionMustFail(Beliefs, {**beliefs, 'belief_self_alt': None})
        yield Beliefs, beliefs
        check_no_charity_video(self.html)

        # ---- Price-list instructions and comprehension ----
        yield SubmissionMustFail(TimingInstructions, dict(comp_q1=1, comp_q2=COMP2_CORRECT, comp_wrong=0))
        yield SubmissionMustFail(TimingInstructions, dict(comp_q1=COMP1_CORRECT, comp_q2=3, comp_wrong=0))
        yield TimingInstructions, dict(comp_q1=COMP1_CORRECT, comp_q2=COMP2_CORRECT, comp_wrong=1)
        check_no_charity_video(self.html)

        # ---- Order decision ----
        if 'table' in case:
            table = case['table']
            case = dict(case, direction=1 if (self.player.mpl_option1 == 'AltEmot') == (table[5] == 1) else 2)
        elif case.get('every_bonus'):
            # Takes every bonus; decision 6 (no bonus) here: Option 1
            table = [1] * 5 + [1] + [2] * 5
            case = dict(case, direction=1 if self.player.mpl_option1 == 'AltEmot' else 2)
        else:
            table = build_table(self.player, case['direction'], case['k'])
        fields = {f'choice_{r}': table[r - 1] for r in range(1, 12)}
        extra = dict(n_backswitch_warnings=1 if 'table' in case else 0, n_backswitch_kept=1 if 'table' in case else 0,
                     n_inconsistent_warnings=1 if 'table' in case else 0, indifferent=case.get('indifferent'))
        # What the page's JavaScript sends: the table at the first click on Next, then a revision
        if case['revise']:
            first = (table if case.get('every_bonus') else build_table(self.player, case['direction'], case['first_k']))
            OrderDecision.live_method(self.player, dict(type='submitted', table=''.join(map(str, first))))
            OrderDecision.live_method(self.player, dict(type='revise'))
            OrderDecision.live_method(self.player, dict(type='submitted', table=''.join(map(str, table))))  # ignored
        yield OrderDecision, {**fields, **extra}
        self.check_order_decision(case, table)
        check_no_charity_video(self.html)

        # ---- Result, videos, A/B choice ----
        assert ('if you are selected for' in self.html) == (self.player.bonus_mpl > 0)
        yield Results
        check_no_charity_video(self.html)
        yield VideoAlert1
        yield Submission(Video1, check_html=False)   # NEXT only appears after the video ends in a real browser
        yield SubmissionMustFail(OptionChoice, dict(task1='C', time_choice=3))
        yield OptionChoice, dict(task1='B', time_choice=3)
        yield VideoAlert2
        yield Submission(Video2, check_html=False)
        check_no_charity_video(self.html)

        # ---- Attention (all correct, so FailedAttention is skipped) ----
        yield Attention, dict(controlq1=1, controlq2=1, controlq3=1,
                              controlq_presenter=1, controlq_drawing=1, controlq_woman=1)
        assert self.player.sum_correct_charity == 3 and self.player.sum_correct_alt == 3
        check_no_charity_video(self.html)

        # ---- Exit survey ----
        emotions = {f'{e}_{v}': 3 for e in EMOTIONS for v in ['charity', 'alt']}
        assert len(emotions) == 8
        yield SubmissionMustFail(Emotions, {**emotions, 'tempt_donate_charity': 40})   # untouched slider
        yield Emotions, {**emotions, 'tempt_donate_charity': 40, 'tempt_donate_alt': 10}
        check_no_charity_video(self.html)
        yield Reasons, dict(cf_choice='A', reason_order='no reason', donationq=0, donationqother=1)
        yield Donation_behaviourq, dict(charityq=4, knowstc=1)
        yield Feedback, dict(q_feedback='fine', q_feedback_pilot='')
        check_no_charity_video(self.html)

        # ---- Payment: one 1-in-5 draw for all of Part 2 ----
        p = self.player
        if p.payment_number == 1:
            assert (p.bonus_donation_participant, p.bonus_donation_charity) == (1, 8)
            assert p.bonus_mpl_paid == p.bonus_mpl
            assert 'You have been selected for payment of Part 2' in self.html
        else:
            assert (p.bonus_donation_participant, p.bonus_donation_charity) == (0, 0)
            assert p.bonus_mpl_paid == 0 and p.total_payment == 0
            assert 'You have not been selected for payment of Part 2' in self.html
        assert p.total_payment == p.bonus_donation_participant + p.bonus_mpl_paid
        assert self.session.vars['completed_' + C.ARM] >= 1

    def check_order_decision(self, case, table):
        p = self.player
        d, k = case['direction'], case['k']
        choices = [getattr(p, 'choice_' + str(r)) for r in range(1, C.NUM_ROWS + 1)]
        assert choices == table
        assert p.field_maybe_none('helper_order') is None and p.n_helper_clicks == 0
        assert p.n_backswitch_warnings == p.n_backswitch_kept == (1 if 'table' in case else 0)
        assert p.n_switches == sum(choices[i] != choices[i + 1] for i in range(10))
        assert p.direction == d
        assert p.field_maybe_none('helper') == case['helper']
        if 'table' in case:                   # more than one switch: no switching point or WTP band
            assert not p.consistent and p.n_switches > 1
            assert all(p.field_maybe_none(f) is None for f in
                       ['switch_index', 'switch_bonus', 'wtp_band', 'wtp_lower', 'wtp_upper', 'wtp_mid'])
            self.check_implementation(case, choices)
            return
        assert p.n_switches <= 1 and p.consistent
        assert p.switch_index == k

        # First try and revisions
        if case['revise']:
            assert p.n_revisions == 1
            first = table if case.get('every_bonus') else build_table(p, d, case['first_k'])
            assert p.mpl_first_try == ''.join(map(str, first))
        else:
            assert p.n_revisions == 0
            assert p.mpl_first_try == ''.join(map(str, table))

        # WTP band (Section 6); band 0 = "I am indifferent" in the confirmation pop-up
        assert p.field_maybe_none('indifferent') == case.get('indifferent')
        band = 0 if case.get('indifferent') == 1 else k
        assert p.wtp_band == band
        assert (p.wtp_lower, p.field_maybe_none('wtp_upper'), p.wtp_mid) == (
            [0, 0, 0.02, 0.05, 0.10, 0.20, 0.50][band],
            [0, 0.02, 0.05, 0.10, 0.20, 0.50, None][band],
            [0, 0.01, 0.035, 0.075, 0.15, 0.35, 0.50][band])
        assert p.field_maybe_none('switch_bonus') == {1: 0.02, 2: 0.05, 3: 0.10, 4: 0.20, 5: 0.50}.get(k)

        self.check_implementation(case, choices)

    def check_implementation(self, case, choices):
        # Implementation for the drawn row (Section 2.5)
        p = self.player
        forced = self.session.config.get('force_paid_row')
        if forced:
            assert p.paid_row == forced
        assert p.paid_option == choices[p.paid_row - 1]
        expected_order = p.mpl_option1 if p.paid_option == 1 else ('EmotAlt' if p.mpl_option1 == 'AltEmot' else 'AltEmot')
        assert p.imp_order == expected_order
        assert p.bonus_mpl == (C.BONUS_1 if p.paid_option == 1 else C.BONUS_2)[p.paid_row - 1]
        if case.get('every_bonus') and p.paid_row != 6:
            assert p.bonus_mpl > 0          # takes every bonus: every bonus row gives the bonus
