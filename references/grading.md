# Grading

## 1. The key comes first

Every grade depends on the key, so an error there repeats for every student.

1. Read the whole exam: `נתונים/exam.txt` for a typed exam, and the page images `עמודים/exam/` for the figures.
   Note the points of every part, the "choose N of M" instruction, the given data, and every figure.
2. Solve every question part by part, the way the class learned it, starting every calculation from a formula as
   it is printed on the formula sheet (`נתונים/formulas.txt` and `עמודים/formulas/`: the teacher's sheet, or the
   Ministry of Education sheet that ships with the skill when the folder has none) and using the sheet's constants, and g = 10
   unless the teacher or the sheet says otherwise (many sheets do not print g). Write that formula in the part's `start_formula`. Compute every number in a
   small Python file `נתונים/key_check.py` (assert each final value) so arithmetic slips cannot enter the key.
3. If the teacher gave a key (`מחוון.pdf`), use it: transcribe it into key.json, still recompute the numbers, and
   tell the teacher about any value you think is wrong instead of silently changing it.
4. Independent check: give one subagent only the exam pages and ask it to solve every part (no key, no student
   work). Compare; resolve every disagreement by re-deriving, not by majority.
5. In `full_credit`, list the ideas an explanation must contain, not one exact wording, and the class phrasings
   that are accepted for them (for a lamp's data: "תקין", "מקסימלי", "במלוא עוצמתה").
6. For a value read off a graph, write the answer as approximate and the range generously (about ±5%): the
   student's own reading of the line counts (section 2).
7. Write `common_deductions` you expect (missing explanation, units, a typical wrong formula) with their points.
8. If the teacher asked to approve the key, render it (`report.py key`), show the answers in a short Hebrew
   table, and wait. Otherwise continue.

## 2. Reading a student's pages

* Look at every page (`עמודים/<id>/p01.jpg` ...). Zoom by reading the page again when handwriting is small.
* Find the name and class on the first page; put them in `student` and `class`.
* Answers written on the exam questionnaire itself (a graph drawn on the printed axes, marks on a figure, a short
  answer next to a question) are part of the student's answer and are graded like the notebook. The scan often
  includes those questionnaire pages, sometimes upside down or out of order: read them, and say in `flags` on
  which page a part was answered when it is not where expected.
* List the questions the student answered (circled numbers, headings) in the order they appear: `answered`.
* Ignore marks that are not the student's: a teacher's red/blue grading, scores, comments. Note them in `flags`
  ("על הדפים כבר יש סימוני מורה") and grade independently.
* If something is unreadable, do not guess in the student's disfavor: grade what you can read and add a flag
  ("עמוד 5 שורות 3-4 לא קריאות, לבדיקת המורה").
* A part found on no page is not answered: grade it "הסעיף לא נענה כלל", and in `flags` and `followup.check`
  write "לא נענה: לברר אם נגמר הזמן". Do not guess that a page or the back of a sheet was not scanned: a front
  whose back is not in the scan almost always had an empty back, and these guesses only send the teacher to
  recheck complete papers. Say a page may be missing only on hard evidence (numbered pages with a gap, or an
  answer that visibly runs on to a page that is not there), and then ask the teacher once for the whole class.
* A number without a stated source: before calling it that (in a deduction or in `flags`), look for it in the
  student's own earlier parts of the same question. A value computed there (I = P/V = 3/6 = 0.5 A in part א, used
  in part ד) has a source, even when the later part does not repeat the calculation.
* Recompute every step the student wrote (in `full_work` and `answer_first` modes), not only the final answer: each substitution, division and unit
  conversion. A correct final answer after a step that cannot produce it (350/25 written as 20) still gets the
  arithmetic deduction, on that step. If the right answer could not have come from the student's own work, add
  it to `ai_signs` (references/ai-detection.md) and to `flags` so the teacher can ask where it came from.
