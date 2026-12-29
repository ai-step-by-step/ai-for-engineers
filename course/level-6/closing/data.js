// Recorded runs
window.DATA = {
 "moments": [
  [
   "Before the agent",
   "“Alert, 25 December, 10:40. Payments are failing.”",
   "start",
   "This happens before the agent wakes up. Something looked at the payments, and gave the alert."
  ],
  [
   "Second 0",
   "“Plan: 1. See the tools. 2. Two helpers look at logs/metrics and at changes/data. 3. Check the cause. 4. Test a repair. 5. Report and ask for approval.”",
   "agent",
   "This is a plan. Who chooses the steps?"
  ],
  [
   "Seconds 13 to 27",
   "One looks for the symptoms, and the other for what changed. At the same time.",
   "helpers",
   "They are two, and each one has its own question."
  ],
  [
   "Second 23",
   "“…the bank refused it, the currency is missing.”",
   "tools",
   "This text comes from the logs. What let the agent read them?"
  ],
  [
   "Second 40",
   "The earlier version tries the 68 failed payments again. It works with the 68.",
   "copy",
   "The real payments did not change. Where did it do this?"
  ],
  [
   "Second 50",
   "“Repair: go back to payments 5.1.” “Not solved: those 68 customers must pay again, and 5.2 needs a fix.” The message has two buttons, and waits.",
   "person",
   "Something waits for a yes or a no. Who can say it?"
  ],
  [
   "Second 53",
   "The agent tries to apply its repair. The answer is “STOPPED: a person must approve this change.”",
   "stop",
   "The agent tried it, and something refused. The person had not answered yet."
  ],
  [
   "The day after",
   "31 lines: who did it, what it asked, and what came back.",
   "record",
   "The work is finished, and you can still read each step of it."
  ]
 ],
 "links": [
  [
   "The model, and what it reads",
   "Level 1. The model",
   "../../level-1/"
  ],
  [
   "The agent and its tools",
   "Level 2. Your first agent",
   "../../level-2/"
  ],
  [
   "The stop, the test copy, and the person",
   "Level 3. The harness",
   "../../level-3/"
  ],
  [
   "The other systems and the documents",
   "Level 4. Connect it",
   "../../level-4/"
  ],
  [
   "The plan and the helpers",
   "Level 5. Complex tasks",
   "../../level-5/"
  ],
  [
   "The record, and the step where it began",
   "Lesson 23. Trace a failure",
   "../trace/"
  ],
  [
   "The tests on every change",
   "Lesson 24. Tests on every change",
   "../changes/"
  ],
  [
   "The model that you choose, and its load",
   "Lesson 25. Which model, cost, and load",
   "../model/"
  ],
  [
   "The way back",
   "Lesson 26. Versions and rollback",
   "../versions/"
  ]
 ]
};
