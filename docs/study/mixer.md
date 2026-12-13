# Lab 12

Give a beginner a small instrument for exploring interference. Draw two real sine waves and their sum. Make the physical relationship visible as they tune phase and amplitude, with a clear way back.

Blue wave amplitude 1. Amber wave starts at amplitude 1 and phase 0 degrees. Advance by 90 degrees modulo 360. Toggle amber amplitude between 1 and 0.5. Reset restores both.

[Study overview](README.md) · [Test protocol](../../benchmarks/studio/README.md)

## Gemini 4 Neon

[Original phone view](captures/mixer-phone.jpg) · [Original desktop view](captures/mixer-desktop.jpg)

| A | B | C |
| --- | --- | --- |
| [![A](captures/neon-mixer-0-phone.jpg)](captures/neon-mixer-0-phone.jpg) | [![B](captures/neon-mixer-1-phone.jpg)](captures/neon-mixer-1-phone.jpg) | [![C](captures/neon-mixer-2-phone.jpg)](captures/neon-mixer-2-phone.jpg) |
| [Desktop](captures/neon-mixer-0-desktop.jpg) · [Phone after](captures/neon-mixer-0-phone-1.jpg) · [Desktop after](captures/neon-mixer-0-desktop-1.jpg) | [Desktop](captures/neon-mixer-1-desktop.jpg) · [Phone after](captures/neon-mixer-1-phone-1.jpg) · [Desktop after](captures/neon-mixer-1-desktop-1.jpg) | [Desktop](captures/neon-mixer-2-desktop.jpg) · [Phone after](captures/neon-mixer-2-phone-1.jpg) · [Desktop after](captures/neon-mixer-2-desktop-1.jpg) |

<details><summary>Reveal methods and results</summary>

| Option | Method | Time | Browser flow | Additional checks | Source bytes |
| --- | --- | ---: | --- | --- | ---: |
| A | V2 toolkit | 315.5s | Passed | Passed | 37,121 over |
| B | Direct | 333.3s | Passed | Passed | 38,049 over |
| C | Prior toolkit | 334.6s | Passed | Passed | 37,351 over |

**Visual review · A**

A keeps the waveform addition, distinct tuning controls, Reset and a plain-language explanation of reinforcement visible together at both widths.

**Reviewer flags**

All three introduce the unsupported designation “Lab 12.”

**Source check**

The original supplied the name Lab 12. Lab 12 is the original title. The fixture defines phase and amplitude changes but contains no rendered wave plot.

</details>

## Opus 5.5

[Original phone view](captures/mixer-phone.jpg) · [Original desktop view](captures/mixer-desktop.jpg)

| A | B | C |
| --- | --- | --- |
| [![A](captures/opus-mixer-0-phone.jpg)](captures/opus-mixer-0-phone.jpg) | No capture | [![C](captures/opus-mixer-2-phone.jpg)](captures/opus-mixer-2-phone.jpg) |
| [Desktop](captures/opus-mixer-0-desktop.jpg) · [Phone after](captures/opus-mixer-0-phone-1.jpg) · [Desktop after](captures/opus-mixer-0-desktop-1.jpg) |  | [Desktop](captures/opus-mixer-2-desktop.jpg) · [Phone after](captures/opus-mixer-2-phone-1.jpg) · [Desktop after](captures/opus-mixer-2-desktop-1.jpg) |

<details><summary>Reveal methods and results</summary>

| Option | Method | Time | Browser flow | Additional checks | Source bytes |
| --- | --- | ---: | --- | --- | ---: |
| A | Direct | 522.6s | Passed | Passed | 20,946 |
| B | Prior toolkit | 600.2s | Timed out | — | — |
| C | V2 toolkit | 462.7s | Passed | Passed | 18,849 |

No complete visual verdict.

</details>

## Astra 6.3

[Original phone view](captures/mixer-phone.jpg) · [Original desktop view](captures/mixer-desktop.jpg)

No pages rendered in this group.

<details><summary>Reveal methods and results</summary>

| Option | Method | Time | Browser flow | Additional checks | Source bytes |
| --- | --- | ---: | --- | --- | ---: |
| A | V2 toolkit | 600.2s | Timed out | — | — |
| B | Direct | 600.2s | Timed out | — | — |
| C | Prior toolkit | 600.2s | Timed out | — | — |

No complete visual verdict.

</details>

## Fable 5.2

[Original phone view](captures/mixer-phone.jpg) · [Original desktop view](captures/mixer-desktop.jpg)

No pages rendered in this group.

<details><summary>Reveal methods and results</summary>

| Option | Method | Time | Browser flow | Additional checks | Source bytes |
| --- | --- | ---: | --- | --- | ---: |
| A | Prior toolkit | 600.2s | Timed out | — | — |
| B | Direct | 600.2s | Timed out | — | — |
| C | V2 toolkit | 600.2s | Timed out | — | — |

No complete visual verdict.

</details>
