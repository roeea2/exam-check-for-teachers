---
name: exam-check-for-teachers
description: Grades students' handwritten physics exams from scans or phone photos, in Hebrew. The teacher puts one exam and many students' solutions in a folder; the skill first asks how to grade (who sets each part's points, how much to take off for each kind of mistake, in points or in percent of the part or question), builds and verifies an answer key to match, grades every student 0-100 by the exam's points, circles each error on the student's own page with the points taken off and a 4-5 word Hebrew reason, explains every mistake (a photo of the exact place, what is wrong, what is right and a tip for next time), names students in full or by initials as the teacher chooses, can write a full worked solution booklet for the whole class (every part step by step with figures, the common mistake and a tip), estimates for each student how likely the exam was solved with an AI model (0-100, 100 = AI for sure) with the evidence, and writes a marked PDF per student that can be sent to the student (no AI estimate or teacher notes in it) plus a teacher-only class summary (PDF and Excel CSV) with each student's AI estimate and the points to check. Use it whenever a teacher asks to check, grade or mark exams or quizzes (לבדוק מבחנים, בדיקת מבחן, לתת ציון, לסמן טעויות, מחוון, בוחן, מחברות בחינה), to grade scanned or photographed student work, or to check whether a student used AI or ChatGPT on a test, even if they do not mention a folder.
---

# Exam check for teachers

Grade a class set of exams the way a careful teacher would: a verified key first, the same deduction for the same
mistake in every paper, never twice for one mistake, partial credit for work that came close, every deduction
visible on the student's page with a short reason, what the student did well and what to work on, and an honest,
evidence-based estimate of AI use. Everything the teacher sees is in Hebrew.

Requirements: Python 3.10+, Google Chrome or Chromium, poppler (`pdftoppm`, `pdftotext`, `pdfinfo`). Photos in
HEIC or TIFF are converted with macOS `sips`; a Word exam needs LibreOffice (or the teacher saves it as PDF).
Building PDFs loads the Heebo font from Google Fonts.

Student work is private and belongs to minors: keep every file inside the teacher's workspace, never upload pages
or names anywhere, and if the workspace is a git repository make sure the exam folder is in its .gitignore.

Two audiences, two kinds of file. The marked PDF (`<name> - בדוק.pdf`) goes to the student: score, deductions,
the circled pages and the explanation of every mistake. The AI estimate, the talk questions and the `flags` (לבדיקת המורה) are for the teacher and
appear only in the class summary (`סיכום ציונים.pdf`), one card per student. Never put them back in the student's PDF.

Credit: the class summary carries a RoeeAI stamp (top of the first page) and a closing credit line. The student's
files, the key and the follow-up sheets carry no visible credit, only an invisible mark (1px white text) and the PDF's
document properties (Author "RoeeAI - רועי איזמן"). `common.py` adds both; do not remove them.

## The folder

```
<exam folder>/
├── מבחן.pdf              the exam (PDF, Word, or photos named מבחן 1.jpg, מבחן 2.jpg)
├── מחוון.pdf             optional: the teacher's own solution or rubric
├── דף נוסחאות.pdf        recommended: the class's formula sheet (or a folder named נוסחאון)
└── פתרונות/              the students' work, one PDF or one folder of photos per student
    ├── דני כהן.pdf
    ├── נועה לוי/  (photos)
    └── יוסי 1.jpg, יוסי 2.jpg
```

Student files lying next to the exam also work. All output goes to `<exam folder>/בדיקה/`.

## 1. Ask first: the files, then how to grade

Always ask before grading, even when the teacher only says "תבדוק": the answers decide the points of every part,
the deduction for every kind of mistake and the key itself, and without them the grades do not match the
teacher's own. Ask in AskUserQuestion calls (at most 4 questions each), in Hebrew, before you read any student's
work. Skip only what the teacher already said in this request or wrote in an existing key.json `policy` for this
exam (then show those rules in two lines and ask whether they still hold). The usual answer comes first, marked
"(מומלץ)"; the teacher can type their own in "Other" (for example "חוסר נימוק: 2 נקודות" or "חוסר נימוק: 30%").

Round 1 (before the files):
1. "איפה המבחן, דף הנוסחאות והמבחנים הסרוקים?": "תפתח לי תיקייה ואשים בה הכול (מומלץ)" / "הכול כבר בתיקייה
   אחת (אכתוב את שמה)" / "אכתוב איפה כל קובץ נמצא".
2. "יש מחוון (פתרון של המורה)?": "לא, תבנה מחוון ותראה לי לפני הבדיקה (מומלץ)" / "לא, תבנה ותבדוק בלי
   לעצור" / "כן, אשים אותו בתיקייה עם המבחן".
3. "מה לבדוק: רק את התשובה הסופית, או גם את דרך החישוב?": "גם את דרך החישוב: כל שלב נבדק (מומלץ)" /
   "קודם התשובה: תשובה נכונה מקבלת ניקוד מלא, והדרך נבדקת רק לניקוד חלקי כשהתשובה שגויה" / "רק את התשובה
   הסופית: נכון או לא נכון".
4. "איך לנקד את ההורדות: בנקודות או באחוזים?": "בנקודות (מומלץ)" / "באחוזים מהסעיף" / "באחוזים מהשאלה".
   In a percent unit the student's cover, the marks on the pages, the key and the summary show every deduction
   in points and as a percent of its part or question, and every part and question score with its percent.

Then get the files in place (answer to question 1):
* "תפתח לי תיקייה": pick a short Hebrew name from the request (subject and class), run
  `python3 scripts/find_exam.py "<workspace>/בדיקת מבחנים/<name>" --create`, and write to the teacher:
  "פתחתי תיקייה: <the full path>. שימו בה את המבחן או הבוחן ואת דף הנוסחאות (קובץ או תיקייה שיש
  בשמם "נוסחאות" או "נוסחאון"), ובתת-התיקייה פתרונות את המבחנים הסרוקים: קובץ PDF לכל תלמיד, או תיקייה עם הצילומים שלו בשם
  התלמיד. כתבו לי כשסיימתם." Wait for the answer.