* Starting formula: for every calculation, check that the student first wrote a formula as it appears on the
  formula sheet and only then rearranged or substituted. A difference of notation only counts as the sheet's
  formula: W = −qΔV for W = qV_AB (the sheet itself defines V_AB = V_A − V_B and ΔV = V_B − V_A), Δx for d,
  σ/2ε₀ for 2πkσ (ε₀ = 1/4πk is printed too). A sheet formula written rearranged, solved for another quantity
  of the same formula, also counts as the sheet's formula and is not penalized: R = V/I or I = V/R for V = RI,
  I = P/V for P = VI, ℓ = R/λ for R = λℓ, V = E·d for E = V_AB/d, Q = V·r/k for V = kQ/r. What does not count is
  a ready-made formula that is not on the sheet, such as a combination of several formulas or a derived result
  (a = g − qE/m instead of starting from ΣF = ma); for a combination the class learns as a law of its own
  (I = ε/(R + r), P = I²R), follow the teacher's rule and say in `flags` what was decided. Reading a slope
  off a graph is not a formula and is not penalized. When the bundled sheet was used (files.json
  `formulas.bundled`), say so in `flags`.
* Reading a student's graph: phone photos are often skewed, so the student's axes lean. Read a point against
  the student's own ticks, along a line parallel to the student's y-axis, not straight down the image. Before
  marking a value as wrong (a corner at 1.6 s instead of 2 s), check it this way; when in doubt, leave it unmarked.
  When the student drew guide lines (dashed lines from the axis values to the point), follow them: a point at the
  end of its own guide lines is plotted where the student meant it, even when it looks off the straight horizontal
  of a slightly rotated scan. Compare a point with the printed grid lines next to it, never with the level of a
  label on the axis.
* Values read off a graph (an intercept, a slope, a point) are approximate by nature. A reading close to the key's
  value is right, even when it is a little outside the key's range: 5.8 V for an intercept at 6.0 V, 3.9 A for
  4.0 A. Do not deduct for reading accuracy, and grade the later parts with the student's own reading. Deduct only
  when the reading is clearly off (a whole grid square or more), or when the method is wrong (an intercept read
  where the question asks for a slope).
* g: note every part where the student substituted 9.8 (or another value) instead of the class's 10. A later part
  that only reuses a result computed with 9.8 is an error carried forward, not a new 9.8 deduction.

## 3. Points

The table below is in points. When key.json `policy.deduction_unit` is a percent unit, use the percent the teacher
chose (SKILL.md step 1 has the recommended percents), compute the points from the part's or the question's `max`
(two decimals) and store the points: the scripts print the percent next to them.

The points of a part come from the exam. A part starts at full points; every deduction is subtracted; the part
never goes below 0. A question is the sum of its parts; the grade is the sum of the counted questions, rounded.

Grading mode (`policy.grading_mode`, asked first):
* `full_work` (default): every written step is checked and the deductions below apply.
* `answer_first`: a correct final answer gets the part's full points; the work is graded with the deductions
  below only to give partial credit to a wrong answer.
* `final_answer`: a part is right (full points) or wrong (zero); a part that asks to explain is graded on the
  explanation, which is its answer. Units and g still follow the teacher's rules, because they change the answer.
In every mode, a right final answer that does not follow from the written work goes to `flags` and `ai_signs`.

The teacher's rules come first: apply `policy.rules` from key.json exactly (they were asked in SKILL.md
section 2). For every case the teacher was not asked about, or answered "(מומלץ)", use this default table
(bagrut style). The README shows the same table to teachers, so keep the two in step.

