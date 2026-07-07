# Flappy Kiro — Clarification Questions

I found a contradiction in your responses that needs to be resolved before I can proceed.

---

## Contradiction: Technology vs. Target Platform (Q1 vs. Q2)

You indicated **"Python with Pygame"** (Q1) but also **"Both browser and desktop"** (Q2).

These are contradictory because **Python with Pygame is a desktop-only technology** — it cannot run in a web browser without a significant additional layer (e.g., Pygbag/WebAssembly). A browser-native approach (HTML5 Canvas + JavaScript) and a Pygame desktop app are mutually exclusive choices in their standard forms.

### Clarification Question 1
Which platform target takes priority for Flappy Kiro?

A) Desktop only — build with **Python + Pygame** (standalone desktop application, cannot run in browser natively)

B) Browser only — build with **HTML5 Canvas + Vanilla JavaScript** (runs in any browser by opening an HTML file, no install needed)

C) Both browser AND desktop — build with **HTML5 Canvas + JavaScript** for the browser, and use **Pygbag** to package it as a desktop-runnable web app (single codebase, two targets)

D) Both browser AND desktop — accept two separate codebases: one in Python/Pygame for desktop, one in HTML5/JS for browser

E) Other (please describe after [Answer]: tag below)

[Answer]: A
