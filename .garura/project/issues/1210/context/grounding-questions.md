# The questions of this work, and their answers.

- id: "Q1"
  asked_at: "2026-12-25T09:14:45"
  topic: "product"
  question: "An agent saves the output of a script, and the output shows lines of a test it may not see. When it reads its own file back, is that still a leak?"
  source: "/fix-work, the defect analyst"
  options: null
  proposed_answer: "Yes. The agent may read its own file, but hidden text that the file shows is still named as a leak. If no, the check does not look inside an agent's own files."
  basis: ".garura/product/product/garura/QUESTIONS.md, Q47"
  impact_if_unknown: "A builder could see the hidden tests through a saved file."
  blocking: true
  user_decision: null
  user_answer: null
  resolved_at: null

- id: "Q48"
  asked_at: "2026-12-25T09:16:11"
  topic: "product"
  question: "An agent saves the output of a script, and the output shows lines of a test it may not see. When it reads its own file back, is that still a leak?"
  source: "/fix-work, the defect analyst"
  options: null
  proposed_answer: "Yes. The agent may read its own file, but hidden text that the file shows is still named as a leak. If no, the check does not look inside an agent's own files."
  basis: ".garura/product/product/garura/QUESTIONS.md, Q47"
  impact_if_unknown: "A builder could see the hidden tests through a saved file."
  blocking: true
  user_decision: null
  user_answer: null
  resolved_at: null

- id: "Q49"
  asked_at: "2026-12-25T09:19:56"
  topic: "product"
  question: "An agent saves the output of a script, and the output shows lines of a test it may not see. When it reads its own file back, is that still a leak?"
  source: "/fix-work, the defect analyst"
  options: null
  proposed_answer: "Yes, where the text shows the hidden file's name and line number. If no, the check does not look inside an agent's own files."
  basis: ".garura/product/product/garura/QUESTIONS.md, Q47"
  impact_if_unknown: "A builder could see the hidden tests through a saved file."
  blocking: true
  user_decision: null
  user_answer: null
  resolved_at: null