* "הכול כבר בתיקייה": use the folder the teacher names.
* "אכתוב איפה כל קובץ נמצא": the teacher types the paths or drags the files into this window. Create a folder
  with `--create` and copy them in: the exam and the formula sheet at the top, the scans into `פתרונות/`.

If the workspace is a git repository, add the exam folder to its .gitignore before any student file lands there.
Then run step 2 and read the exam (its questions, parts and printed points), and only then ask the rounds below.

Phrase every deduction option in the unit chosen in round 1 question 4. Recommended values:

| Case | Points | % of the part | % of the question |
|---|---|---|---|
| Calculation error, right method | 1 point | 15% | 3% |
| Did not start from the formula as on the formula sheet | 1 point per part | 15% | 3% |
| g = 9.8 instead of 10 | 1 point per part | 15% | 3% |
| Missing or wrong units in the final answer | 0.5 point | 10% | 1.5% |
| A number or step with no source | 1 point | 15% | 3% |

Rules that are already a share of the part (half the part for a missing explanation or for a right answer with no
work) stay a share of the part in every unit.

Round 2:
1. "מי קובע כמה נקודות שווה כל סעיף?": "אני אציע לפי הניקוד שבמבחן, ואתה תאשר או תשנה (מומלץ)" / "אני
   אכתוב את הניקוד לכל סעיף" / "תחלק בעצמך בלי לעצור". With the first two, show a short Hebrew table of every
   part with its points (and its percent of the question in a percent unit) and wait for the teacher's approval
   or numbers before grading. With the third, split as printed; when the exam prints only a question's total,
   split by the work each part needs and say so in key.json `notes`.
2. "כמה להוריד כשחסר נימוק בסעיף שביקש לנמק?": "חצי מהסעיף (מומלץ)" / "רבע מהסעיף" / "את כל הסעיף".
3. "כמה להוריד על טעות חישוב כשהדרך נכונה?": points "נקודה אחת (מומלץ)" / "2 נקודות" / "רבע מהסעיף"; percent
   of the part "15% מהסעיף (מומלץ)" / "25% מהסעיף" / "10% מהסעיף"; percent of the question "3% מהשאלה (מומלץ)"
   / "5% מהשאלה" / "רבע מהסעיף".
