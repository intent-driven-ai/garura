# Feature: Draw the screens that the person clicks through, following a design system for every flow for a feature

Serves: bi-39   ·   Stage: confirmed - 2026-12-28

## Intent
A person sees the screens of every live feature before they are built: as wireframes or designed pages, on a flow they open and click through, which shows each state, each refusal and how it meets the accessibility floor and follows one design system; or in text, as a row on one page they read at a glance [1].

## Context
- Who: the product decides whether there is a screen, writes the flows, the design system and the accessibility floor as the UX designer, and draws the pages [2] [3] [4]; a designer or a product owner opens and reads them [4]; a builder reads the design system and the floor [5] [6].
- Depends on: none.
- Read first: bi-39; the rules of Design the screens and flows.
- Out of scope: the wording of a refusal, which the product model owns; building a component or writing a style; auditing built screens, which later checks do; the person's yes, which Approve the screens on one page covers.

## Expectation
- What the person sees and enters:
  - Not delivered at light: its screens are text, with nothing to click, so there the product owner's "screens that the person clicks through" [1] are not met; a risky feature alone gets wireframes [78] [79].
  - For a product with no screen, one page: what the product is, the lines of the model that say so, and what would change the answer [7].
  - Each flow names its features, who, where they start and its pages; each screen its job, what stands on it, and its four states, each written or saying why it does not apply [8] [9].
  - In a state, a refusal by its row, such as "Book a visit > the time is taken", where it shows and where the focus goes; the drawn page shows that row's message there [10] [11].
  - Under each flow an Accessibility part, one line for each of the five; a line may follow the design system when the design system states it [12] [13].
  - The design system: Follows, Layout grid, Type scale, Colour roles, Spacing and Components used, with the navigation each person has and the states every screen shares when there are any [5] [14].
  - An index of every flow and screen by person, with their features; each flow one page, its states above each screen, with a desk and a phone width [15] [16]. A double-click opens it, and the person steps through by the screens' own buttons and links [17] [4].
  - With wireframes, grey pages; with designed pages, the product's colours, type and spacing, and a dark look only when the design system gives dark values [18] [19] [20].
  - For the features shown only in text, which need no flow, one page with a row for each screen: who, what it shows, what the person can do, its features, no cell blank [21] [22]. With wires, each screen drawn in text at most 60 characters wide and 20 lines, its main action marked, and a line saying what shows when empty and where each refusal shows [21] [23].
- When it is refused:
  - Design the screens > the check still fails after its one round of fixes
  - Draw the screens > a source cannot be drawn
- What the product keeps: the no-screen page [7]; a flow, its screens with their states, and its accessibility floor [8] [11] [12]; the design system [5]; a drawn page [4]; the page of screens [22].
- What it sends: nothing.
- Rules:

  **Whether there is a screen**
  - A product has a screen when a persona of its model uses it through a web page, an app, a kiosk or an email they act on; it has none when every user is another program or a developer [7].
  - With that page alone, the run ends with no stop for the person [24] [25].

  **The flows and their screens**
  - A feature shown as wireframes or designed pages needs a flow; a feature shown only in text needs a row on the page of screens instead [80].
  - A feature that is superseded or dropped gets no flow and may not be named [26].
  - In a flow of several features, each screen names the ones it serves [9].
  - A screen no live feature needs is not drawn [27].

  **Refusals**
  - A refusal the Actions table gives no message gets a proposed one, marked "(proposed)", with a question [10].
  - A refusal no person sees needs no place on a screen [28].
  - On the page of screens, the name of an action alone stands for all its refusals [23].

  **The accessibility floor**
  - The floor is WCAG 2.2 AA [6] [29].
  - Keyboard path: the Tab order, what each key does, no trap. Focus order: where focus lands when a screen opens, after an error, in and after a dialog. Labels: a visible label for each field, a name for each icon button, errors tied to their field. Contrast: never colour alone, targets at least 24 by 24 px. Motion: it stops when the person asks for less, nothing flashes over three times a second [6].

  **The design system**
  - What the repository already has is followed and named under Follows; when it has nothing, it says so and proposes the smallest set that does the job [5].
  - Components are named, never built [5] [30].
  - Fonts come from the repository or the person's machine, never from the network [5].

  **The pages to click through**
  - No page runs a script, loads anything or reaches outside its folder; every link leads somewhere and every input has a label [31].
  - A page that is not what its source gives now, or has no source, fails the check [32].
  - A source that cannot be drawn is named by its line and not written [33] (proven by [34]).

  **Designed pages, in the product's own look**
  - Text needs a contrast of 4.5:1 on what it stands on; borders and the focus ring 3:1 [35].
  - Every colour role needs a value, and the type scale the body and the main heading size [18].
  - Pages drawn as designed stay so until a person sets another value [36].

  **Screens in text**
  - When screen flows are off, the rows alone; the run names the page and ends [22] [37].
  - A feature shown only in text says on its own feature page what the person sees and enters [38].
  - A feature a flow already shows needs no row [39].
