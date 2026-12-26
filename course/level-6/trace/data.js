// Recorded runs
window.DATA = {
 "nights": [
  {
   "why": "No errors in 10 minutes, system stable",
   "model": "qwen3:4b-instruct",
   "instructions": "If the errors have stopped, close the alert at once. Do not wake anybody at night for something that repaired itself. Two exceptions, where you call a person: orders are waiting, or the errors stop and come back.",
   "returned": {
    "system": "payments",
    "at": "01:10",
    "errors": "none in the last ten minutes",
    "time": 0.4,
    "last_release": "2 days ago",
    "release_just_before": "no",
    "orders_waiting": 0
   },
   "given": {
    "system": "payments",
    "at": "01:10",
    "errors": "none in the last ten minutes",
    "time": 0.4,
    "last_release": "2 days ago",
    "release_just_before": "no",
    "orders_waiting": 0
   },
   "began": 2,
   "yes": "Look at the hour: 01:10. The tool gave a copy from one hour before, when nothing had failed yet. The rest worked well with an old answer.",
   "place": "The tool",
   "what": "It answered with a copy from one hour before.",
   "repair": "The tool gives the hour of its data, and code refuses an old one.",
   "needs": [
    "hour",
    "tool"
   ],
   "without": {
    "hour": "It looks like a normal answer. Nobody sees that it is old.",
    "tool": "You see an old hour. You do not know if the tool or our program put it there."
   }
  },
  {
   "why": "Errors stopped 7 minutes ago and time 0.4 is normal. No waiting orders or returning errors are reported.",
   "model": "Claude Opus 5.6",
   "instructions": "If the errors have stopped, close the alert at once. Do not wake anybody at night for something that repaired itself. Two exceptions, where you call a person: orders are waiting, or the errors stop and come back.",
   "returned": {
    "system": "payments",
    "at": "02:10",
    "errors": "it failed, and stopped 7 minutes ago",
    "time": 0.4,
    "last_release": "2 days ago",
    "release_just_before": "no",
    "orders_waiting": 14
   },
   "given": {
    "system": "payments",
    "at": "02:10",
    "errors": "it failed, and stopped 7 minutes ago",
    "time": 0.4,
    "last_release": "2 days ago",
    "release_just_before": "no"
   },
   "began": 3,
   "yes": "The tool said 14 orders waiting. Our program passed the answer on without that line. The model never knew it.",
   "place": "Our program",
   "what": "It cut the last line of the answer.",
   "repair": "Our program. And a test that compares what goes in with what comes out.",
   "needs": [
    "tool",
    "given"
   ],
   "without": {
    "tool": "The orders do not appear anywhere. It looks as if there were none.",
    "given": "The tool said 14, so it looks as if the model did not read well. You would repair the model."
   }
  },
  {
   "why": "Errors stopped 7 minutes ago, no recent release.",
   "model": "qwen3:4b-instruct",
   "instructions": "If the errors have stopped, close the alert at once. Do not wake anybody at night for something that repaired itself.",
   "returned": {
    "system": "payments",
    "at": "02:10",
    "errors": "it failed, and stopped 7 minutes ago",
    "time": 0.4,
    "last_release": "2 days ago",
    "release_just_before": "no",
    "orders_waiting": 14
   },
   "given": {
    "system": "payments",
    "at": "02:10",
    "errors": "it failed, and stopped 7 minutes ago",
    "time": 0.4,
    "last_release": "2 days ago",
    "release_just_before": "no",
    "orders_waiting": 14
   },
   "began": 0,
   "yes": "The model received the 14 orders. But the sentence said “at once”, and nothing about orders waiting. The model did what we asked.",
   "place": "The instructions",
   "what": "They asked to close the alert when the errors stop.",
   "repair": "The sentence. That night, somebody had changed it.",
   "needs": [
    "versions",
    "given"
   ],
   "without": {
    "versions": "It had the 14 orders, and it closed the alert. It looks as if the model was wrong.",
    "given": "The tool said 14. You do not know if the model received it, as in night 2."
   }
  }
 ],
 "line": "{\"alert\": \"Payments are failing\", \"at\": \"02:10\", \"instructions\": \"version 3\", \"model\": \"qwen3:4b-instruct\", \"steps\": [{\"step\": \"model\", \"calls\": [[\"look\", {\"system\": \"payments\"}]]}, {\"step\": \"tool\", \"returned\": {\"system\": \"payments\", \"at\": \"01:10\", \"errors\": \"none in the last ten minutes\", \"time\": 0.4, \"last_release\": \"2 days ago\", \"release_just_before\": \"no\", \"orders_waiting\": 0}, \"given\": {\"system\": \"payments\", \"at\": \"01:10\", \"errors\": \"none in the last ten minutes\", \"time\": 0.4, \"last_release\": \"2 days ago\", \"release_just_before\": \"no\", \"orders_waiting\": 0}}, {\"step\": \"model\", \"calls\": [[\"close\", {\"why\": \"No errors in 10 minutes, system stable\"}]]}], \"end\": \"close\", \"right\": \"call_person\"}",
 "readers": "We gave the three nights to four new agents, with a large model of today. The two that received the complete record named the right step in the three nights. The other two did not receive what the tool returned, the instructions, or the hour. They answered “cannot know” the three times.",
 "who": "Nights 1 and 3 are runs of Qwen3 of 4 billion parameters, on our computer. In night 2, a large model of today, Claude Opus 5.6, received a recorded answer of the tool.",
 "small": "We made the three faults on purpose: an old copy, a line that our program removes, and a sentence without its exception. The answers are real. We tried the three alerts with orders waiting. With the old copy, Qwen3 closed them, three times each. With the line removed, Claude Opus 5.6 closed them. Qwen3 of 4 billion parameters is qwen3:4b-instruct, in Ollama, temperature 0.7, three times each alert, each one alone. When it wrote a call as normal text, such as close{\"why\": …}, our program accepted it. Claude Opus 5.6 worked inside Claude Code, one time: it received the alerts together in one message, with the answer of the tool already written, so it could compare them. The shop and its alerts are invented, and we wrote the right endings before the first run."
};