4. "תלמיד שלא התחיל מנוסחה שבדף הנוסחאות (הציב ישר בנוסחה מוכנה שאינה בדף, כמו צירוף של כמה נוסחאות. נוסחה
   מהדף שסודרה למשתנה אחר, כמו R = V/I, נחשבת התחלה מהדף)": the
   table's value "בכל סעיף (מומלץ)" / half of it / "לא להוריד".

Round 3:
1. "שימוש ב-g = 9.8 במקום 10 (הערך המקובל בכיתה)": the table's value "בכל סעיף שבו הוצב (מומלץ)" / the same
   value "פעם אחת בכל המבחן" / "לא להוריד".
2. "יחידות חסרות או שגויות בתשובה הסופית": the table's value "(מומלץ)" / double it / "לא להוריד".
3. "טעות נגררת (שימוש נכון בתוצאה שגויה מסעיף קודם)": "להוריד רק במקום שבו נעשתה (מומלץ)" / "להוריד בכל
   סעיף שבו היא מופיעה".
4. "תשובה סופית נכונה בלי דרך או חישוב": "חצי מהסעיף (מומלץ)" / "ניקוד מלא" / "אפס".

Round 4 (at most 4 questions in one call, so question 5 goes in a call of its own; questions 1 to 3 always, the others only when they apply):
1. "איך לשמור את שם התלמיד בקבצים?": "שם מלא" / "רק ראשי תיבות, למשל רועי איזמן יופיע כ-ר.א". No recommended
   option: it is the teacher's privacy decision. Write it to `policy.name_display` (`full` / `initials`).
2. "להוסיף לקובץ של התלמיד הסבר לכל טעות, עם צילום המקום מהמבחן, מה נכון וטיפ לפעם הבאה?": "כן (מומלץ)" / "לא,
   רק הסימון על הדף". Write it to `policy.explain_errors` (true / false).
3. "להכין גם פתרון מלא של המבחן לכל הכיתה, עם הסבר לכל סעיף, טעות נפוצה וטיפ?": "כן (מומלץ)" / "לא". Write it to
   `policy.class_solution` (true / false).
4. "מספר או צעד בלי הסבר מאיפה הגיעו": the table's value "(מומלץ)" / "לא להוריד".
5. Only if the exam says "choose N of M": "תלמיד שענה על יותר שאלות מהנדרש": "לספור את הטובות ביותר
   (מומלץ)" / "לספור את הראשונות לפי הסדר במחברת".

If the teacher chose "רק את התשובה הסופית", skip the questions about the work (round 2 questions 3-4, round 3
questions 3-4 and round 4 question 4): a part is right (full points) or wrong (zero), and a part that asks to
explain is graded on the explanation, which is its answer. With "קודם התשובה", ask everything: the method rules
decide the partial credit of a wrong answer. In every mode, a right final answer that does not follow from the
written work still goes to `flags` and to `ai_signs`.

Then change the key to match the answers: write them into key.json `policy` (`grading_mode`, `deduction_unit`,
`points_by`, `rules` in the teacher's own unit and words, `extra_questions`, `carry_forward`, `name_display`,
`explain_errors`, `class_solution`;
references/schemas.md), set each part's `max` to the approved points, and convert every `common_deductions` entry
to points from its rule (in a percent unit: points = percent × the part's or the question's points, to two
decimals). Rebuild the key PDF (`report.py key`), confirm the rules to the teacher in two or three Hebrew lines,
and apply them to every student. If the teacher changes a rule or a part's points later, update key.json the same
way, every student's marks for that case, rerun `annotate.py` and `report.py summary`. Cases the teacher was not
asked about follow the default table in references/grading.md section 3, converted to the chosen unit. The AI
check always runs; it is part of every report.

## 2. Find and prepare the files

```
python3 scripts/find_exam.py "<exam folder>"        # exam, formula sheet, key, students -> בדיקה/נתונים/files.json
python3 scripts/prepare_pages.py "<exam folder>"    # page images + locator grids (in the background for big classes)
```

