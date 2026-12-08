"""Generate one offline HTML file from validated quiz IR."""

from html import escape


def render_html(quiz):
    fields = []
    for index, question in enumerate(quiz["questions"]):
        correct = question["correct_index"]
        points = question["points"]
        prompt = escape(question["prompt"])
        choices = "\n".join(
            f'<label><input type="radio" name="q{index}" '
            f'value="{choice_index}" required> ({escape(question["labels"][choice_index])}) {escape(choice)}</label>'
            for choice_index, choice in enumerate(question["choices"])
        )
        fields.append(
            f'<fieldset data-answer="{correct}" data-points="{points}">'
            f'<legend>{index + 1}. {prompt} ({points} pts)</legend>{choices}<p class="feedback" aria-live="polite"></p></fieldset>'
        )
    questions = "\n".join(fields)
    total = quiz["total_points"]
    title = escape(quiz["title"])
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
body {{ color: #172a25; background: #f4f7f4; font: 1rem system-ui; padding: 1rem; }}
main {{ max-width: 42rem; margin: 2rem auto; }}
fieldset {{ background: white; border: 1px solid #a9bcb3; border-radius: .5rem;
  margin: 0 0 1.5rem; padding: 1rem; overflow-wrap: anywhere; }}
legend {{ font-weight: 650; }}
label {{ display: block; padding: .45rem 0; }}
button {{ color: white; background: #205d45; border: 0; border-radius: .4rem;
  padding: .65rem 1rem; font: inherit; cursor: pointer; }}
output {{ display: block; margin-top: 1rem; font-weight: 650; }}
</style>
</head>
<body><main>
<h1>{title}</h1>
<form id="quiz">
{questions}
<button type="submit">Check score</button>
<output id="score" role="status"></output>
</form>
</main>
<script>
const quiz = document.querySelector("#quiz");
quiz.addEventListener("submit", (event) => {{
  event.preventDefault();
  let score = 0;
  for (const question of quiz.querySelectorAll("fieldset")) {{
    const selected = question.querySelector("input:checked");
    const correct = selected?.value === question.dataset.answer;
    question.querySelector(".feedback").textContent = correct ? "Correct" : "Incorrect";
    if (correct) {{
      score += Number(question.dataset.points);
    }}
  }}
  document.querySelector("#score").textContent = `Score: ${{score}} / {total}`;
}});
</script>
</body></html>
"""
