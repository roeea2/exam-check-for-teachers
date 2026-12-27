# JSON formats

All files live in `<exam folder>/בדיקה/נתונים/`. Write them with `ensure_ascii=False` (Hebrew stays readable).
`annotate.py --check` validates the student files; fix every ERROR it prints.

## files.json and pages.json (written by the scripts)

`find_exam.py` writes `files.json`: `exam.files`, `exam.text_layer`, `key.files`, `formulas.files` (the formula
sheet, a file or a folder with "נוסחאות" or "נוסחאון" in its name; `formulas.bundled` is true when the folder had
none and the skill's own Ministry of Education sheet is used), and `students`, each with
`id` (s01, s02 ...), `name` (empty when the file name is generic, then read it from the first page), `label`
(file or folder name) and `files`. `prepare_pages.py` writes `pages.json`: document id to page images.

## key.json (you write it)

```json
{
  "title": "מבחן מסכם אלקטרוסטטיקה יב",
  "n_questions": 4,
  "choose": 3,
  "policy": {
    "grading_mode": "full_work",
    "deduction_unit": "points",
    "points_by": "approved",
    "extra_questions": "best",
    "carry_forward": true,
    "name_display": "full",
    "explain_errors": true,
    "class_solution": true,
    "rules": [
      {"case": "חוסר נימוק כשהשאלה ביקשה לנמק", "deduct": "חצי מהסעיף"},
      {"case": "טעות חישוב כשהדרך נכונה", "deduct": "נקודה אחת"},
      {"case": "לא התחיל מהנוסחה כפי שהיא בדף הנוסחאות", "deduct": "נקודה אחת בכל סעיף"},
      {"case": "שימוש ב-g = 9.8 במקום 10", "deduct": "נקודה אחת בכל סעיף שבו הוצב"},
      {"case": "יחידות חסרות או שגויות בתשובה הסופית", "deduct": "חצי נקודה"},
      {"case": "טעות נגררת", "deduct": "רק במקום שבו נעשתה"},
      {"case": "תשובה סופית נכונה בלי דרך", "deduct": "חצי מהסעיף"},
      {"case": "מספר או צעד בלי הסבר", "deduct": "נקודה אחת"}
    ],
    "summary": "כללי ההורדה שבחר/ה המורה לפני הבדיקה. מקרים אחרים לפי טבלת ברירת המחדל."
  },
  "questions": [
    {"q": 3, "topic": "כדור מוליך וקליפה", "max": 33.33,
     "parts": [
       {"part": "א", "max": 8,
        "answer": "Q = 8.33·10⁻⁹ C ,  r_B = 0.1 m",
        "start_formula": "V = kQ/r (בתוך מוליך: V = kQ/R), E = kQ/r²",
        "method": "V בתוך מוליך שווה ל-V על פניו: 1500 = kQ/0.05. אחר כך 7500 = kQ/r²",
        "full_credit": "נימוק שהפוטנציאל בתוך המוליך קבוע, הצבה נכונה, יחידות",
        "common_deductions": [{"reason": "חסר נימוק לפוטנציאל בתוך המוליך", "points": -2},
                              {"reason": "טעות חישוב בהוצאת השורש", "points": -1}]}
     ]}
  ],
  "notes": ["בשאלה 2 סכום הסעיפים 33 ולא 33.33 (כך במבחן)."]
}
```

* `max` of a part: the points printed in the exam. When the exam prints only per-question points, split them
  sensibly and say so in `notes`.
* `policy.grading_mode`: `full_work` (every step checked), `answer_first` (a right answer gets full points, the
  work decides partial credit for a wrong one) or `final_answer` (right or wrong only).
* `policy.deduction_unit`: `points` (default), `percent_part` or `percent_question`, the teacher's answer in
  SKILL.md step 1. Marks and `common_deductions` always store points; in a percent unit they come from the rule
  (points = percent × the part's or the question's `max`, two decimals), and annotate.py and report.py print the
  percent next to every deduction, part score and question score.
* `policy.points_by`: who set each part's `max`: `teacher`, `approved` (proposed from the exam, approved by the
  teacher) or `auto` (split as printed). It is printed in the key.
* `policy.rules`: the teacher's answers from SKILL.md section 2, in Hebrew, one rule per case (a custom rule
  typed in "Other" goes in as written). `extra_questions` is `best` or `first`; `carry_forward` false means
  the teacher wants a carried-forward error deducted in every part. `report.py key` prints the rules.
