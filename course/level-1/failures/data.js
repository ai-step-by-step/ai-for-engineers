// Recorded runs
window.DATA = {
 "payment": [
  {
   "fault": "busy",
   "way": "try again",
   "log": [
    [
     "try 1",
     "503",
     {
      "error": "busy, try later"
     }
    ],
    [
     "try 2",
     "503",
     {
      "error": "busy, try later"
     }
    ],
    [
     "try 3",
     "ok",
     {
      "done": "80 dollars charged"
     }
    ]
   ],
   "end": "done",
   "calls": 3,
   "charged": 80
  },
  {
   "fault": "busy",
   "way": "look first",
   "log": [
    [
     "try 1",
     "503",
     {
      "error": "busy, try later"
     }
    ],
    [
     "try 2",
     "503",
     {
      "error": "busy, try later"
     }
    ],
    [
     "try 3",
     "ok",
     {
      "done": "80 dollars charged"
     }
    ]
   ],
   "end": "done",
   "calls": 3,
   "charged": 80
  },
  {
   "fault": "busy",
   "way": "same number",
   "log": [
    [
     "try 1",
     "503",
     {
      "error": "busy, try later"
     }
    ],
    [
     "try 2",
     "503",
     {
      "error": "busy, try later"
     }
    ],
    [
     "try 3",
     "ok",
     {
      "done": "80 dollars charged"
     }
    ]
   ],
   "end": "done",
   "calls": 3,
   "charged": 80
  },
  {
   "fault": "late",
   "way": "try again",
   "log": [
    [
     "try 1",
     "no answer",
     {}
    ],
    [
     "try 2",
     "ok",
     {
      "done": "80 dollars charged"
     }
    ]
   ],
   "end": "done",
   "calls": 2,
   "charged": 160
  },
  {
   "fault": "late",
   "way": "look first",
   "log": [
    [
     "try 1",
     "no answer",
     {}
    ],
    [
     "look",
     "ok",
     {
      "charges": [
       80
      ]
     }
    ]
   ],
   "end": "done",
   "calls": 1,
   "charged": 80
  },
  {
   "fault": "late",
   "way": "same number",
   "log": [
    [
     "try 1",
     "no answer",
     {}
    ],
    [
     "try 2",
     "ok",
     {
      "done": "already done, not repeated"
     }
    ]
   ],
   "end": "done",
   "calls": 2,
   "charged": 80
  },
  {
   "fault": "slow",
   "way": "try again",
   "log": [
    [
     "try 1",
     "no answer",
     {}
    ],
    [
     "try 2",
     "ok",
     {
      "done": "80 dollars charged"
     }
    ]
   ],
   "end": "done",
   "calls": 2,
   "charged": 160
  },
  {
   "fault": "slow",
   "way": "look first",
   "log": [
    [
     "try 1",
     "no answer",
     {}
    ],
    [
     "look",
     "ok",
     {
      "charges": []
     }
    ],
    [
     "try 2",
     "ok",
     {
      "done": "80 dollars charged"
     }
    ]
   ],
   "end": "done",
   "calls": 2,
   "charged": 160
  },
  {
   "fault": "slow",
   "way": "same number",
   "log": [
    [
     "try 1",
     "no answer",
     {}
    ],
    [
     "try 2",
     "ok",
     {
      "done": "already done, not repeated"
     }
    ]
   ],
   "end": "done",
   "calls": 2,
   "charged": 80
  },
  {
   "fault": "wrong",
   "way": "try again",
   "log": [
    [
     "try 1",
     "400",
     {
      "error": "this account does not exist"
     }
    ],
    [
     "try 2",
     "400",
     {
      "error": "this account does not exist"
     }
    ],
    [
     "try 3",
     "400",
     {
      "error": "this account does not exist"
     }
    ],
    [
     "try 4",
     "400",
     {
      "error": "this account does not exist"
     }
    ]
   ],
   "end": "gave up",
   "calls": 4,
   "charged": 0
  },
  {
   "fault": "wrong",
   "way": "look first",
   "log": [
    [
     "try 1",
     "400",
     {
      "error": "this account does not exist"
     }
    ]
   ],
   "end": "tell a person",
   "calls": 1,
   "charged": 0
  },
  {
   "fault": "wrong",
   "way": "same number",
   "log": [
    [
     "try 1",
     "400",
     {
      "error": "this account does not exist"
     }
    ]
   ],
   "end": "tell a person",
   "calls": 1,
   "charged": 0
  }
 ],
 "cut": "```json\n{\n  \"system\": \"payments\",\n  \"action\": \"renew\",\n  \"line\": \"10:30 payments",
 "login": "```json\n{\n  \"system\": \"login\",\n  \"action\": \"go back\",\n  \"line\": \"login: normal\"\n}\n```",
 "report": "18:30 website: error, the page is empty\n18:31 login: normal",
 "no": "I'm sorry, but I can't assist with that.",
 "done": "Subject: Calendar Issue Resolution\n\nDear Team,\n\nI hope this message finds you well.\n\nWe have identified a recurring issue where two patients have the same appointment on Monday at 9:00. This has been happening due to the calendar being open on two computers simultaneously. To address this, we have proposed moving the second patient's appointment to 9:30.\n\nThe proposed repair has been approved and is now in effect. We will ensure that this change is communicated to all relevant parties to avoid any scheduling conflicts.\n\nThank you for your attention to this matter.\n\nBest regards,\n[Your Name]"
};
