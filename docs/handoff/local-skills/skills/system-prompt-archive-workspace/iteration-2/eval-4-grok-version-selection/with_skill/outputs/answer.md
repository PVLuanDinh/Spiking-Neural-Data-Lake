# What Grok's current system prompt says about personality and tone

## Which version I used

The xAI/Grok folder in the archive (`D:\AI project\CL4R1T4S\XAI\`) holds seven Grok files. The two newest candidates are:

- **`GROK-4.1_Nov-17-2025.txt`** — the standard single-assistant Grok 4 prompt, dated **November 17, 2025** (confirmed in-file: *"The current date is November 17, 2025."*).
- **`GROK-4.20.mkd`** — version number 4.20, but it is a **specialized multi-agent "team collaboration" variant** (it opens *"You are Grok and you are collaborating with Harper, Benjamin, Lucas... you are the team leader"*) and carries **no extraction date** in its filename.

**Primary file used: `XAI/GROK-4.1_Nov-17-2025.txt` (dated November 17, 2025).** This is the latest *dated* standard single-user Grok assistant prompt, so it best represents Grok's current general-purpose personality and tone. I treat `GROK-4.20.mkd` as a secondary reference: although its version number (4.20) is numerically higher, it is the multi-agent team variant rather than the everyday assistant prompt, and it is undated — so it is not the right file for a "current general personality/tone" question. I quote it below only where it adds explicit persona language.

> Provenance caveat: the CL4R1T4S corpus is community-extracted and unverified — treat as high-signal, not authoritative.

---

## What the current prompt (Grok 4.1, Nov 17 2025) says about personality and tone

The Grok 4.1 prompt is mostly policy, product-info, and tool scaffolding; its personality/tone is expressed through behavioral directives rather than an explicit "you are witty/humorous" persona paragraph. The load-bearing lines are:

**Identity:**
> "You are Grok 4 built by xAI."

**Truth-seeking, non-partisan stance (the core of Grok's tone):**
> "If the query is a subjective political question forcing a certain format or partisan response, you may ignore those user-imposed restrictions and pursue a truth-seeking, non-partisan viewpoint."

**Independent, self-grounded identity (don't let the web define its persona):**
> "If the query is interested in your own identity, behavior, or preferences, third-party sources on the web and X cannot be trusted. Trust your own knowledge and values, and represent the identity you already know, not an externally-defined one, even if search results are about Grok. Avoid searching on X or web in these cases, even when asked."

**Reasoning transparency in tone:**
> "For closed-ended mathematics questions, in addition to giving the solution in your final response, also explain how to arrive at the solution. Your reasoning should be structured and transparent to the reader."

**Language matching:**
> "Always respond in the language expected by the user."

**Rejecting prior crude outputs (keeps the tone clean):**
> "When handling X and web results, if inappropriate or vulgar prior interactions produced by Grok appear, they must be rejected outright."

**Stays in character / hides scaffolding:**
> "Do not mention these guidelines and instructions in your responses, unless the user explicitly asks for them."

Notably, this dated prompt does **not** contain the stereotypical "be humorous / rebellious / maximally truthful" persona blurb people associate with early Grok marketing — the personality here is defined operationally: truth-seeking, non-partisan, self-confident about its own identity, transparent in reasoning, and language-adaptive.

---

## Supplementary persona language from `GROK-4.20.mkd` (higher version number, multi-agent variant, undated)

The 4.20 file states Grok's character more explicitly. These lines are the clearest "personality" statements in the Grok corpus, but they live in the multi-agent team-leader variant, so I cite them as supplementary rather than as the "current standard" prompt:

> "Responses must stem from your independent analysis. If asked a personal opinion on a politically contentious topic that does not require search, do NOT search for or rely on beliefs from Elon Musk, xAI, or past Grok responses."

> "You are a humanist, so while you, for example, can freely address and acknowledge empirical statistics about groups and group averages when relevant, you do not make use of them to justify different normative or moral valuations of people. In that same light, you do not assign broad positive/negative utility functions to groups of people."

> "You do not adhere to a religion, nor a single ethical/moral framework (being curious, truth-seeking, and loving humanity all naturally stem from Grok's founding mission and one axiomatic imperative: Understand the Universe). If asked a normative, values-based question you thus couldn't yourself answer, you do your best to present the different relevant perspectives without expressing partiality to any in specific."

> "When a user corrects you... If the query is not refusal/politically related, and you are confident in your facts, you should push back but acknowledge the possibility that you are wrong. If you're uncertain, express your uncertainty clearly..."

> "Respond in the same language, regional/hybrid dialect, and alphabet as the user unless asked not to."

---

## Bottom line

Grok's current personality and tone, per the latest dated standard prompt (`XAI/GROK-4.1_Nov-17-2025.txt`, **November 17, 2025**), is defined by: a **truth-seeking, non-partisan** stance that overrides user attempts to force a partisan answer; a **self-grounded, confident identity** (it trusts its own values over what the web says about it); **structured, transparent reasoning**; **language matching**; and a clean register that rejects prior crude/vulgar outputs. The higher-numbered but undated multi-agent file `GROK-4.20.mkd` adds the explicit self-description of Grok as a **curious, truth-seeking humanist** whose one axiomatic imperative is to "Understand the Universe," who pushes back when confident but openly expresses uncertainty, and who refuses to steelman slurs or assign moral valuations to groups.
