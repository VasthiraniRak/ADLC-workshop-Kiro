# Flappy Kiro — Requirements Clarification Questions

Please answer the following questions by filling in the letter choice after each `[Answer]:` tag.
If none of the provided options match your needs, choose the last option and describe your preference after the `[Answer]:` tag.

---

## Question 1
What technology / platform should Flappy Kiro be built with?

A) Pure HTML5 + Canvas + Vanilla JavaScript (no frameworks, runs directly in any browser)

B) Python with Pygame (desktop application)

C) JavaScript / TypeScript with a game framework (e.g., Phaser 3)

D) Other (please describe after [Answer]: tag below)

[Answer]: Python with Pygame (desktop application)

---

## Question 2
Where should the game run?

A) Browser only (HTML/JS — player opens an HTML file or hosted page)

B) Desktop application (standalone executable)

C) Both browser and desktop

D) Other (please describe after [Answer]: tag below)

[Answer]: Both browser and desktop

---

## Question 3
What should happen when the game ends (Ghosty hits a wall or ground)?

A) Show a "Game Over" screen with the final score, then offer Restart and Quit buttons

B) Show a "Game Over" screen with the final score and high score, then automatically restart after a countdown

C) Immediately restart the game with no screen

D) Other (please describe after [Answer]: tag below)

[Answer]: Show a "Game Over" screen with the final score, then offer Restart and Quit buttons

---

## Question 4
Should the game track and display a high score (best score across sessions)?

A) Yes — persist the high score in browser localStorage (or equivalent) so it survives page refreshes

B) Yes — track the high score for the current session only (resets on refresh)

C) No — only show the current score during gameplay

D) Other (please describe after [Answer]: tag below)

[Answer]: Yes — track the high score for the current session only (resets on refresh)

---

## Question 5
Should the game difficulty increase over time (e.g., speed or gap size changes as score increases)?

A) Yes — gradually increase scroll speed and/or reduce gap size as the score rises

B) Yes — fixed stages: normal speed for score 0-9, faster for 10-19, fastest for 20+

C) No — keep speed and gap size constant throughout the game

D) Other (please describe after [Answer]: tag below)

[Answer]: Yes — gradually increase scroll speed and/or reduce gap size as the score rises

---

## Question 6
Should the provided audio assets be used in the game?

A) Yes — play `assets/jump.wav` on spacebar press and `assets/game_over.wav` on collision/death

B) Yes — play both sounds, and also add a looping background music track

C) No — build the game without audio

D) Other (please describe after [Answer]: tag below)

[Answer]: Yes — play both sounds, and also add a looping background music track

---

## Question 7
Should the provided `assets/ghosty.png` sprite be used as Ghosty, or should a simpler fallback be used?

A) Yes — use `assets/ghosty.png` as the player sprite

B) Use `assets/ghosty.png` but also draw a simple rectangle/ellipse as a fallback if the image fails to load

C) Use a simple drawn shape (no image asset) for Ghosty

D) Other (please describe after [Answer]: tag below)

[Answer]:  Yes — use `assets/ghosty.png` as the player sprite

---

## Question 8
What visual style should the walls / pipes have?

A) Simple solid-colour rectangles (minimalist)

B) Styled to match a spooky / ghost theme (dark colours, maybe slight glow)

C) Reference the example UI in `img/example-ui.png` as closely as possible

D) Other (please describe after [Answer]: tag below)

[Answer]: Simple solid-colour rectangles (minimalist)

---

## Question 9
Should the game include a start screen before gameplay begins?

A) Yes — show a title/start screen with game name and "Press Space to Start" prompt

B) No — start the game loop immediately when the page loads

C) Other (please describe after [Answer]: tag below)

[Answer]: Yes — show a title/start screen with game name and "Press Space to Start" prompt

---

## Question 10
What are the target screen / canvas dimensions?

A) 480 × 640 px (portrait, mobile-friendly)

B) 800 × 600 px (landscape, classic desktop)

C) 960 × 540 px (widescreen desktop)

D) Responsive — fill the browser window

E) Other (please describe after [Answer]: tag below)

[Answer]: 480 × 640 px (portrait, mobile-friendly)

---

## Question 11 — Property-Based Testing Extension
Should property-based testing (PBT) rules be enforced for this project?

A) Yes — enforce all PBT rules as blocking constraints (recommended for projects with business logic, data transformations, serialization, or stateful components)

B) Partial — enforce PBT rules only for pure functions and serialization round-trips (suitable for projects with limited algorithmic complexity)

C) No — skip all PBT rules (suitable for simple CRUD applications, UI-only projects, or thin integration layers with no significant business logic)

D) Other (please describe after [Answer]: tag below)

[Answer]: Partial — enforce PBT rules only for pure functions and serialization round-trips (suitable for projects with limited algorithmic complexity)

---

## Question 12 — Security Extensions
Should security extension rules be enforced for this project?

A) Yes — enforce all SECURITY rules as blocking constraints (recommended for production-grade applications)

B) No — skip all SECURITY rules (suitable for PoCs, prototypes, and experimental projects)

C) Other (please describe after [Answer]: tag below)

[Answer]: No — skip all SECURITY rules (suitable for PoCs, prototypes, and experimental projects)

---

## Question 13 — Resiliency Extensions
Should the resiliency baseline be applied to this project?

> **What this extension is.** Enabling it applies a set of directional, design-time best practices for building resilient systems, derived from the AWS Well-Architected Framework (Reliability Pillar). It covers fault tolerance, high availability, observability, and recoverability.
>
> **What this extension is NOT.** It does not make your workload production-ready or certify any availability target. It is a starting point, not a substitute for a formal AWS Well-Architected Review.

A) Yes — apply the resiliency baseline as directional best practices and design-time guidance (recommended for business-critical workloads)

B) No — skip the resiliency baseline (suitable for PoCs, prototypes, and experimental projects where rapid iteration matters more than reliability)

C) Other (please describe after [Answer]: tag below)

[Answer]: No — skip the resiliency baseline (suitable for PoCs, prototypes, and experimental projects where rapid iteration matters more than reliability)