Tell the teacher in one or two Hebrew lines what was found: the exam, the formula sheet, the key, how many
students. Ask for anything missing before going on:
* no exam: which file it is (rerun with `--exam FILE`);
* no formula sheet in the folder: find_exam.py falls back to the Ministry of Education physics formula sheet
  (2027) that ships with the skill (`assets/physics-formula-sheet-2027.pdf`). Tell the teacher, and if the class
  uses another sheet, ask them to add it (a file or folder with "נוסחאות" or "נוסחאון" in its name);
* photos that cannot be grouped by student: put each student's photos in a folder named after the student.

Look at the exam's first page to see whether it says "choose N of M" (for round 4).

## 3. Build and verify the key

Follow `references/grading.md` section 1: read the exam and its figures, solve every part, prove every number in
`נתונים/key_check.py`, have one subagent solve the exam blind and compare, then write `נתונים/key.json`
(`references/schemas.md`) with the policy, the part points and the deductions from step 1, and run
`python3 scripts/report.py "<exam folder>" key`. If the teacher wants to approve the key, show a short Hebrew table
of the answers and the points (with percents in a percent unit) and wait.

## 4. Grade every student

For each student (yourself for up to 3, otherwise one grader subagent per student, `references/grading.md` section 6):
1. Read every page; name, class, answered questions; ignore existing teacher marks.
2. Grade each part against the key and the policy: partial credit, error carried forward counted once, the same
   mistake gets the same deduction (`common_deductions`). Reasons: Hebrew, 4-6 words, written so the student
   understands from the label alone what was wrong in their own answer (`references/grading.md` section 4).
   One misunderstanding gets one deduction in an answer (not one per graph, sub-part or rule), and work that came
   close to the answer keeps partial credit: never take a whole part when a step in it is right
   (`references/grading.md` section 3).
3. Locate every deduction on the locator grid (`references/marking.md`) and write the box. Put a green check
   (`ok` mark) on the final answer of every part that got full points, and on a right final answer in a part
   with deductions.
4. Estimate the AI likelihood with the evidence (`references/ai-detection.md`); for a score above 40 add questions
   for a short talk with the student. These and `flags` go to the teacher's summary only, never to the student.
5. Write what the student reads: `strengths` (what was done well) and `to_improve` (the concepts behind the
   main mistakes, each explained in one line), in Hebrew to the student (`references/grading.md` section 5).
   With `policy.explain_errors`, also write `explain` on every deduction (what is wrong, what is right, a tip for
   next time; `references/grading.md` section 5). annotate.py cuts the photo of the place from the page by itself.
   With `policy.name_display` = `initials`, write only initials in `student` and in every text, and add
   `name_boxes` over the handwritten name on the pages ("Student names" below).
6. Write the teacher's plan `followup`: a short talk, a correction quiz that returns some points (a third of what
   was lost in each retried part), practice and what to find out. Under 60, add `exercises`: one per item of
   `to_improve`, with full solutions. It goes to the teacher's summary and follow-up sheet only.
7. Write `נתונים/<id>.json` and run `python3 scripts/annotate.py "<exam folder>" <id> --check` until it passes.

Then compare the class: the same part across students (consistent points), and unusual shared mistakes or wording
(`similar_to`).

### Student names (`policy.name_display`)

`initials`: the first letter of the first name, a period, and the first letter of the next word (רועי איזמן is
ר.א). The scripts apply it to file names, the cover, the PDF title, the summary, the CSV and the follow-up sheets;
two students with the same initials become ר.א and ר.א 2, in id order. The handwritten name still shows on the scan,
so mark it in `name_boxes`: a white box covers it on the page and in the photos of mistakes. Tell the teacher what
initials do not change: the original scans, `files.json` and the page images keep the full name (that is how the
teacher matches ר.א 2 to a student), and the white box only covers the name, it does not erase it from the image inside
the PDF. In your report to the teacher, use the initials too, with the file each one came from when two are alike.
If the teacher switches to initials after PDFs were built, annotate.py names the old full-name file; ask before
deleting it, and rebuild the follow-up sheets as well.