| Situation | Default deduction |
|---|---|
| The explanation asked for ("נמקו", "הסבירו") is missing | half of the part |
| Arithmetic slip, method correct | 1 point |
| Missing or wrong units in the final answer | 0.5 point |
| Did not start from the formula as printed on the formula sheet | 1 point per part |
| Used g = 9.8 instead of 10 (the formula sheet's value) | 1 point in each part where 9.8 was substituted |
| A number or step without saying where it came from | 1 point |
| Error carried forward from an earlier part | only where it was made |
| Correct final answer with no work or calculation | half of the part |
| Wrong sign or direction when the question asks for it | 1-2 points |
| Right idea, wrong formula or a misread given value | up to half of the part |
| Close to the answer: a correct intermediate result, then one wrong step | up to half of the part |
| Sketch with the right overall picture but wrong details | per wrong feature; keep the points for what is right |
| Partial explanation (some reasoning, not all that was asked) | a quarter of the part, not the "missing explanation" half |
| Another origin or positive direction than the key, with every value adjusted to it | no deduction |
| Part of the request not answered (the direction, the time) | that request's share of the part |
| A choice (multiple choice, true/false) without the explanation asked for | up to half of the part |
| Wrong answer, no relevant work | the whole part |
| Part not answered at all | the whole part |

* Error carried forward (טעות נגררת): unless the teacher chose otherwise, a wrong value from an earlier part used
  correctly later is penalized only once, where it was made. Check the later part with the student's own value.
* One misunderstanding, one deduction. The same mistake in one answer is deducted once, at the larger of the
  amounts, not once per graph, sub-part or rule it touches: straight lines instead of parabolas in two curves of one
  sketch, a wrong number that also has no stated source, a missing displacement in (1) and the path used in (2).
  Two rules that hit the same line (an arithmetic slip and "did not start from the formula") count as one.
* Close to the answer keeps credit. When the student's work is right up to one step (the average velocity computed
  correctly and then taken as the final velocity), or a sketch shows the right overall picture, deduct for the step
  or the features that are wrong and keep the rest. Do not take the whole part unless nothing relevant is right.
* Before writing the totals, read each student's deductions once more as the student will: does each reason
  describe what is written, read in context? Then: if two deductions
  describe one mistake, merge them; if a part lost everything but had a correct step, give that step its points.
* Crossed-out work is not graded and not read: do not try to decipher what is under the lines, and do not use it
  for or against the student (only the fact that there are corrections may count as a sign of own work). Grade
  what the student left standing.
* A different correct method gets full credit. This includes another origin or positive direction than the key
  or the question uses (zero at the roof instead of the ground), when every value is adjusted to it.
* Meaning over wording. An explanation in the student's own words, or in the everyday language of the class, gets
  full credit when it carries the physical idea, even when it is shorter than the key. "הנתונים הם ההספק המקסימלי
  שבו הנורה תאיר במלוא עוצמתה" answers what 6 V and 3 W on a lamp mean: it names the lamp's normal working point,
  so the voltage is not "missing". Before deducting for a missing piece of an explanation, ask whether the
  student's sentence already implies it; deduct only when a needed idea is absent or wrong. When unsure whether a
  phrasing is accepted in the class, do not deduct, and say so in `flags`.
* Multiple-choice and true/false with a required explanation: the choice alone is worth at most half.
* "Choose N of M": count `extra_questions` as the teacher chose: `best` (default) or `first` (in the order
  written). List all answered questions in `questions`; put the counted ones in `counted`.
* If the exam's part points do not add up to the question's share (e.g. 33 instead of 33.33), keep the printed
  points and mention it in key.json `notes`.
* Consistency: before writing a deduction, look in `common_deductions` for the same mistake and use the same
  points and wording; add new mistakes there.

## 4. Deduction reasons

Hebrew, 4-6 words, specific, no blame. They are printed on the student's page.

The student must understand the mistake from the label alone, next to the circle, without the key. Name what is
wrong in what the student wrote, and give the right value or the missing piece when it is short. Never restate a
general principle that does not say what went wrong on this page:

| Unclear | Clear |
|---|---|
| "הקודקוד נותן את הזרם" | "1.95 הוא הזרם, לא ההספק" |
| "הסבר חלקי לגידול בהספק" | "חסר שהמתח על הנורות עולה" |
| "טעות חישוב בהספק PB" | "הספק PB הוא 1.27 W" |
| "תחום המתח על הנורה שגוי" | "המתח על הנורה אינו יורד לאפס" |
| "לא חושב החום בתוך המקור" (when the conclusion was wrong too) | "חסר החום במקור, הראשון עדיף" |

