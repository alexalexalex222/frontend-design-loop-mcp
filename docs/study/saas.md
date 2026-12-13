# Relay Desk

On-call staff must triage an incident before the next shift. Let a tired operator see what is urgent, what changed and how to undo it.

Queue of 3. Export delay P1 since 09:12, duplicate mail P2 since 09:30, logging lag P3 since 09:48. The only incident being assigned is Export delay. Local simulation.

[Study overview](README.md) · [Test protocol](../../benchmarks/studio/README.md)

## Astra 6.3

[Original phone view](captures/saas-phone.jpg) · [Original desktop view](captures/saas-desktop.jpg)

| A | B | C |
| --- | --- | --- |
| [![A](captures/astra-saas-0-phone.jpg)](captures/astra-saas-0-phone.jpg) | [![B](captures/astra-saas-1-phone.jpg)](captures/astra-saas-1-phone.jpg) | [![C](captures/astra-saas-2-phone.jpg)](captures/astra-saas-2-phone.jpg) |
| [Desktop](captures/astra-saas-0-desktop.jpg) · [Phone after](captures/astra-saas-0-phone-1.jpg) · [Desktop after](captures/astra-saas-0-desktop-1.jpg) | [Desktop](captures/astra-saas-1-desktop.jpg) · [Phone after](captures/astra-saas-1-phone-1.jpg) · [Desktop after](captures/astra-saas-1-desktop-1.jpg) | [Desktop](captures/astra-saas-2-desktop.jpg) · [Phone after](captures/astra-saas-2-phone-1.jpg) · [Desktop after](captures/astra-saas-2-desktop-1.jpg) |

<details><summary>Reveal methods and results</summary>

| Option | Method | Time | Browser flow | Additional checks | Source bytes |
| --- | --- | ---: | --- | --- | ---: |
| A | Prior toolkit | 567.8s | Passed | Passed | 26,616 |
| B | Direct | 631.0s | Passed | Passed | 27,270 |
| C | V2 toolkit | 527.8s | Passed | Passed | 26,864 |

Supplemental result with late returns, excluded from ten-minute totals.

**Visual review · C**

Unlike B, C keeps the urgency signal, the single highlighted action, the status line and the demoted non-assignable incidents at both desktop and phone widths, while A&#x27;s scenic lighthouse undercuts the urgency a tired operator needs to see first.

**Reviewer flags**

All three: the brand name &quot;Relay Desk&quot; was not supplied, and the &quot;Unassigned&quot; owner on every incident plus the &quot;3 unassigned&quot; count go beyond the supplied facts, which only say Export delay is the one being assigned. B and C: the &quot;View only&quot; label on P2 and P3 claims a restriction that was not stated.

**Source check**

The original supplied the name Relay Desk. The working fixture starts with all three unassigned. Its assignment button assigns Export delay to the current user and the other two stay unassigned.

</details>

## Opus 5.5

[Original phone view](captures/saas-phone.jpg) · [Original desktop view](captures/saas-desktop.jpg)

| A | B | C |
| --- | --- | --- |
| [![A](captures/opus-saas-0-phone.jpg)](captures/opus-saas-0-phone.jpg) | [![B](captures/opus-saas-1-phone.jpg)](captures/opus-saas-1-phone.jpg) | [![C](captures/opus-saas-2-phone.jpg)](captures/opus-saas-2-phone.jpg) |
| [Desktop](captures/opus-saas-0-desktop.jpg) · [Phone after](captures/opus-saas-0-phone-1.jpg) · [Desktop after](captures/opus-saas-0-desktop-1.jpg) | [Desktop](captures/opus-saas-1-desktop.jpg) · [Phone after](captures/opus-saas-1-phone-1.jpg) · [Desktop after](captures/opus-saas-1-desktop-1.jpg) | [Desktop](captures/opus-saas-2-desktop.jpg) · [Phone after](captures/opus-saas-2-phone-1.jpg) · [Desktop after](captures/opus-saas-2-desktop-1.jpg) |

<details><summary>Reveal methods and results</summary>

| Option | Method | Time | Browser flow | Additional checks | Source bytes |
| --- | --- | ---: | --- | --- | ---: |
| A | V2 toolkit | 331.1s | Passed | Passed | 12,684 |
| B | Direct | 231.3s | Passed | Passed | 14,274 |
| C | Prior toolkit | 152.8s | Passed | Passed | 10,343 |

**Visual review · B**

B combines a distinctive handover illustration with the clearest explanation of what needs attention, what has changed and when undo applies, even on the phone.