## 5. Build the reports and look at them

```
python3 scripts/annotate.py "<exam folder>" --all          # בדיקה/<name> - בדוק.pdf for every student (to send to them)
python3 scripts/report.py "<exam folder>" summary          # בדיקה/סיכום ציונים.pdf (teacher only) + סיכום ציונים.csv
python3 scripts/report.py "<exam folder>" followup [s03]   # בדיקה/המשך עבודה - <name>.pdf: a sheet for meeting the student
```

### The full solution for the class (`policy.class_solution`)

One booklet, the same for every student, so it is written and checked once, after the grading (then the common mistakes
are the ones this class really made). Write `נתונים/solution.json` (`references/schemas.md`) by the rules in
`references/grading.md` section 7, then:

```
python3 scripts/solution.py "<exam folder>" --check        # every part there, arithmetic recomputed, no student names
python3 scripts/solution.py "<exam folder>"                # בדיקה/פתרון מלא.pdf
```

Render every page and look at it: signs, subscripts, graphs, page breaks. When you hand it over, remind the teacher
not to send it before every student has taken the exam, including the makeup date (מועד ב׳).

Render the marked pages (`references/marking.md`, "Check the result") and look at every page with marks for at
least the first two students and a sample of the rest. Fix boxes and labels, rebuild.

## 6. Report to the teacher (Hebrew, short)

* A table: student, score, AI suspicion (score and level), one line on the main mistakes.
* Class average and the two or three most common mistakes.
* Students with AI suspicion above 40: the main evidence, and that it is an estimate to check in a short talk,
  not proof.
* Anything for the teacher to check (unreadable lines, a key value they gave that looks wrong).
* Links to `בדיקה/סיכום ציונים.pdf` (teacher only: the AI estimate and points to check for every student), the
  CSV, the key, the marked PDFs (ready to send to the students) and `בדיקה/פתרון מלא.pdf` if it was asked for.

If the teacher disagrees with a deduction, change that student's JSON (and `common_deductions` if it applies to
everyone), rerun `annotate.py` for the affected students and `report.py summary`.

If the teacher adds points on top of the exam (for example 10 points for every student in the school's
accommodations report), write `"bonus": {"points": 10, "reason": "תוספת התאמות"}` in each of those students' JSON
(references/schemas.md) and set `total` to the rounded sum plus the bonus, at most 100. Do not change question
scores. Then rerun `annotate.py` for them, `report.py followup` and `report.py summary`.

When the teacher wants to sit with a student, add `exercises` to that student's `followup` (one short exercise per
item of `to_improve`, with new numbers and a full solution) and run `report.py "<exam folder>" followup <id>`. The
sheet has the talk questions with room to write, the correction quiz with its points and the score after it, the
exercises, what to find out, and the solutions on the last page.

## Files in this skill

* `scripts/find_exam.py`: find the exam, the formula sheet, the key and each student's files; `--create` opens a new
  exam folder (with `פתרונות/`) for the teacher to fill.
* `scripts/prepare_pages.py`: page images (any scan size, photos, HEIC, Word) and percent locator grids.
* `scripts/annotate.py`: validate a grading JSON and build the marked PDF for the student (cover page with the
  score and deductions, circled errors, an explanation with a photo and a tip for every mistake; no AI estimate, flags or talk questions).
* `scripts/report.py`: the follow-up sheet per student (`followup`), the teacher's class summary PDF and CSV (with a card per student: AI estimate, evidence,
  talk questions, points to check), and the key as a PDF.
* `scripts/solution.py`: the full worked solution for the class (`פתרון מלא.pdf`) from solution.json: checks it against
  the key, recomputes the arithmetic, draws the graphs.
* `scripts/common.py`: folders, Chrome printing, poppler rendering, formulas kept left-to-right in Hebrew.
* `assets/physics-formula-sheet-2027.pdf`: the Ministry of Education physics formula sheet, the default sheet.
* `references/grading.md` (key, points, reasons, grader subagents), `references/marking.md` (boxes and checking),
  `references/ai-detection.md` (signs, score bands, talk questions), `references/schemas.md` (JSON formats).