"Missing" (חסר) is only for what the student did not write. When the student did answer and the answer is wrong,
the label says what is wrong and what is right: "ההספק הנוסף בנגד, לא בנורה", not "חסר היכן מתפתח ההספק הנוסף".
Before writing "חסר", read the answer to its last line, including the words left standing next to a crossed-out
part and the lines that continue on the next page.

Before building the PDF, read every label as the student will: if it does not answer "what did I do wrong here?",
rewrite it. Keep math at the end of a label or between Hebrew words, never glued to a Hebrew prefix ("ב-C",
"מ-V = RI"): it renders out of order in the PDF.

Good: "חסר נימוק לפוטנציאל במוליך", "טעות חישוב בהוצאת השורש", "חסר כיוון מעבר האלקטרונים",
"לא חושב הזמן המבוקש", "קריאה שגויה של ערך מהגרף", "נוסחה לא מתאימה למצב", "חסרות יחידות בתשובה הסופית",
"נימוק נכון אך גרף שגוי", "הסעיף לא נענה כלל".

Avoid: "שגוי" (too short), whole sentences, English, the student's name.

Say what is wrong in the answer, not a guess about why the student wrote it. "בקטע הראשון יש מהירות קבועה" is
what the page shows; "פירוש גרף מהירות כגרף מקום" is a theory about the student's thinking, and it can be wrong.
Read the student's words in context before deducting: "נשארת במקום" means at rest, not that the student read a
position graph; a word that looks like a mistake may be a synonym ("מתמדת" for constant). When the handwriting of
a deciding word is unclear, read it again enlarged; if it stays unclear, give the reading that makes sense and
say so in `flags`.

Apply conventions the same way in every part and for every student: when the question defines the positive
direction, a signed or positive value states the direction (+20 m/s is up when up is positive), as the key accepts
for the acceleration.

## 5. What the student reads: strengths and what to work on

The marked PDF goes to the student, so it explains as well as grades. For every student write, in Hebrew:

