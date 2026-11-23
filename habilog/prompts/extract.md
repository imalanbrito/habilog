Author: {name}

Known projects:
{projects}

Project hint from the author: {project_hint}

Transcript of the author's video log ([mm:ss] marks):
<transcript>
{transcript}
</transcript>

File a journal entry. Return a single JSON object with these keys:
- "project": project name (reuse a known project name if it matches)
- "title": one-line headline, specific, like a good news headline (no clickbait)
- "summary": 2-4 sentences, plain language
- "did", "problems", "solutions", "decisions", "results", "learned", "next_steps": lists of short items
  (decisions should include the why; results should be concrete; empty list if not mentioned)
- "tech": technologies/tools mentioned
- "tags": 3-6 lowercase tags, no spaces
- "quotes": up to 3 literal sentences from the transcript that are clear and quotable
- "sensitive": anything that could be confidential or that the author should double-check before sharing
- "questions": up to {max_questions} follow-up questions a sharp reporter would ask to make this
  story concrete and credible (missing metrics, the why behind a decision, what was hard, who it helps).
  Ask in the author's language. Do not ask about things already answered.