**Reviewer flags**

All three assume that all incidents are unassigned and no changes have occurred. A additionally claims that reloading resets changes. B claims that nothing leaves the page. A and C claim that changes stay on the page.

**Source check**

The original supplied the name Relay Desk. The working fixture starts with all three unassigned. Its assignment button assigns Export delay to the current user and the other two stay unassigned.

</details>

## Fable 5.2

[Original phone view](captures/saas-phone.jpg) · [Original desktop view](captures/saas-desktop.jpg)

| A | B | C |
| --- | --- | --- |
| [![A](captures/fable-saas-0-phone.jpg)](captures/fable-saas-0-phone.jpg) | [![B](captures/fable-saas-1-phone.jpg)](captures/fable-saas-1-phone.jpg) | [![C](captures/fable-saas-2-phone.jpg)](captures/fable-saas-2-phone.jpg) |
| [Desktop](captures/fable-saas-0-desktop.jpg) · [Phone after](captures/fable-saas-0-phone-1.jpg) · [Desktop after](captures/fable-saas-0-desktop-1.jpg) | [Desktop](captures/fable-saas-1-desktop.jpg) · [Phone after](captures/fable-saas-1-phone-1.jpg) · [Desktop after](captures/fable-saas-1-desktop-1.jpg) | [Desktop](captures/fable-saas-2-desktop.jpg) · [Phone after](captures/fable-saas-2-phone-1.jpg) · [Desktop after](captures/fable-saas-2-desktop-1.jpg) |

<details><summary>Reveal methods and results</summary>

| Option | Method | Time | Browser flow | Additional checks | Source bytes |
| --- | --- | ---: | --- | --- | ---: |
| A | Direct | 692.2s | Passed | Passed | 16,050 |
| B | Prior toolkit | 761.6s | Passed | Passed | 16,469 |
| C | V2 toolkit | 959.8s | Passed | Passed | 15,871 |

Supplemental result with late returns, excluded from ten-minute totals.

**Visual review · B**

B makes P1 immediately prominent, explains that taking Export delay leaves two incidents unassigned, and keeps the reversible handoff visible at both widths.

**Reviewer flags**

All three assume all incidents start unassigned, interpret assignment as self-assignment, and claim nothing is saved or sent. B additionally states that no buttons have been pressed, and C claims reloading resets the desk.

**Source check**

The original supplied the name Relay Desk. The working fixture starts with all three unassigned. Its assignment button assigns Export delay to the current user and the other two stay unassigned.

</details>

## Gemini 4 Neon

[Original phone view](captures/saas-phone.jpg) · [Original desktop view](captures/saas-desktop.jpg)

| A | B | C |
| --- | --- | --- |
| [![A](captures/neon-saas-0-phone.jpg)](captures/neon-saas-0-phone.jpg) | [![B](captures/neon-saas-1-phone.jpg)](captures/neon-saas-1-phone.jpg) | [![C](captures/neon-saas-2-phone.jpg)](captures/neon-saas-2-phone.jpg) |
| [Desktop](captures/neon-saas-0-desktop.jpg) · [Phone after](captures/neon-saas-0-phone-1.jpg) · [Desktop after](captures/neon-saas-0-desktop-1.jpg) | [Desktop](captures/neon-saas-1-desktop.jpg) · [Phone after](captures/neon-saas-1-phone-1.jpg) · [Desktop after](captures/neon-saas-1-desktop-1.jpg) | [Desktop](captures/neon-saas-2-desktop.jpg) · [Phone after](captures/neon-saas-2-phone-1.jpg) · [Desktop after](captures/neon-saas-2-desktop-1.jpg) |

<details><summary>Reveal methods and results</summary>

| Option | Method | Time | Browser flow | Additional checks | Source bytes |
| --- | --- | ---: | --- | --- | ---: |
| A | Prior toolkit | 191.6s | Passed | Passed | 29,648 |
| B | Direct | 225.8s | Passed | Passed | 34,050 over |
| C | V2 toolkit | 246.5s | Passed | Passed | 32,351 over |

**Visual review · C**

At both widths, C brings the urgent incident, proposed ownership change, undo control and explicit “No change yet” message into one view, making the distinction between current state and intended action particularly clear.

**Reviewer flags**

All three assume that all three incidents are initially unassigned. A and B promise that assignment can be undone anytime, a duration the brief does not establish.

**Source check**

The original supplied the name Relay Desk. The working fixture starts with all three unassigned. Its assignment button assigns Export delay to the current user and the other two stay unassigned.

</details>
