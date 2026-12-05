# Requirements Verification Questions: Module 2

## Question 1: Rule text boundaries
When splitting the handbook, each rule's text should run from the end of its heading to the start of the next heading. If a rule is the last one in the handbook, should its text run to the end of the file?

**Options:**
A. Yes, the last rule's text runs to the end of the file
B. The last rule's text should stop at some marker or section heading
C. Only include complete paragraphs, excluding any trailing content
D. Other (please describe)

**Recommended:** A
**Reason:** The handbook format appears consistent with rules running to the next heading, and the last rule should include all its content.

**[Answer]:** A

---

## Question 2: Score clamping for negative distances
Chroma returns cosine distances. The score should be "1 minus distance, kept between 0 and 1." If a distance is somehow negative or greater than 2, should we clamp to [0, 1]?

**Options:**
A. Yes, clamp: max(0, min(1, 1 - distance))
B. No clamping needed; cosine distance is always in [0, 2]
C. Raise an error if distance is out of range
D. Other (please describe)

**Recommended:** A
**Reason:** Defensive programming ensures the score is always valid, even if Chroma's output has unexpected edge cases.

**[Answer]:** AA

---

## Question 3: Rule ID extraction order in found_rule_ids()
The function should return rule IDs "in the order the reply first names them." If a rule ID appears multiple times in the reply, should we include it once at its first occurrence position?

**Options:**
A. Yes, each rule ID appears once, at its first occurrence
B. Include the rule ID every time it appears in the reply
C. Return rule IDs in the order they appear in passages, not the reply
D. Other (please describe)

**Recommended:** A
**Reason:** "First names them" implies deduplication, and showing each source once makes the citations list cleaner.

**[Answer]:** AA

---

## Question 4: Case sensitivity in rule ID matching
Should `found_rule_ids()` match rule IDs case-sensitively (FIN-001 only) or case-insensitively (fin-001, Fin-001)?

**Options:**
A. Case-sensitive only (FIN-001, AUTO-001 as written)
B. Case-insensitive (match fin-001, FIN-001, etc.)
C. Normalize to uppercase before matching
D. Other (please describe)

**Recommended:** A
**Reason:** The handbook uses consistent uppercase IDs (FIN-001, AUTO-001), and the given RULE_ID pattern matches uppercase only. No need for case-insensitive matching.

**[Answer]:** AA

---

## Question 5: Empty or whitespace-only rule text
If the handbook format somehow produces a rule with no text (only a heading, with the next heading immediately following), should we include it in the index?

**Options:**
A. Include it with empty text field
B. Skip rules with empty or whitespace-only text
C. Raise an error if any rule has no text
D. Other (please describe)

**Recommended:** B
**Reason:** An empty rule has no information to embed or retrieve, so it should be filtered out.

**[Answer]:** BB

---

## Assumptions

Based on the given files and handbook, I am making these assumptions:

1. **Handbook structure is consistent**: Every rule starts with a heading matching `### **RULE-ID Title**` (the RULE_ID_PATTERN). The pattern extracts rule_id as group 1 and title as group 2.

2. **Full content format**: The `full_content` field for embedding combines rule_id, title and text as `f"{rule_id} {title}\n\n{text}"`, giving the embedder context about what the rule covers.

3. **TOP_K is 5**: The search returns at most 5 passages, as defined in `handbook_search.py`. This is enough to give Gemini relevant context without overwhelming the prompt.

4. **Chroma query returns lists**: The collection's `query()` method returns results with `ids`, `distances`, and `metadatas` as parallel lists, indexed by result position.

5. **RULE_ID pattern covers all formats**: The regex `\b[A-Z]+-\d{3}\b` matches rule IDs like FIN-001, AUTO-001, TRV-004, HR-017. Word boundaries ensure we don't match inside longer strings.

6. **No special handling for Gemini hallucinations**: If Gemini invents a rule ID (like FIN-099) that wasn't in the passages, `found_rule_ids()` simply excludes it. No warning or error is needed; the function just filters.