* `strengths`: 2-4 concrete things done well, each with the question ("כל חישוב התחיל מנוסחה מהדף, עם יחידות
  (1ב, 2א)", "בשאלה 3ה חישבת את הגובה מנקודת השיא, מהלך חכם"). Look for them on purpose: correct method, clear
  explanations in words, consistent use of the student's own earlier results, a smart shortcut, neat graphs.
* `to_improve`: 2-4 concepts behind the main mistakes, each with a one-line explanation of the right idea and the
  right value ("מרחק מרבי בין שני גופים: המרחק מפסיק לגדול כשהמהירויות שוות, כאן ב-t = 4 s").

Write to the student in the past tense, which reads the same for a boy and a girl ("חישבת", "הסברת", "היית"), or in
impersonal form ("כדאי לחזור על"). No imperatives (they are gendered), no blame, no AI talk. Keep formulas out of this text
where words do the job ("לפי משפט פיתגורס משני הרכיבים"): a root or a sum of terms can come out in the wrong order
in Hebrew text. Short values with units ("t = 4 s", "24 m/s") are fine.

### Explain every mistake (`explain` on each deduction, when `policy.explain_errors` is true)

The label on the page is 4-6 words; `explain` is where the student learns. For every deduction, in Hebrew:

* `wrote` (optional): what the student did, in a neutral line, when the photo alone does not show it.
* `why`: why it is wrong, about this answer and not a general rule ("כך מוצאים חיתוך עם הציר. בקיצון השיפוע הוא אפס").
* `right`: the right step and the right value for this part, with the short calculation as `f:` lines.
* `tip`: one habit that would have caught this mistake, that can be done in the exam in under a minute ("להציב את
  הנקודה בנגזרת: אם לא יצא 0, היא לא קיצון"). Not "לשים לב" or "לתרגל יותר".

Same language rules as above. Use only what the class has learned. When a later deduction is the same mistake carried
forward, say so and point to the first one instead of explaining it again. For a skipped part, `why` is "הסעיף לא נענה"
and `right` gives the short solution. Explanations that repeat across students can be copied, but check that each
one fits what this student wrote.

### The teacher's plan with each student (`followup`, summary only)

The teacher can give each student a short talk and a personal correction quiz that earns back some points. For
every student who lost points, write `followup` (references/schemas.md), in Hebrew to the teacher:

* `talk`: the main misunderstanding in one or two lines (`intro`) and 2-3 short questions that test it.
* `retry`: the 2-4 parts most worth solving again, each with what to do (`task`) and the points it returns: a third
  of the points lost in that part unless the teacher chose otherwise. Prefer parts where one idea unlocks the answer.
* `practice` (with an optional `practice_intro`): one topic per item of `to_improve`.
* `check`: what to find out (unanswered parts: did time run out?).
* `exercises`: required when the grade is under 60 (`policy.exercises_below` in key.json changes the line). One
  short exercise per item of `to_improve`, with new numbers, sub-parts, and a full solution (a line that starts with
  `f:` is printed as a left-to-right formula). If a whole question was skipped, add one on its topic. The exercises
  show in the teacher's summary card and in the follow-up sheet (`report.py followup`).

A strong exam gets a short plan (one or two small items), not none: the teacher may still want a quiz for it.

## 6. Many students: one grader subagent per student

Up to 3 students: grade them yourself. More: run one subagent per student, about 5 at a time in the background,
then validate and spot-check. Prompt template:

```
You are grading one student's Hebrew physics exam for a teacher. Work only from these files:
  exam text:      <folder>/בדיקה/נתונים/exam.txt  (may be missing for a scanned exam)
  exam pages:     <folder>/בדיקה/עמודים/exam/p01.jpg ...
  formula sheet:  <folder>/בדיקה/נתונים/formulas.txt and עמודים/formulas/ (if the teacher gave one)
  answer key:     <folder>/בדיקה/נתונים/key.json   (points, answers, the teacher's deduction rules, common deductions)
  student pages:  <folder>/בדיקה/עמודים/<id>/p01.jpg ...  and locator grids grid-p01.png ...
Read <skill>/references/grading.md, <skill>/references/marking.md, <skill>/references/ai-detection.md and
<skill>/references/schemas.md first and follow them exactly.
Write <folder>/בדיקה/נתונים/<id>.json in the schema, then run
  python3 <skill>/scripts/annotate.py "<folder>" <id> --check
and fix every ERROR. Do not write the PDF. Do not open other students' files. Reasons in Hebrew, 4-5 words.
Write strengths, to_improve and followup for the student, and explain on every deduction if policy.explain_errors
is true (grading.md section 5). If policy.name_display is "initials": write the student's initials (רועי איזמן is ר.א)
instead of the name everywhere, including your report, and add name_boxes over the handwritten name.
Report back: the student's name, total, ai score, and any deduction you were unsure about.
```

After all subagents finish: run `annotate.py --all --check`, compare the same part across students (same mistake,
same points), adjust `common_deductions` and the outliers, then build the PDFs.

## 7. The full solution for the class (when `policy.class_solution` is true)

The key is written for the grader. This booklet is written for a student who got the part wrong and reads it alone
at home. For every part, including the easy ones:

* `find` and `given`: in your own words, with the values read off a figure and where they come from.
* `formula`: as printed on the class's formula sheet. `why`: how a student could know to choose it here.
* `steps`: formula, substitution with numbers, result with units. One idea per line, and no step that needs guessing. Where
  a quick second way exists (area under the graph, substituting back), add it as a check.
* `figure`: whenever the part asks for a drawing, and whenever a drawing is how one would solve it (forces, a circuit,
  components of a vector, the path).
* `mistake`: the most common one in this class for that part: count the `reason` of the marks over the students' JSON files. Describe
  the mistake and why it is wrong. Never a name, a grade, a number of students or a hint of who did it.
* `tip`: one habit that takes under a minute in the exam and would have caught it.

Take the values from key.json, which was already verified, and use only the mathematics and physics of that grade and of
what this teacher teaches. Points and deduction rules stay out: they are the teacher's.