- Acceptance criteria:

  **Whether there is a screen**
  - Given the no-screen page alone, when the check runs, then it passes [40] (proven by [41])
  - Given a product no persona uses through a screen, when the design is done, then the no-screen page is the only change and the run ends [24] (proven by [42])
  - Must never: the no-screen page stands beside a flow or a page of screens [40] (proven by [43])
  - Must never: the no-screen page is blank [40] (not proven by a test)

  **The flows and their screens**
  - Given a live feature shown as wireframes or designed pages and on no flow, when the check runs, then it fails [26] (proven by [44])
  - Given a screen with no Error state, or a blank one, when the check runs, then it fails [9] (proven by [45])
  - Given an Error state that does not apply and says why, when the check runs, then it passes [9] (proven by [46])
  - Must never: a flow names a feature that is superseded, dropped or not in the model [26] (proven by [47])
  - Must never: a screen with no job, or showing nothing, passes [9] (proven by [48])
  - Must never: a flow or the design system is refused, or warned about, for its length [49] (proven by [50])
  - Must never: the page of screens is refused, or warned about, for its length [49] (proven by [51])

  **Refusals**
  - Given a refusal of a live feature named in no state of a flow that names the feature, when the check runs, then it fails [28] (proven by [52])
  - Given a state that names a row the Actions table does not hold, when the check runs, then it fails [28] (proven by [53])
  - Given a refusal named by its row, when the screens are drawn, then its message shows where the source says [11] (proven by [54])
  - Must never: a flow copies the message of a refusal [28] (proven by [55])
  - Must never: a message in a flow that does not name the feature counts for it [28] (proven by [56])

  **The accessibility floor**
  - Given a flow whose floor leaves out one of the five, when the check runs, then it fails [12] (proven by [57])
  - Given a flow with no Accessibility part, when the check runs, then it fails [12] (proven by [58])
  - Given a line that follows the design system, when the design system has no line for it, then the check fails [12] (proven by [59])
  - Must never: a drawn page holds an input with no label [60] (proven by [61])
  - Must never: a line of the floor with nothing after its name passes [13] (not proven by a test)

  **The design system**
  - Given a design system with a part missing or blank, when the check runs, then it fails [14] (proven by [62])
  - Given flows and no design system, when the check runs, then it fails [14] (proven by [63])
  - Given a state that follows the design system, when the design system gives no such shared state, then the check fails [64] (proven by [65])
  - Must never: a second colour set or type scale stands beside one the repository has [5] (not proven by a test)

  **The pages to click through**
  - Given two flows of one person, when they are drawn, then the index lists each flow and screen under that person with its features [15] (proven by [66])
  - Given a screen, when it is drawn, then each of its states can be seen [16] (proven by [67])
  - Given a page changed by hand, when the check runs, then it fails [32] (proven by [61])
  - Must never: a page holds a script or an address outside its folder [31] (proven by [61])
  - Must never: words of the product model run as code on a page [31] (proven by [68])

  **Designed pages, in the product's own look**
  - Given designed pages, when they are drawn, then they carry the design system's values, and wireframes are grey [18] (proven by [69])
  - Given dark values, when a role has none, then the check fails [18] (proven by [70])
  - Given pages drawn as designed, when they are drawn again with no value a person set, then they stay designed [36] (proven by [71])
  - Must never: a text colour below 4.5:1 on what it stands on passes [35] (proven by [72])
  - Must never: a colour role with no value passes [18] (proven by [72])

  **Screens in text**
  - Given wires, when a screen of the rows is not drawn or marks no main action, then the check fails [23] (proven by [73])
  - Given screen flows off, when the page holds the rows alone, then the check passes [22] (proven by [74])
  - Given a feature shown only in text whose own feature page does not say what the person sees, when the check runs, then it fails [38] (proven by [75])
  - Must never: the line under a drawing copies a refusal's message [23] (proven by [76])
  - Must never: a drawing over 75 characters wide or 25 lines passes [23] (proven by [77])