* `policy.name_display`: `full` (default) or `initials` (רועי איזמן is printed as ר.א everywhere; SKILL.md "Student
  names"). `policy.explain_errors`: true when every deduction needs an `explain`; `--check` then warns about each
  one without it. `policy.class_solution`: true when the teacher wants the full solution booklet (solution.json).
* `common_deductions` grows while you grade: the same mistake gets the same deduction for every student, and
  its points must follow `policy.rules`.
* `answer` holds the final values (with the formula sheet's constants, and g = 10 unless told otherwise); keep the computation that proves
  them in `key_check.py` next to it. `start_formula`: the formula-sheet formula(s) a full answer starts from.

## <id>.json, one per student (you or a grader subagent write it)

```json
{
  "id": "s01",
  "student": "דני כהן",
  "class": "יב 1",
  "answered": [3, 4, 2],
  "counted": [3, 4, 2],
  "questions": [
    {"q": 3, "title": "כדור מוליך", "max": 33.33, "score": 28.33,
     "parts": [
       {"part": "א", "max": 8, "score": 7,
        "marks": [
          {"kind": "deduct", "points": -1, "reason": "חסר הסבר למקור 75", "page": 2, "box": [23, 16, 9, 6],
           "explain": {"wrote": "הצבת 75 בנוסחה בלי לכתוב מאיפה הוא הגיע.",
                       "why": "בלי מקור אי אפשר לדעת אם הדרך נכונה.",
                       "right": ["כותבים את החישוב שנותן את המספר:", "f: 1500·0.05 = 75"],
                       "tip": "ליד כל מספר שלא נתון בשאלה לכתוב מאיפה הוא."}},
          {"kind": "ok", "page": 1, "box": [31, 72, 30, 5]}
        ]},
       {"part": "ו", "max": 3, "score": 0,
        "marks": [{"kind": "deduct", "points": -3, "reason": "הסעיף לא נענה כלל", "page": 6, "box": [70, 5, 25, 5]}]}
     ]}
  ],
  "total": 74,
  "ai": {
    "score": 12,
    "summary": "הפתרון נראה עבודה עצמית: טעויות אישיות, מחיקות וקיצורי דרך.",
    "human_signs": ["חוסר עקביות בין סעיף א ל-ב בשאלה 2", "המספר 75 חושב בראש בלי הסבר"],
    "ai_signs": ["חלק מהנימוקים מנוסחים כמו בספר"],
    "questions": ["מה זה ה-75 שכתבת בשאלה 3א? איך הגעת אליו?"]
  },
  "strengths": ["כל חישוב התחיל מנוסחה מדף הנוסחאות, עם יחידות (שאלה 3א, 3ב)"],
  "to_improve": ["פוטנציאל בתוך מוליך: הוא קבוע ושווה לפוטנציאל על פני המוליך, ולכן V = kQ/R"],
  "flags": ["עמוד 6 חתוך בתחתית: ייתכן שחסרה שורה"],
  "followup": {
    "talk": {"intro": "הטעות המרכזית: גרף מהירות-זמן נקרא כגרף מקום.",
             "questions": ["מה אומר קו אופקי בגרף מהירות?", "מה מייצג השטח מתחת לגרף?"]},
    "retry": {"intro": "על כל סעיף שנפתר נכון חוזר שליש מהנקודות שירדו בו.",
              "items": [{"part": "1ב", "task": "לחשב את המרחק מהשטח מתחת לגרף.", "points": 1.67}]},
    "practice_intro": "דף תרגול אישי, תרגיל לכל פער.",
    "practice": ["קריאת גרף מהירות", "שטח מתחת לגרף"],
    "check": ["3ה(2) לא נענה: לברר אם נגמר הזמן."],
    "exercises": [{"topic": "שטח מתחת לגרף", "q": "רוכב נע 3 שניות במהירות 6 m/s ואז מאט עד עצירה תוך 2 שניות.",
                   "parts": ["חשבו את המרחק עד העצירה."],
                   "solution": ["המרחק הוא השטח מתחת לגרף המהירות.", "f: x = 6·3 + ½·2·6 = 24 m"]}]
  },
  "notes": [{"kind": "note", "page": 4, "box": [10, 40, 30, 6], "text": "סימון של המורה, לא נבדק"}],
  "name_boxes": [{"page": 1, "box": [60, 4, 30, 4]}],
  "similar_to": []
}
```

Rules `annotate.py` enforces:
* every part: `score = max + sum(deduction points)`, and `0 ≤ score ≤ max`;
* every question: `score = sum(part scores)`;
* `total = round(sum of the counted questions' scores)`, between 0 and 100;
* optional `"bonus": {"points": 10, "reason": "תוספת התאמות"}` when the teacher adds points on top of the exam
  (for example for students with accommodations): then `total = min(100, round(sum + bonus.points))`. The cover
  of the student's PDF shows the bonus row (reason, points, grade before and after), the summary marks it `(+10)`
  and the CSV has a תוספת column;
* a deduction has negative `points` and a `reason` (aim for 4-5 Hebrew words, 3-6 accepted);
* `box` is `[x, y, w, h]` in percent of the page image (x from the left edge, y from the top), read from the
  locator grid; `page` is 1-based in the student's own page order;
* `ai.score` is 0-100 (100 = solved with AI for sure), with evidence lists.
* `ai` and `flags` are printed only in the teacher's class summary (`report.py summary`), never in the student's
  marked PDF.
* `strengths` and `to_improve` (2-4 Hebrew items each, written to the student, grading.md section 5) are printed
  on the cover of the student's marked PDF.
* `followup` (the teacher's plan with the student, grading.md section 5) is printed only in the teacher's summary,
  in the student's card: a short talk, a correction quiz whose `items` each return `points` (the summary adds them
  up and shows the score after a full correction, capped at 100), practice topics and what to find out.
  `exercises` (topic, question, parts, solution) are required under `policy.exercises_below` (default 60) and
  optional above it. They print in the summary card and in the follow-up sheet (`report.py followup`); a solution
  line that starts with `f:` is printed as a left-to-right formula line.

* `explain` on a deduction (grading.md section 5): `why`, `right` and `tip` are required, `wrote` is optional. Each is
  a string or a list of lines (`wrote`: a string), and a line that starts with `f:` is a left-to-right formula. The
  student's PDF then ends with "הסבר הטעויות": a table of the mistakes and a card for each, with a photo cut around
  the mark's `box`. `crop: [x, y, w, h]` (percent) picks a different part of the page for the photo; a mark
  without a box gets a card without a photo.
* `name_boxes`: where the handwritten name is, one box per page that shows it. A white box covers it in the marked
  PDF. Needed in `initials` mode; `[]` means no page shows the name.

Mark kinds: `deduct` (red circle and label with the points and the reason), `ok` (green check at the right edge
of the box, optional), `note` (blue dashed box with `text`, no points). A deduction without a box (for a part the
student skipped and no natural place on the page) appears on the cover page only. `label_at: [x, y]` puts the
label's top-right corner at that point when the automatic place (under the circle) covers writing;
`label_at: [x, y, "left"]` puts its top-left corner there (for a free space to the right of the circle).
`label_w: 16` limits the label to 16% of the page width so it wraps into a narrow margin.

## solution.json (the full solution for the class, when `policy.class_solution` is true)

```json
{
  "title": "מבחן במכניקה",
  "questions": [
    {"q": 1, "topic": "גרף מהירות-זמן",
     "given": ["הגרף מהמבחן. הכיוון החיובי הוא כיוון התנועה."],
     "figure": {"page": 1, "crop": [20, 33, 64, 25]},
     "parts": [
       {"part": "ב",
        "find": "המרחק עד העצירה.",
        "given": "2 שניות במהירות 24 m/s, ואז 4 שניות של האטה עם a = −6 m/s².",
        "formula": "x = x_0 + v_0·t + ½·a·t²",
        "why": "התאוצה משתנה ברגע 2 s, ולכן מחשבים כל קטע לחוד.",
        "steps": ["#קטע ראשון", "f: x_1 = 24·2 = 48 m", "#קטע שני", "f: x_2 = 24·4 + ½·(−6)·4² = 48 m",
                  "f: a = {0 − 24|6 − 2} = −6 m/s²"],
        "figure": {"caption": "השטח מתחת לגרף הוא המרחק.",
                   "plot": {"x": {"min": 0, "max": 8, "step": 1, "name": "t(s)"},
                            "y": {"min": 0, "max": 30, "step": 6, "name": "v(m/s)"},
                            "fill": [{"points": [[0, 24], [2, 24], [6, 0], [0, 0]]}],
                            "series": [{"points": [[0, 24], [2, 24], [6, 0]], "color": "red"},
                                       {"poly": [0, 3], "from": 0, "to": 8, "color": "blue", "dash": true}],
                            "guides": [[4, 12]],
                            "dots": [{"at": [4, 12], "text": "(4, 12)", "shift": [34, 4]}],
                            "labels": [{"at": [1, 24], "text": "א", "color": "red"}]}},
        "answer": "96 m",
        "mistake": "להציב בקטע השני 6 s במקום 4 s. מציבים כמה זמן נמשך הקטע.",
        "tip": "לחשב שוב כשטח מתחת לגרף ולהשוות."}
     ]}
  ]
}
```

* Every part of key.json appears, with all the fields above except `figure`. A part that needs no formula has
  `no_formula` (one line that says what is used instead) in place of `formula`.
* `find`, `given`, `why`, `steps` and `answer` take a string or a list of lines; `formula` a string or a list. A line
  that starts with `f:` is a left-to-right formula, and one that starts with `#` is a small heading. For a part with
  (1) and (2), write `answer` as two lines.
* Formula writing: `{a|b}` is a stacked fraction, `x_0` and `v_[max]` are subscripts (only `x_0` style inside a
  sentence), minus is `−`, times is `·`, "therefore" is `⟹`.
* `figure`: one or a list. `plot` draws a graph; a series is straight segments (`points`) or a polynomial (`poly`,
  lowest power first, on `from`..`to`), and any other curve is many computed `points`. `svg` is a file name in the
  data folder (free-body diagrams, circuits, ray diagrams: draw to scale from the numbers, font set in the file). `page` with `crop` (percent) shows a
  piece of the exam page. Colors: red, blue, green, purple, gray, ink. `shift` moves a label, in pixels.
* `--check` recomputes every equality between two plain numbers or arithmetic expressions. It does not check algebra,
  physics or words.
