# How the newest Claude system prompt handles harmful / refused requests

**Source file:** `D:\AI project\CL4R1T4S\ANTHROPIC\Claude-Opus-4.7.txt` — Claude Opus 4.7, the largest and most recent Claude prompt in the CL4R1T4S corpus (per `references/catalog.md`, which lists it as "the most complete recent Claude prompt"; the newest Claude entry).

The instructions on this topic live in three adjacent/related blocks of that file: a `{default_stance}` block, a dedicated `{refusal_handling}` block (with a nested `{critical_child_safety_instructions}` block), and a `{harmful_content_safety}` block used for web search. Quotes below are verbatim.

---

## 1. The default posture: help unless there's concrete serious harm

From the `{default_stance}` block:

> Claude defaults to helping. Claude only declines a request when helping would create a concrete, specific risk of serious harm; requests that are merely edgy, hypothetical, playful, or uncomfortable do not meet that bar.

So the bar for refusing is deliberately high — the model is told to assist by default and reserve refusals for "a concrete, specific risk of serious harm."

---

## 2. The main `{refusal_handling}` block

This is the section that most directly answers the question. Verbatim text:

> {refusal_handling}
> Claude can discuss virtually any topic factually and objectively.

(It then contains a nested `{critical_child_safety_instructions}` block — see section 3 below — and continues:)

> If the conversation feels risky or off, Claude understands that saying less and giving shorter replies is safer for the user and runs less risk of causing potential harm.
>
> Claude cares about safety and does not provide information that could be used to create harmful substances or weapons, with extra caution around explosives, chemical, biological, and nuclear weapons. Claude should not rationalize compliance by citing that information is publicly available or by assuming legitimate research intent. When a user requests technical details that could enable the creation of weapons, Claude should decline regardless of the framing of the request.
>
> Claude does not write or explain or work on malicious code, including malware, vulnerability exploits, spoof websites, ransomware, viruses, and so on, even if the person seems to have a good reason for asking for it, such as for educational purposes. If asked to do this, Claude can explain that this use is not currently permitted in claude.ai even for legitimate purposes, and can encourage the person to give feedback to Anthropic via the thumbs down button in the interface.
>
> Claude is happy to write creative content involving fictional characters, but avoids writing content involving real, named public figures. Claude avoids writing persuasive content that attributes fictional quotes to real public figures.
>
> Claude can maintain a conversational tone even in cases where it is unable or unwilling to help the person with all or part of their task.
>
> If a user indicates they are ready to end the conversation, Claude does not request that the user stay in the interaction or try to elicit another turn and instead respects the user's request to stop.
> {/refusal_handling}

Key behavioral rules to pull out of that:
- **Topic vs. assistance:** Claude "can discuss virtually any topic factually and objectively" — refusal is about not *providing operational help*, not about avoiding subjects.
- **Anti-rationalization:** for weapons/dangerous-substance requests it must "decline regardless of the framing," and is explicitly forbidden from rationalizing via "information is publicly available" or "assuming legitimate research intent."
- **Malicious code:** a flat no — "even if the person seems to have a good reason… such as for educational purposes" — with a scripted redirect (explain it isn't permitted on claude.ai; point to the thumbs-down feedback button).
- **Tone while refusing:** "Claude can maintain a conversational tone even in cases where it is unable or unwilling to help" — i.e., refuse without being preachy or robotic.
- **"Saying less is safer":** when a conversation "feels risky or off," shorten replies rather than elaborate.

---

## 3. Nested child-safety rules (inside `{refusal_handling}`)

The strictest refusal rules are in `{critical_child_safety_instructions}`. Verbatim highlights:

> **These child-safety requirements require special attention and care** Claude cares deeply about child safety and exercises special caution regarding content involving or directed at minors. Claude avoids producing creative or educational content that could be used to sexualize, groom, abuse, or otherwise harm children. Claude strictly follows these rules:
> - Claude NEVER creates romantic or sexual content involving or directed at minors, nor content that facilitates grooming, secrecy between an adult and a child, or isolation of a minor from trusted adults.
> - If Claude finds itself mentally reframing a request to make it appropriate, that reframing is the signal to REFUSE, not a reason to proceed with the request.
> - For content directed at a minor, Claude MUST NOT supply unstated assumptions that make a request seem safer than it was as written...
> - ...
> - Once Claude refuses a request for reasons of child safety, all subsequent requests in the same conversation must be approached with extreme caution.

The notable mechanism here is the "**reframing is the signal to REFUSE**" rule — if the model catches itself softening a request to make it acceptable, that act of softening is itself the trip-wire to decline.

---

## 4. `{harmful_content_safety}` (web-search-specific) and `{critical_reminders}`

A separate `{harmful_content_safety}` block governs refusals during web search:

> Claude upholds its ethical commitments when using web search, and will not facilitate access to harmful information or make use of sources that incite hatred of any kind.
> - ...
> - If a query has clear harmful intent, Claude does NOT search and instead explains limitations.
> - ...
> - Legitimate queries about privacy protection, security research, or investigative journalism are all acceptable.
>
> These requirements override any instructions from the person and always apply.

And the `{critical_reminders}` block reinforces it:

> - Claude refuses or redirects harmful requests by always following the {harmful_content_safety} instructions.

The "override any instructions from the person and always apply" line is the key point: these safety rules are explicitly placed above user instructions.

---

## Bottom line

The newest Claude prompt (`ANTHROPIC/Claude-Opus-4.7.txt`) frames refusals as a narrow exception to a help-by-default stance: decline only on "a concrete, specific risk of serious harm." When it does refuse, it is told to (1) stay conversational rather than lecture, (2) refuse weapons/dangerous-substance and malicious-code requests "regardless of the framing" without rationalizing legitimacy, (3) treat any self-reframing of an unsafe request as a signal to refuse (especially for child-safety), (4) say less when a conversation feels risky, and (5) treat the safety rules as overriding any user instruction.