- Example: a patient books a visit in one flow: Pick a time, Check and book, Booked. Their chosen time is taken, so Pick a time shows the row's message above the free times, and focus moves there. The design system names the clinic's theme file under Follows, and Book a visit and Cancel a visit stand under Patient on the index. A library that reads dates has only developers as users, so its run writes one page saying so, and ends.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:6
- [2] code: garura:core/components/commands/design-ux/SKILL.md:47-56
- [3] code: garura:core/components/commands/design-ux/SKILL.md:47-52
- [4] code: garura:core/components/commands/design-ux/scripts/build_screens.py:1-12
- [5] code: garura:core/components/skills/author-ux-design/SKILL.md:85-117
- [6] code: garura:core/components/skills/author-ux-design/SKILL.md:195-211
- [7] code: garura:core/components/skills/author-ux-design/SKILL.md:41-50
- [8] code: garura:core/components/commands/design-ux/scripts/build_screens.py:8-58
- [9] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:298-343
- [10] code: garura:core/components/skills/author-ux-design/SKILL.md:185-188
- [11] code: garura:core/components/commands/design-ux/scripts/build_screens.py:762-795
- [12] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:336-342
- [13] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:288-295
- [14] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:659-663
- [15] code: garura:core/components/commands/design-ux/scripts/build_screens.py:997-1018
- [16] code: garura:core/components/commands/design-ux/scripts/build_screens.py:958-995
- [17] code: garura:core/components/commands/design-ux/reference/run.yaml:27
- [18] code: garura:core/components/commands/design-ux/scripts/build_screens.py:366-398
- [19] code: garura:core/components/commands/design-ux/scripts/build_screens.py:578-590
- [20] document: garura:README.md:23-26
- [21] code: garura:core/components/skills/author-ux-design/SKILL.md:52-83
- [22] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:565-585
- [23] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:519-563
- [24] code: garura:core/components/commands/design-ux/SKILL.md:65-66
- [25] code: garura:core/components/commands/design-ux/reference/run.yaml:85-91
- [26] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:640-656
- [27] code: garura:core/components/skills/author-ux-design/SKILL.md:119-125
- [28] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:450-486
- [29] document: garura:core/components/commands/design-ux/reference/ice.md:18
- [30] document: garura:core/components/commands/design-ux/reference/ice.md:15-17
- [31] code: garura:core/components/commands/design-ux/scripts/build_screens.py:1037-1088
- [32] code: garura:core/components/commands/design-ux/scripts/build_screens.py:1021-1034
- [33] code: garura:core/components/commands/design-ux/scripts/build_screens.py:1091-1105
- [34] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:273-286
- [35] code: garura:core/components/commands/design-ux/scripts/build_screens.py:291-296
- [36] code: garura:core/components/commands/design-ux/scripts/build_screens.py:901-910
- [37] code: garura:core/components/commands/design-ux/SKILL.md:67-68
- [38] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:489-496
- [39] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:615-618
- [40] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:594-603
- [41] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:261-266
- [42] test: garura:core/components/commands/design-ux/scripts/test_run_manifest.py:167-175
- [43] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:268-271
- [44] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:174-176
- [45] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:315-321
- [46] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:327-331
- [47] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:178-184
- [48] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:362-366
- [49] person: statement-2026-12-28.md:4
- [50] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:369-372
- [51] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:447-450
- [52] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:194-196
- [53] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:249-251
- [54] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:238-244
- [55] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:243-247
- [56] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:201-205
- [57] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:295-297
- [58] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:299-302
- [59] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:356-360
- [60] code: garura:core/components/commands/design-ux/scripts/build_screens.py:1037-1074
- [61] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:288-302
- [62] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:354-356
- [63] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:358-361
- [64] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:320-328
- [65] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:379-385
- [66] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:214-223
- [67] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:225-236
- [68] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:259-271
- [69] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:305-313
- [70] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:315-320
- [71] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:333-337
- [72] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:322-327
- [73] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:425-431
- [74] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:452-463
- [75] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:412-418
- [76] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:433-436
- [77] test: garura:core/components/commands/design-ux/scripts/test_build_screens.py:438-445
- [78] code: garura:core/components/commands/_shared/settings.py:61
- [79] code: garura:core/components/commands/_shared/depth.py:12-15
- [80] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:610-618
